"""Britain Live: dependency-free data collector and broadcast HTTP service."""
import concurrent.futures as cf, datetime as dt, email.utils, gzip, html, json, math, os, re, threading, time, urllib.parse as u, urllib.request as req, xml.etree.ElementTree as ET
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
ROOT=Path(__file__).resolve().parent
UTC=dt.timezone.utc
now=lambda:dt.datetime.now(UTC).isoformat()
EA='https://environment.data.gov.uk/flood-monitoring/'
BGS='https://quakes.bgs.ac.uk/feeds/MhSeismology.xml'
OVERFLOW='https://services2.arcgis.com/g6o32ZDQ33GpCIu3/arcgis/rest/services/Thames_Water_Storm_Overflow_Activity_%28Production%29_view/FeatureServer/0'
OVERFLOW_PROVIDERS={
 'Thames Water':OVERFLOW,
 'Wessex Water':'https://services.arcgis.com/3SZ6e0uCvPROr4mS/arcgis/rest/services/Wessex_Water_Storm_Overflow_Activity/FeatureServer/0',
 'Northumbrian Water':'https://services-eu1.arcgis.com/MSNNjkZ51iVh8yBj/arcgis/rest/services/Northumbrian_Water_Storm_Overflow_Activity_2_view/FeatureServer/0',
 'South West Water':'https://services-eu1.arcgis.com/OMdMOtfhATJPcHe3/ArcGIS/rest/services/NEH_outlets_PROD/FeatureServer/0',
 'United Utilities':'https://services5.arcgis.com/5eoLvR0f8HKb7HWP/arcgis/rest/services/United_Utilities_Storm_Overflow_Activity/FeatureServer/0',
 'Anglian Water':'https://services3.arcgis.com/VCOY1atHWVcDlvlJ/arcgis/rest/services/stream_service_outfall_locations_view/FeatureServer/0',
 'Severn Trent Water':'https://services1.arcgis.com/NO7lTIlnxRMMG9Gw/arcgis/rest/services/Severn_Trent_Water_Storm_Overflow_Activity/FeatureServer/0',
 'Yorkshire Water':'https://services-eu1.arcgis.com/1WqkK5cDKUbF0CkH/arcgis/rest/services/Yorkshire_Water_Storm_Overflow_Activity/FeatureServer/0'}
CACHE_PATH=Path(os.getenv('DATA_DIR','/tmp/britain-live'))/'history.json'
LOCK=threading.RLock(); STATE={}; HISTORY={}; EVENT=[]; SEEN={}; STOP=threading.Event()

def fetch(url):
    r=req.Request(url,headers={'User-Agent':'BritainLiveBroadcast/1.5','Accept':'application/json, application/xml, text/xml, */*'})
    with req.urlopen(r,timeout=18) as res:
        b=res.read(12_000_001)
        if len(b)>12_000_000: raise ValueError('response too large')
        return b

def js(url): return json.loads(fetch(url))
def txt(x): return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]*>',' ',str(x or '')))).strip()
def num(x):
    try:
        n=float(x); return n if math.isfinite(n) else None
    except (TypeError,ValueError): return None

def iso(x):
    try:
        if isinstance(x,(int,float)): return dt.datetime.fromtimestamp(x/(1000 if x>1e11 else 1),UTC).isoformat()
        try: t=dt.datetime.fromisoformat(str(x).replace('Z','+00:00'))
        except ValueError: t=email.utils.parsedate_to_datetime(str(x))
        if t.tzinfo is None: t=t.replace(tzinfo=UTC)
        return t.astimezone(UTC).isoformat()
    except Exception: return None

def rss(raw):
    root=ET.fromstring(raw)
    if root.tag.split('}')[-1].lower() not in ('rss','feed','rdf'): raise ValueError('Not an RSS/Atom feed')
    result=[]
    for node in root.iter():
        if node.tag.split('}')[-1].lower() not in ('item','entry'): continue
        d={}
        for c in node:
            k=c.tag.split('}')[-1].lower(); d[k]=''.join(c.itertext()).strip()
        result.append(d)
    return result

def point(lat,lon):
    lat,lon=num(lat),num(lon)
    return {'lat':lat,'lon':lon} if lat is not None and lon is not None and 48<=lat<=62 and -13<=lon<=5 else {}

# Fixed sampling sites; these are model estimates, not radar or station observations.
SITES=[('London',51.51,-.13),('Cardiff',51.48,-3.18),('Belfast',54.60,-5.93),('Edinburgh',55.95,-3.19),('Glasgow',55.86,-4.25),('Manchester',53.48,-2.24),('Birmingham',52.48,-1.90),('Leeds',53.80,-1.55),('Newcastle',54.97,-1.61),('Bristol',51.45,-2.59),('Plymouth',50.38,-4.14),('Norwich',52.63,1.30),('Aberdeen',57.15,-2.09),('Inverness',57.48,-4.23),('Swansea',51.62,-3.94),('Liverpool',53.41,-2.98),('Carlisle',54.89,-2.94),('Lerwick',60.15,-1.15),('Stornoway',58.21,-6.39),('Derry',55.00,-7.32),('Aberystwyth',52.41,-4.08),('Exeter',50.72,-3.53),('Fort William',56.82,-5.11),('Bangor',53.23,-4.13)]
GRID=[(f"Grid {lat:.1f},{lon:.1f}",lat,lon) for lat in [49+i*1.5 for i in range(9)] for lon in [-11+i*1.5 for i in range(11)]]
def model(airmode=False,grid=False):
    sites=GRID if grid else SITES
    fields='european_aqi,pm2_5,pm10,nitrogen_dioxide,ozone' if airmode else 'temperature_2m,precipitation,wind_speed_10m,wind_direction_10m,weather_code'
    if grid:fields='precipitation,wind_speed_10m,wind_direction_10m,cloud_cover'
    url=('https://air-quality-api.open-meteo.com/v1/air-quality' if airmode else 'https://api.open-meteo.com/v1/forecast')
    params={'latitude':','.join(str(x[1]) for x in sites),'longitude':','.join(str(x[2]) for x in sites),'current':fields,'timezone':'GMT'}
    if not airmode:params['wind_speed_unit']='mph'
    if not airmode and not grid:params.update(hourly='temperature_2m,precipitation,weather_code,is_day',forecast_days=2)
    data=js(url+'?'+u.urlencode(params)); out=[]
    if not isinstance(data,list) or len(data)!=len(sites):raise ValueError('Unexpected model response')
    for (name,lat,lon),r in zip(sites,data):
        c=r.get('current') or {}; stamp=iso(c.get('time'))
        if not stamp:continue
        if abs((dt.datetime.now(UTC)-dt.datetime.fromisoformat(stamp)).total_seconds()) > (10800 if airmode else 5400): continue
        p=dict(id=name,name=name,lat=lat,lon=lon,time=stamp)
        if airmode:p.update(index=num(c.get('european_aqi')),pm25=num(c.get('pm2_5')),pm10=num(c.get('pm10')),no2=num(c.get('nitrogen_dioxide')),ozone=num(c.get('ozone')))
        else:p.update(temp=num(c.get('temperature_2m')),rain=num(c.get('precipitation')),wind=num(c.get('wind_speed_10m')),direction=num(c.get('wind_direction_10m')),code=num(c.get('weather_code')),cloud=num(c.get('cloud_cover')))
        if not airmode and not grid:
            h=r.get('hourly') or {}; times=h.get('time') or []; p['forecast']=[]
            for i,t in enumerate(times):
                t=iso(t)
                if not t or dt.datetime.fromisoformat(t)<=dt.datetime.now(UTC):continue
                def hv(k):
                    v=h.get(k) or []; return num(v[i]) if i<len(v) else None
                p['forecast'].append(dict(time=t,temp=hv('temperature_2m'),rain=hv('precipitation'),code=hv('weather_code'),isDay=hv('is_day')))
                if len(p['forecast'])>=6:break
        if any(p.get(k) is not None for k in (('index','pm25','pm10','no2','ozone') if airmode else ('temp','rain','wind'))): out.append(p)
    if not out:raise ValueError('No model values')
    return out

def radar():
    """Default-enabled provider manifest; no tiles are proxied or stored by the server."""
    d=js('https://api.rainviewer.com/public/weather-maps.json')
    if d.get('host')!='https://tilecache.rainviewer.com':raise ValueError('Unexpected radar host')
    out=[]
    for f in (d.get('radar') or {}).get('past',[]):
        t=f.get('time'); path=f.get('path')
        if isinstance(t,int) and isinstance(path,str) and re.fullmatch(r'/v2/radar/[A-Za-z0-9_-]{1,64}',path) and -120<=time.time()-t<=9000:
            out.append({'id':str(t),'time':iso(t),'path':path})
    if not out or time.time()-max(int(f['id']) for f in out)>2700:raise ValueError('No recent radar frames')
    return sorted(out,key=lambda f:f['id'])[-7:]

def weather():return model()
def weather_grid():return model(grid=True)

def floods():
    data=js(EA+'id/floods'); items=data.get('items')
    if not isinstance(items,list): raise ValueError('Missing flood warnings array')
    out=[]
    for r in items:
        severity=num(r.get('severityLevel'))
        if severity not in (1,2,3): continue
        area=r.get('floodArea') or {}; area=area if isinstance(area,dict) else {}
        p=point(area.get('lat'),area.get('long'))
        # The official warning references a separate polygon; use its bounding centre only if supplied.
        url=area.get('polygon')
        if not p and isinstance(url,str) and url.replace('http://','https://',1).startswith(EA) and len(out)<6:
            try:
                shape=js(url.replace('http://','https://',1)); coords=[]
                def walk(v):
                    if isinstance(v,list) and len(v)>=2 and all(isinstance(t,(int,float)) for t in v[:2]): coords.append(v[:2])
                    elif isinstance(v,list):
                        for t in v: walk(t)
                    elif isinstance(v,dict):
                        for k in ('coordinates','geometry','features','geometries'): 
                            if k in v: walk(v[k])
                walk(shape)
                if coords: p=point((min(x[1] for x in coords)+max(x[1] for x in coords))/2,(min(x[0] for x in coords)+max(x[0] for x in coords))/2)
            except Exception: pass
        out.append(dict(p,id=str(r.get('id') or r.get('@id') or r.get('floodAreaID') or r.get('description')),name=txt(r.get('description') or area.get('label')),detail=txt(r.get('severity')),severity=int(severity),time=iso(r.get('timeSeverityChanged') or r.get('timeRaised')),message=txt(r.get('message'))[:350]))
    return sorted(out,key=lambda x:x['severity'])

def quakes():
    out=[]
    entries=rss(fetch(BGS))
    for r in entries:
        p={}; parts=r.get('point','').split()
        if len(parts)>=2:p=point(*parts[:2])
        if not p:p=point(r.get('lat'),r.get('long') or r.get('lon'))
        if not p:continue
        title=txt(r.get('title')); desc=txt(r.get('description')); match=re.search(r'(?i)(?:magnitude|\bM\s*[Ll]?)\s*[:=]?\s*(-?\d+(?:\.\d+)?)',title+' '+desc) or re.search(r'(?i)\b(-?\d+(?:\.\d+)?)\s*(?:ML|Mw|mb)\b',title+' '+desc)
        mag=num(match.group(1)) if match else None
        date=iso(r.get('pubdate') or r.get('updated') or r.get('date'))
        out.append(dict(p,id=r.get('guid') or r.get('link') or title+str(date),name=title,detail=desc[:240],magnitude=mag,time=date))
    if entries and not out: raise ValueError('Earthquake feed contains no recognisable coordinates')
    return out

def air():return model(True)

def overflow_company(company,url):
    out=[]; offset=0
    oid='ObjectId' if company in ('South West Water','Anglian Water') else 'OBJECTID'
    fields=oid+',Id,'+('company,status,statusStart,receivingWaterCourse,lastUpdated,latitude,longitude' if company=='South West Water' else 'Company,Status,StatusStart,ReceivingWaterCourse,LastUpdated,Latitude,Longitude')
    while True:
        q=u.urlencode({'where':'1=1','outFields':fields,'returnGeometry':'true','outSR':4326,'orderByFields':oid,'resultOffset':offset,'resultRecordCount':1000,'f':'json'})
        d=js(url+'/query?'+q); rows=d.get('features')
        if not isinstance(rows,list):raise ValueError('ArcGIS response missing features')
        for f in rows:
            a={k.lower():v for k,v in f.get('attributes',{}).items()}; g=f.get('geometry') or {}; p=point(a.get('latitude'),a.get('longitude')) or point(g.get('y'),g.get('x'))
            status=num(a.get('status')); status=status if status in (-1,0,1) else None; name=txt(a.get('receivingwatercourse') or a.get('id') or 'Monitor')
            out.append(dict(p,id=company+':'+str(a.get('id') or a.get('objectid')),name=name,detail=company,company=company,status=status,time=iso(a.get('statusstart')),updated=iso(a.get('lastupdated'))))
        if not d.get('exceededTransferLimit'):break
        if not rows or offset>25000: raise ValueError('Incomplete overflow pagination')
        offset+=len(rows)
    if not out:raise ValueError('No monitors returned')
    stamps=[dt.datetime.fromisoformat(r['updated']) for r in out if r.get('updated')]
    if not stamps or not -300 <= (dt.datetime.now(UTC)-max(stamps)).total_seconds() <= 10800:raise ValueError('Overflow source timestamps missing or overdue')
    # Do not count a monitor with an old or missing timestamp as active or stopped.
    for r in out:
        if not r['updated'] or not -300 <= (dt.datetime.now(UTC)-dt.datetime.fromisoformat(r['updated'])).total_seconds() <= 10800:
            r['status']=None
    return out

def overflow():
    rows=[]; coverage={}
    with cf.ThreadPoolExecutor(max_workers=min(8,len(OVERFLOW_PROVIDERS))) as pool:
        futures={pool.submit(overflow_company,name,url):name for name,url in OVERFLOW_PROVIDERS.items()}
        for f in cf.as_completed(futures):
            name=futures[f]
            try:
                data=f.result(); rows.extend(data);coverage[name]={'status':'available','monitors':len(data),'active':sum(r['status']==1 for r in data)}
            except Exception as exc:
                coverage[name]={'status':'unavailable','monitors':None,'active':None};print(name,'overflow:',str(exc)[:160],flush=True)
    if not any(v['status']=='available' for v in coverage.values()):raise ValueError('All overflow providers unavailable')
    return {'rows':sorted(rows,key=lambda r:r['id']),'coverage':coverage}

FEEDS={'weather_grid':(weather_grid,3600,10800,'Open-Meteo • 99 regional grid points • model cloud cover, wind and interpolated precipitation, not radar'), 'weather':(weather,900,3600,'Open-Meteo • model estimates at 24 UK locations'), 'flood':(floods,300,1200,'Environment Agency • published warnings • England; Wales coverage not verified'), 'quake':(quakes,600,3600,'Contains British Geological Survey materials © UKRI '+str(dt.datetime.now().year)+' • OGL'), 'air':(air,3600,10800,'CAMS ENSEMBLE / Open-Meteo • European AQI model estimates'), 'sewage':(overflow,600,3600,'Water companies / Stream • CC BY 4.0 • indicative EDM • reporting regions only')}

from energy import create_feeds, source_fresh, SOURCE_MAX_AGE, OUTAGE_MAX_AGE, OPERATORS
FEEDS.update(create_feeds(js,iso,num,txt,point))

if os.getenv('ENABLE_RAINVIEWER','1')=='1':
    FEEDS['radar']=(radar,600,1800,'Weather data by RainViewer · https://www.rainviewer.com/ · past radar frames')

def count(k,rows):
    if k=='weather': return len(rows)
    if k=='sewage': return sum(r.get('status')==1 for r in rows)
    if k=='powercuts':return sum(r.get('customers',0) for r in rows)
    return len(rows)

def history_value(k,rows):
    if k.startswith('energy_'):
        # Only meaningful scalar observations belong in history; not arbitrary fuel/region rows or future forecasts.
        return rows[-1].get('value') if rows and k in ('energy_demand','energy_frequency','energy_price','energy_carbon') else None
    key={'weather':'wind','air':'index'}.get(k)
    if key:
        vals=[r[key] for r in rows if isinstance(r.get(key),(float,int))];return sum(vals)/len(vals) if vals else None
    if k=='flood':return sum(r.get('severity')==3 for r in rows)
    if k=='quake':return sum(0<=(dt.datetime.now(UTC)-dt.datetime.fromisoformat(r['time'])).total_seconds()<=604800 for r in rows if r.get('time'))
    return count(k,rows)

def event_candidates(k,rows):
    if k=='flood':return [r for r in rows if r.get('severity',4)<=2]
    if k=='quake':return [r for r in rows if r.get('magnitude') is not None and r['magnitude']>=1.5]
    if k=='sewage':return [r for r in rows if r.get('status')==1]
    if k=='powercuts':return [r for r in rows if r.get('customers',0)>=100]
    return []

def is_recent_event(k,r):
    stamp=r.get('time')
    if not stamp:return False
    try: age=(dt.datetime.now(UTC)-dt.datetime.fromisoformat(stamp)).total_seconds()
    except (ValueError,TypeError):return False
    return -60<=age<=({'quake':86400,'flood':21600,'sewage':7200,'powercuts':7200}.get(k,3600))

def store(k,rows):
    coverage=rows.get('coverage') if isinstance(rows,dict) else None
    if isinstance(rows,dict): rows=rows['rows']
    with LOCK:
        previous=STATE.get(k,{}); old=SEEN.get(k); candidates=event_candidates(k,rows); ids={str(r['id'])+':'+str(r.get('time')) for r in candidates}
        if old is not None:
            for r in candidates:
                token=str(r['id'])+':'+str(r.get('time'))
                if token not in old and 'lat' in r and 'lon' in r and is_recent_event(k,r) and (not coverage or previous.get('coverage',{}).get(r.get('company'),{}).get('status')=='available') and (k!='powercuts' or (not previous.get('error') and source_fresh(previous.get('fetchedAt'),FEEDS[k][2]/60) and source_fresh(previous.get('coverage',{}).get(r.get('company'),{}).get('updated'),OUTAGE_MAX_AGE))):
                    EVENT.append(dict(r,topic=k,eventId=k+':'+token,detectedAt=now()))
        SEEN[k]=ids | (old or set())
        if len(SEEN[k])>15000:SEEN[k]=ids
        del EVENT[:-50]
        STATE[k]={'rows':rows,'fetchedAt':now(),'error':None,'source':FEEDS[k][3],**({'coverage':coverage} if coverage is not None else {})}
        if coverage is not None and {n for n,v in coverage.items() if v['status']=='available'} != {n for n,v in previous.get('coverage',{}).items() if v['status']=='available'}: HISTORY[k]=[]
        h=HISTORY.setdefault(k,[]); h.append({'time':now(),'value':history_value(k,rows)}); del h[:-288]
        persist()

def persist():
    # Optional Railway volume; atomic replacement avoids half-written files on restart.
    if os.getenv('NO_POLL')=='1' or os.getenv('DISABLE_CACHE')=='1':return
    try:
        CACHE_PATH.parent.mkdir(parents=True,exist_ok=True)
        tmp=CACHE_PATH.with_suffix('.tmp')
        tmp.write_text(json.dumps({'version':1,'history':HISTORY,'coverage':{k:v.get('coverage',{}) for k,v in STATE.items() if k in ('sewage','powercuts')}}))
        os.replace(tmp,CACHE_PATH)
    except OSError as e:print('History cache unavailable:',e,flush=True)

def restore():
    try:
        d=json.loads(CACHE_PATH.read_text())
        if d.get('version')!=1:return
        with LOCK:
            for k,h in d.get('history',{}).items():
                if k in FEEDS and isinstance(h,list):HISTORY[k]=[x for x in h if isinstance(x,dict) and x.get('time') and 0<=(dt.datetime.now(UTC)-dt.datetime.fromisoformat(x['time'])).total_seconds()<172800][-288:]
            # Do not restore current rows or event queue: new process must fetch fresh data.
            # First poll is always baseline, preventing restart-driven false alerts.
            for k,v in d.get('coverage',{}).items():
                if k in FEEDS:STATE[k]={'rows':None,'fetchedAt':None,'source':FEEDS[k][3],'coverage':v}
    except (OSError,ValueError,TypeError,KeyError,AttributeError):pass

def retry_delay(interval,failures):
    return min(interval,60*2**min(max(0,failures-1),5))

def worker(k):
    fn,interval,_,source=FEEDS[k]
    failures=0
    while not STOP.is_set():
        delay=interval
        try:
            store(k,fn())
            failures=0
        except Exception as e:
            failures+=1
            with LOCK:STATE.setdefault(k,{'rows':None,'fetchedAt':None,'source':source})['error']=str(e)[:160]
            print(k,'feed error:',str(e),flush=True)
            # Rate limits retain the normal polling interval. Transient errors recover sooner.
            if getattr(e,'code',None)!=429:delay=retry_delay(interval,failures)
        STOP.wait(delay)

def snapshot():
    with LOCK:
        result={}
        for k,(_,_,ttl,source) in FEEDS.items():
            d=STATE.get(k,{'rows':None,'fetchedAt':None,'error':None,'source':source}); stamp=d.get('fetchedAt'); age=(dt.datetime.now(UTC)-dt.datetime.fromisoformat(stamp)).total_seconds() if stamp else None
            status='pending' if not stamp and not d.get('error') else 'unavailable' if not stamp else 'stale' if d.get('error') or age>ttl else 'available'
            # A recent HTTP response does not make an old source observation current.
            at=dt.datetime.now(UTC)
            if status=='available' and k in SOURCE_MAX_AGE:
                measured=max((r['time'] for r in d['rows'] or [] if r.get('time')),default=None)
                if not source_fresh(measured,SOURCE_MAX_AGE[k],at):status='stale'
            if status=='available' and k=='energy_forecast':
                if not any(source_fresh(r.get('published'),1440,at) and r.get('time','')>at.isoformat() for r in d['rows'] or []):status='stale'
            if k=='powercuts':
                # A provider can age out between polls. Never keep its stale rows in
                # a still-available partial feed, or report stale coverage as live.
                coverage={}
                for name in OPERATORS:
                    v=dict(d.get('coverage',{}).get(name,{}))
                    provider_rows=[r for r in d.get('rows') or [] if r.get('company')==name]
                    if v.get('status')=='available':
                        if status!='available' or not source_fresh(v.get('updated'),OUTAGE_MAX_AGE,at) or any(not source_fresh(r.get('updated'),OUTAGE_MAX_AGE,at) for r in provider_rows):
                            v.update(status='stale',customers=None,incidents=None)
                    else:v.update(status=v.get('status','pending' if status=='pending' else 'unavailable'),customers=None,incidents=None)
                    coverage[name]=v
                reporting={n for n,v in coverage.items() if v['status']=='available'}
                d={**d,'coverage':coverage,'rows':[r for r in d['rows'] if r.get('company') in reporting] if d.get('rows') is not None else None}
                if status=='available' and not reporting:status='stale'
            result[k]={**d,**({'configuredProviders':list(OVERFLOW_PROVIDERS)} if k=='sewage' else {}),'error': 'Upstream request failed' if d.get('error') else None,'status':status,'history':HISTORY.get(k,[])[:],'count':count(k,d['rows']) if d.get('rows') is not None and (k!='powercuts' or status=='available') else None}
        return {'generatedAt':now(),'feeds':result,'events':[e for e in EVENT if (dt.datetime.now(UTC)-dt.datetime.fromisoformat(e['detectedAt'])).total_seconds()<900]}

def broadcast_snapshot(snap):
    # OBS needs active coordinates and exact totals, not thousands of inactive site records.
    # The full /api/live response is preserved for diagnostics.
    feeds=dict(snap['feeds'])
    if 'sewage' in feeds:
        f=dict(feeds['sewage']); rows=f.get('rows')
        if rows is not None:
            active_rows=[r for r in rows if r.get('status')==1]
            stopped=sum(r.get('status')==0 for r in rows)
            f['monitorTotals']={'monitors':len(rows),'active':len(active_rows),'stopped':stopped,'unknown':len(rows)-len(active_rows)-stopped}
            f['latestReportAt']=max((r['time'] for r in rows if r.get('time')),default=None)
            f['rows']=active_rows
        feeds['sewage']=f
    return {**snap,'feeds':feeds}

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT/'public'),**kwargs)
    def do_GET(self):
        p=u.urlsplit(self.path).path
        if p in ('/api/live','/api/broadcast','/health','/ready'):
            snap=snapshot()
            statuses={k:v['status'] for k,v in snap['feeds'].items()}
            core=('weather','weather_grid','flood','quake','air','sewage')
            ready=all(statuses.get(k)=='available' for k in core)
            partial=[k for k,v in snap['feeds'].get('sewage',{}).get('coverage',{}).items() if v.get('status')!='available']
            data=snap if p=='/api/live' else broadcast_snapshot(snap) if p=='/api/broadcast' else {'ok':True if p=='/health' else ready,'ready':ready,'revision':os.getenv('RAILWAY_GIT_COMMIT_SHA') or os.getenv('BRITAIN_LIVE_REVISION'),'feeds':statuses,'partialOverflowProviders':partial,'partialPowercutProviders':[k for k,v in snap['feeds'].get('powercuts',{}).get('coverage',{}).items() if v.get('status')!='available']}
            b=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
            def accepts_gzip():
                for token in self.headers.get('Accept-Encoding','').split(','):
                    name,*params=token.strip().lower().split(';')
                    if name.strip()!='gzip':continue
                    try:return all(float(p.split('=',1)[1])>0 for p in params if p.strip().startswith('q='))
                    except (ValueError,IndexError):return False
                return False
            compress=len(b)>4096 and accepts_gzip()
            if compress:b=gzip.compress(b,compresslevel=3,mtime=0)
            self.send_response(503 if p=='/ready' and not ready else 200)
            self.send_header('Content-Type','application/json; charset=utf-8')
            self.send_header('Cache-Control','no-store')
            self.send_header('Vary','Accept-Encoding')
            if compress:self.send_header('Content-Encoding','gzip')
            self.send_header('Content-Length',str(len(b)));self.end_headers()
            try:self.wfile.write(b)
            except (BrokenPipeError,ConnectionResetError):pass
            return
        if p=='/broadcast':self.path='/index.html'
        super().do_GET()

if __name__=='__main__':
    if os.getenv('NO_POLL')!='1':
        restore()
        for k in FEEDS:threading.Thread(target=worker,args=(k,),daemon=True).start()
    server=ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','8080'))),Handler);print('Britain Live listening',server.server_address,flush=True)
    try:server.serve_forever()
    finally:STOP.set();server.server_close()
