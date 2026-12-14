"""Britain Live: dependency-free data collector and broadcast HTTP service."""
import concurrent.futures as cf, random, datetime as dt, email.utils, gzip, html, json, math, os, re, threading, time, urllib.parse as u, urllib.request as req, xml.etree.ElementTree as ET
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
ROOT=Path(__file__).resolve().parent
UTC=dt.timezone.utc
now=lambda:dt.datetime.now(UTC).isoformat()
EA='https://environment.data.gov.uk/flood-monitoring/'
BGS='https://quakes.bgs.ac.uk/feeds/MhSeismology.xml'
OVERFLOW='https://services2.arcgis.com/g6o32ZDQ33GpCIu3/arcgis/rest/services/Thames_Water_Storm_Overflow_Activity_%28Production%29_view/FeatureServer/0'
SCOTTISH_WATER='https://api.scottishwater.co.uk/overflow-event-monitoring/v1/near-real-time'
SCOTTISH_CACHE={'at':None,'rows':None}
SCOTTISH_LOCK=threading.Lock()
OVERFLOW_PROVIDERS={
 'Scottish Water':SCOTTISH_WATER,
 'Welsh Water':'https://services3.arcgis.com/KLNF7YxtENPLYVey/arcgis/rest/services/Spill_Prod__view/FeatureServer/0',
 'Thames Water':OVERFLOW,
 'Southern Water':'https://services-eu1.arcgis.com/6qJmARkS2dt2IjVA/arcgis/rest/services/SouthernWater_StormOverflowActivity_PROD_view/FeatureServer/0',
 'Wessex Water':'https://services.arcgis.com/3SZ6e0uCvPROr4mS/arcgis/rest/services/Wessex_Water_Storm_Overflow_Activity/FeatureServer/0',
 'Northumbrian Water':'https://services-eu1.arcgis.com/MSNNjkZ51iVh8yBj/arcgis/rest/services/Northumbrian_Water_Storm_Overflow_Activity_2_view/FeatureServer/0',
 'South West Water':'https://services-eu1.arcgis.com/OMdMOtfhATJPcHe3/ArcGIS/rest/services/NEH_outlets_PROD/FeatureServer/0',
 'United Utilities':'https://services5.arcgis.com/5eoLvR0f8HKb7HWP/arcgis/rest/services/United_Utilities_Storm_Overflow_Activity/FeatureServer/0',
 'Anglian Water':'https://services3.arcgis.com/VCOY1atHWVcDlvlJ/arcgis/rest/services/stream_service_outfall_locations_view/FeatureServer/0',
 'Severn Trent Water':'https://services1.arcgis.com/NO7lTIlnxRMMG9Gw/arcgis/rest/services/Severn_Trent_Water_Storm_Overflow_Activity/FeatureServer/0',
 'Yorkshire Water':'https://services-eu1.arcgis.com/1WqkK5cDKUbF0CkH/arcgis/rest/services/Yorkshire_Water_Storm_Overflow_Activity/FeatureServer/0'}
CACHE_PATH=Path(os.getenv('DATA_DIR',os.getenv('RAILWAY_VOLUME_MOUNT_PATH','/tmp/britain-live')))/'history.json'
LAST_PERSIST=-float('inf')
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
        if isinstance(x,bool):return None
        n=float(x); return n if math.isfinite(n) else None
    except (TypeError,ValueError): return None

def iso(x):
    try:
        if isinstance(x,bool):return None
        if isinstance(x,(int,float)): return dt.datetime.fromtimestamp(x/(1000 if x>1e11 else 1),UTC).isoformat()
        try: t=dt.datetime.fromisoformat(str(x).replace('Z','+00:00'))
        except ValueError: t=email.utils.parsedate_to_datetime(str(x))
        if t.tzinfo is None: t=t.replace(tzinfo=UTC)
        return t.astimezone(UTC).isoformat()
    except Exception: return None

def rss(raw):
    root=ET.fromstring(raw)
    kind=root.tag.split('}')[-1].lower()
    if kind not in ('rss','feed','rdf'): raise ValueError('Not an RSS/Atom feed')
    if kind=='rss' and not any(c.tag.split('}')[-1].lower()=='channel' for c in root):raise ValueError('RSS channel missing')
    result=[]
    for node in root.iter():
        if node.tag.split('}')[-1].lower() not in ('item','entry'): continue
        d={}
        for c in node:
            k=c.tag.split('}')[-1].lower();v=''.join(c.itertext()).strip()
            if k=='link' and c.get('href'):
                if c.get('rel','alternate')!='alternate':continue
                v=c.get('href').strip()
            if k=='guid' and kind=='rss':d['_guid_permalink']=c.get('isPermaLink','true').lower()=='true'
            if v or k not in d:d[k]=v
        if not d.get('guid') and d.get('id'):d['guid']=d['id']
        result.append(d)
    return result

def point(lat,lon):
    lat,lon=num(lat),num(lon)
    return {'lat':lat,'lon':lon} if lat is not None and lon is not None and 48<=lat<=62 and -13<=lon<=5 else {}

# Fixed sampling sites; these are model estimates, not radar or station observations.
SITES=[('London',51.51,-.13),('Cardiff',51.48,-3.18),('Belfast',54.60,-5.93),('Edinburgh',55.95,-3.19),('Glasgow',55.86,-4.25),('Manchester',53.48,-2.24),('Birmingham',52.48,-1.90),('Leeds',53.80,-1.55),('Newcastle',54.97,-1.61),('Bristol',51.45,-2.59),('Plymouth',50.38,-4.14),('Norwich',52.63,1.30),('Aberdeen',57.15,-2.09),('Inverness',57.48,-4.23),('Swansea',51.62,-3.94),('Liverpool',53.41,-2.98),('Carlisle',54.89,-2.94),('Lerwick',60.15,-1.15),('Stornoway',58.21,-6.39),('Derry',55.00,-7.32),('Aberystwyth',52.41,-4.08),('Exeter',50.72,-3.53),('Fort William',56.82,-5.11),('Bangor',53.23,-4.13),('Armagh',54.35,-6.65),('Omagh',54.60,-7.30),('Enniskillen',54.34,-7.64),('Newry',54.18,-6.34),('Ballymena',54.86,-6.28),('Coleraine',55.13,-6.67),('Nottingham',52.95,-1.15),('Brighton',50.83,-0.14),('Wrexham',53.05,-3.00),('Llandrindod Wells',52.24,-3.38),('Dumfries',55.07,-3.61),('Dundee',56.46,-2.97),('Kirkwall',58.98,-2.96)]
GRID=[(f"Grid {lat:.1f},{lon:.1f}",lat,lon) for lat in [49+i*1.5 for i in range(9)] for lon in [-11+i*1.5 for i in range(11)]]
MODEL_MAX_AGE={'weather':5400,'weather_grid':5400,'air':10800}
OVERFLOW_MAX_AGE=10800
def timestamp_current(stamp,limit,at=None,future=300):
    if not stamp:return False
    try:return -future<=((at or dt.datetime.now(UTC))-dt.datetime.fromisoformat(stamp)).total_seconds()<=limit
    except (TypeError,ValueError,OverflowError):return False

def bounded_num(value,minimum=None,maximum=None):
    n=num(value)
    return n if n is not None and (minimum is None or n>=minimum) and (maximum is None or n<=maximum) else None

def model(airmode=False,grid=False):
    sites=GRID if grid else SITES
    fields='european_aqi,pm2_5,pm10,nitrogen_dioxide,ozone' if airmode else 'temperature_2m,precipitation,wind_speed_10m,wind_direction_10m,weather_code'
    if grid:fields='precipitation,wind_speed_10m,wind_direction_10m,cloud_cover'
    url=('https://air-quality-api.open-meteo.com/v1/air-quality' if airmode else 'https://api.open-meteo.com/v1/forecast')
    params={'latitude':','.join(str(x[1]) for x in sites),'longitude':','.join(str(x[2]) for x in sites),'current':fields,'timezone':'GMT'}
    if not airmode:params['wind_speed_unit']='mph'
    if not airmode and not grid:params.update(hourly='temperature_2m,precipitation,weather_code,is_day',forecast_days=3,daily='temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max,weather_code')
    data=js(url+'?'+u.urlencode(params)); out=[]; at=dt.datetime.now(UTC)
    if not isinstance(data,list) or len(data)!=len(sites):raise ValueError('Unexpected model response')
    for (name,lat,lon),r in zip(sites,data):
        if not isinstance(r,dict):continue
        c=r.get('current') or {}; stamp=iso(c.get('time'))
        if not timestamp_current(stamp,MODEL_MAX_AGE['air' if airmode else 'weather_grid' if grid else 'weather'],at):continue
        p=dict(id=name,name=name,lat=lat,lon=lon,time=stamp)
        if airmode:p.update(index=bounded_num(c.get('european_aqi'),0),pm25=bounded_num(c.get('pm2_5'),0),pm10=bounded_num(c.get('pm10'),0),no2=bounded_num(c.get('nitrogen_dioxide'),0),ozone=bounded_num(c.get('ozone'),0))
        else:p.update(temp=num(c.get('temperature_2m')),rain=bounded_num(c.get('precipitation'),0),wind=bounded_num(c.get('wind_speed_10m'),0),direction=bounded_num(c.get('wind_direction_10m'),0,360),code=num(c.get('weather_code')),cloud=bounded_num(c.get('cloud_cover'),0,100))
        if not airmode and not grid:
            h=r.get('hourly') or {}; times=h.get('time') or []; p['forecast']=[]
            forecast={}
            for i,t in enumerate(times):
                t=iso(t)
                if not t or not at<dt.datetime.fromisoformat(t)<=at+dt.timedelta(hours=8):continue
                def hv(k):
                    v=h.get(k) or []; return num(v[i]) if isinstance(v,list) and i<len(v) else None
                day=hv('is_day');rain=hv('precipitation')
                forecast[t]=dict(time=t,temp=hv('temperature_2m'),rain=rain if rain is not None and rain>=0 else None,code=hv('weather_code'),isDay=day if day in (0,1) else None)
            p['forecast']=sorted(forecast.values(),key=lambda x:x['time'])[:6]
            daily=r.get('daily') or {};p['daily']=[]
            for i,day in enumerate(daily.get('time') or []):
                try: date=dt.date.fromisoformat(day)
                except (ValueError,TypeError):continue
                if not at.date()<=date<=at.date()+dt.timedelta(days=3):continue
                def dv(key,minimum=None):
                    values=daily.get(key) or []
                    return bounded_num(values[i],minimum) if isinstance(values,list) and i<len(values) else None
                lo=dv('temperature_2m_min');hi=dv('temperature_2m_max')
                if lo is not None and hi is not None and lo>hi:lo=hi=None
                p['daily'].append({'date':day,'min':lo,'max':hi,'rain':dv('precipitation_sum',0),'wind':dv('wind_speed_10m_max',0),'code':dv('weather_code')})
            p['daily']=sorted({v['date']:v for v in p['daily']}.values(),key=lambda v:v['date'])
        if any(p.get(k) is not None for k in (('index','pm25','pm10','no2','ozone') if airmode else ('rain','wind','cloud') if grid else ('temp','rain','wind'))): out.append(p)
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
    return sorted({f['id']:f for f in out}.values(),key=lambda f:int(f['id']))[-7:]

def weather():return model()
def weather_grid():return model(grid=True)

def floods(include_resolutions=False):
    data=js(EA+'id/floods'); items=data.get('items')
    if not isinstance(items,list): raise ValueError('Missing flood warnings array')
    out=[]; resolutions=[]; recognised=0; attempts=0; current={}
    # Reconcile warning updates before dropping withdrawn notices.
    for r in items:
        if not isinstance(r,dict):continue
        severity=num(r.get('severityLevel'))
        identity=r.get('id') or r.get('@id') or r.get('floodAreaID')
        if severity not in (1,2,3,4) or not identity:continue
        recognised+=1
        stamp=iso(r.get('timeSeverityChanged') or r.get('timeRaised')) or ''
        rank=(stamp,severity==4,-severity)
        key=str(identity)
        if key not in current or rank>current[key][0]:current[key]=(rank,r)
    # Prioritise warning geometry rather than spending the bounded request budget on alerts.
    for _,r in sorted(current.values(),key=lambda pair:num(pair[1].get('severityLevel'))):
        severity=num(r.get('severityLevel'))
        if severity==4:
            stamp=iso(r.get('timeSeverityChanged'))
            if stamp and timestamp_current(stamp,7200):resolutions.append({'id':str(r.get('id') or r.get('@id') or r.get('floodAreaID')),'resolvedAt':stamp,'resolution':'Warning withdrawn'})
            continue
        area=r.get('floodArea') or {}; area=area if isinstance(area,dict) else {}
        p=point(area.get('lat'),area.get('long'))
        # The official warning references a separate polygon; use its bounding centre only if supplied.
        url=area.get('polygon')
        if not p and isinstance(url,str) and url.replace('http://','https://',1).startswith(EA) and attempts<6:
            attempts+=1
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
    if data.get('items') and not recognised:raise ValueError('Unrecognised flood response')
    unique={}
    for row in out:
        old=unique.get(row['id'])
        if old is None or (row.get('time') or '',-row['severity'])>(old.get('time') or '',-old['severity']):unique[row['id']]=row
    rows=sorted(unique.values(),key=lambda x:(x['severity'],x['id']))
    return {'rows':rows,'resolutions':resolutions} if include_resolutions else rows

def quake_name(title):
    # BGS titles sometimes include provider prefix, magnitude and a long date.
    m=re.match(r'(?i)^UK Earthquake alert\s*:\s*M(?:L|w)?\s*-?\d+(?:\.\d+)?\s*:\s*(.+)$',title)
    if not m:return title
    location=re.split(r'(?i),?\s+(?:Mon(?:day)?|Tue(?:sday)?|Wed(?:nesday)?|Thu(?:rsday)?|Fri(?:day)?|Sat(?:urday)?|Sun(?:day)?)\b',m.group(1),maxsplit=1)[0].strip(' ,:')
    return re.sub(r',\s*',', ',location) or title

def quakes(url=BGS):
    out=[]
    entries=rss(fetch(url))
    for r in entries:
        p={}; parts=r.get('point','').split()
        if len(parts)>=2:p=point(*parts[:2])
        if not p:p=point(r.get('lat'),r.get('long') or r.get('lon'))
        if not p:continue
        title=txt(r.get('title')); desc=txt(r.get('description')); match=re.search(r'(?i)(?:magnitude|\bM\s*[Ll]?)\s*[:=]?\s*(-?\d+(?:\.\d+)?)',title+' '+desc) or re.search(r'(?i)\b(-?\d+(?:\.\d+)?)\s*(?:ML|Mw|mb)\b',title+' '+desc)
        mag=num(match.group(1)) if match else None
        date=iso(r.get('pubdate') or r.get('updated') or r.get('date'))
        out.append(dict(p,id=r.get('guid') or r.get('link') or title+str(date),name=quake_name(title),detail=desc[:240],magnitude=mag,time=date,sourceTitle=title))
    if entries and not out: raise ValueError('Earthquake feed contains no recognisable coordinates')
    unique={}
    for row in out:
        old=unique.get(row['id'])
        if old is None or (row.get('time') or '')>(old.get('time') or ''):unique[row['id']]=row
    return sorted(unique.values(),key=lambda x:x.get('time') or '',reverse=True)

def air():return model(True)

def normalize_scottish_overflow(payload,at=None):
    at=at or dt.datetime.now(UTC)
    raw=payload.get('results') if isinstance(payload,dict) else None
    if not isinstance(raw,list) or not raw:raise ValueError('Scottish Water results missing')
    out={};recognised=0
    for row in raw:
        if not isinstance(row,dict):continue
        ident=txt(row.get('ASSET_ID'));code=num(row.get('OVERFLOW_STATUS_ID'))
        if not ident or code not in (13,14,15,16):continue
        recognised+=1
        updated=iso(row.get('LAST_TRANSMITTED_DATETIME'))
        start=iso(row.get('OVERFLOW_START_DATETIME'));end=iso(row.get('OVERFLOW_END_DATETIME'))
        status={13:1,14:0,15:0,16:None}[code]
        if status==1 and (not start or end or not timestamp_current(start,365*86400,at)):status=None
        if not timestamp_current(updated,OVERFLOW_MAX_AGE,at):status=None
        p=point(row.get('DISCHARGE_OVERFLOW_LOCATION_LATITUDE'),row.get('DISCHARGE_OVERFLOW_LOCATION_LONGITUDE'))
        item={**p,'id':'Scottish Water:'+ident,'name':txt(row.get('RECEIVING_WATER') or row.get('ASSET_NAME') or ident),'detail':'Scottish Water','company':'Scottish Water','status':status,'time':start if status==1 else end,'updated':updated}
        previous=out.get(ident)
        if previous is None or (updated or '',status!=1)>(previous['updated'] or '',previous['status']!=1):out[ident]=item
    if not recognised or not any(timestamp_current(x['updated'],OVERFLOW_MAX_AGE,at) for x in out.values()):raise ValueError('Scottish Water data missing or overdue')
    return list(out.values())

def scottish_overflow(url):
    # Published source refreshes hourly. Cache raw normalized rows for 50 minutes,
    # but age individual readings independently; never mutate the cached status.
    with SCOTTISH_LOCK:
        now_m=time.monotonic()
        if SCOTTISH_CACHE['at'] is None or now_m-SCOTTISH_CACHE['at']>=3000:
            rows=normalize_scottish_overflow(js(url))
            SCOTTISH_CACHE.update(at=time.monotonic(),rows=rows)
        at=dt.datetime.now(UTC)
        rows=[{**r,'status':r['status'] if timestamp_current(r['updated'],OVERFLOW_MAX_AGE,at) else None} for r in SCOTTISH_CACHE['rows']]
        if not any(timestamp_current(r['updated'],OVERFLOW_MAX_AGE,at) for r in rows):raise ValueError('Scottish Water source overdue')
        return rows

WELSH_STATUS={'Overflow Operating':1,'Overflow Not Operating':0,'Overflow Not Operating (Has in the last 24 hours)':0,'Under Investigation':None}
def welsh_overflow(url):
    # Public map publication timestamp is not an individual telemetry timestamp.
    # Status is the operator's indicative map state, not a verified discharge.
    fields='objectid,asset_name,asset_location,status,GlobalID,EditDate,start_date_time_discharge,stop_date_time_discharge,Receiving_Water'
    out={};seen=set();offset=0;at=dt.datetime.now(UTC)
    count_payload=js(url+'/query?'+u.urlencode({'where':'1=1','returnCountOnly':'true','f':'json'}))
    expected=count_payload.get('count')
    if type(expected) is not int or not 0<expected<=25000:raise ValueError('Invalid Welsh Water monitor count')
    while True:
        q=u.urlencode({'where':'1=1','outFields':fields,'returnGeometry':'true','outSR':4326,'orderByFields':'objectid','resultOffset':offset,'resultRecordCount':1000,'f':'json'})
        d=js(url+'/query?'+q);rows=d.get('features')
        if not isinstance(rows,list) or d.get('spatialReference',{}).get('wkid')!=4326:raise ValueError('Invalid Welsh Water feature response')
        for f in rows:
            a=f.get('attributes') or {};g=f.get('geometry') or {};oid=a.get('objectid')
            name=txt(a.get('asset_name'));location=txt(a.get('asset_location'));raw=a.get('status')
            if oid is None or oid in seen or not name or not location or raw not in WELSH_STATUS:raise ValueError('Unrecognised or duplicate Welsh Water record')
            seen.add(oid)
            # Asset name plus grid reference survives regenerated ArcGIS object IDs.
            ident='Welsh Water:'+location+':'+name
            if ident in out:raise ValueError('Duplicate Welsh Water asset identity')
            updated=iso(a.get('EditDate'));status=WELSH_STATUS[raw]
            # Source event strings have no timezone offset. Do not invent one:
            # retain status but suppress automatic new/resolved event timing.
            if not timestamp_current(updated,OVERFLOW_MAX_AGE,at):status=None
            p=point(g.get('y'),g.get('x'))
            out[ident]={**p,'id':ident,'name':name,'detail':'Welsh Water published map indication','company':'Welsh Water','status':status,'time':None,'updated':updated,'publicationTime':updated,'sourceStatus':raw}
        if not d.get('exceededTransferLimit'):break
        if not rows or offset+len(rows)>=expected:raise ValueError('Incomplete Welsh Water pagination')
        offset+=len(rows)
    if len(seen)!=expected or not any(timestamp_current(x['updated'],OVERFLOW_MAX_AGE,at) for x in out.values()):raise ValueError('Welsh Water snapshot incomplete or overdue')
    return list(out.values())

def overflow_company(company,url):
    if company=='Scottish Water':return scottish_overflow(url)
    if company=='Welsh Water':return welsh_overflow(url)
    out=[]; offset=0; seen_oids=set()
    oid='ObjectId' if company in ('South West Water','Anglian Water') else 'OBJECTID'
    fields=oid+',Id,'+('company,status,statusStart,receivingWaterCourse,lastUpdated,latitude,longitude' if company=='South West Water' else 'Company,Status,StatusStart,ReceivingWaterCourse,LastUpdated,Latitude,Longitude')
    while True:
        q=u.urlencode({'where':'1=1','outFields':fields,'returnGeometry':'true','outSR':4326,'orderByFields':oid,'resultOffset':offset,'resultRecordCount':1000,'f':'json'})
        d=js(url+'/query?'+q); rows=d.get('features')
        if not isinstance(rows,list):raise ValueError('ArcGIS response missing features')
        for f in rows:
            a={k.lower():v for k,v in f.get('attributes',{}).items()}; g=f.get('geometry') or {}; p=point(a.get('latitude'),a.get('longitude')) or point(g.get('y'),g.get('x'))
            object_id=a.get('objectid')
            if object_id is None:raise ValueError('Monitor object ID missing')
            if object_id in seen_oids:raise ValueError('Duplicate monitor page or object ID')
            seen_oids.add(object_id)
            status=num(a.get('status')); status=status if status in (-1,0,1) else None; name=txt(a.get('receivingwatercourse') or a.get('id') or 'Monitor')
            out.append(dict(p,id=company+':'+str(a['id'] if a.get('id') not in (None,'') else object_id),name=name,detail=company,company=company,status=status,time=iso(a.get('statusstart')),updated=iso(a.get('lastupdated'))))
        if not d.get('exceededTransferLimit'):break
        if not rows or offset>25000: raise ValueError('Incomplete overflow pagination')
        offset+=len(rows)
    if not out:raise ValueError('No monitors returned')
    at=dt.datetime.now(UTC)
    if not any(timestamp_current(r['updated'],OVERFLOW_MAX_AGE,at) for r in out):raise ValueError('Overflow source timestamps missing or overdue')
    # Do not count a monitor with an old or missing timestamp as active or stopped.
    for r in out:
        if not timestamp_current(r['updated'],OVERFLOW_MAX_AGE,at):
            r['status']=None
    # Some feeds can repeat a logical monitor ID with separate ArcGIS object IDs.
    unique={}
    for row in out:
        old=unique.get(row['id'])
        if old is None or (row.get('updated') or '',row['status'] is not None)>(old.get('updated') or '',old['status'] is not None):unique[row['id']]=row
    return list(unique.values())

def overflow():
    rows=[]; coverage={}
    with cf.ThreadPoolExecutor(max_workers=min(8,len(OVERFLOW_PROVIDERS))) as pool:
        futures={pool.submit(overflow_company,name,url):name for name,url in OVERFLOW_PROVIDERS.items()}
        for f in cf.as_completed(futures):
            name=futures[f]
            try:
                data=f.result(); rows.extend(data);coverage[name]={'status':'available','monitors':len(data),'known':sum(r['status'] in (0,1) for r in data),'active':sum(r['status']==1 for r in data),'updated':max((r['updated'] for r in data if r.get('updated') and timestamp_current(r['updated'],OVERFLOW_MAX_AGE)),default=None)}
            except Exception as exc:
                coverage[name]={'status':'unavailable','monitors':None,'active':None};print(name,'overflow:',str(exc)[:160],flush=True)
    if not any(v['status']=='available' for v in coverage.values()):raise ValueError('All overflow providers unavailable')
    return {'rows':sorted(rows,key=lambda r:r['id']),'coverage':coverage}

FEEDS={'weather_grid':(weather_grid,3600,10800,'Open-Meteo • 99 regional grid points • model cloud cover, wind and interpolated precipitation, not radar'), 'weather':(weather,900,3600,'Open-Meteo • model estimates at 37 UK locations'), 'flood':(lambda: floods(include_resolutions=True),300,1200,'Environment Agency • published warnings • England; Wales coverage not verified'), 'quake':(quakes,600,3600,'Contains British Geological Survey materials © UKRI '+str(dt.datetime.now().year)+' • OGL'), 'air':(air,3600,10800,'CAMS ENSEMBLE / Open-Meteo • European AQI model estimates'), 'sewage':(overflow,600,3600,'Water companies / Stream (CC BY 4.0) Scottish Water public NRT API and Dŵr Cymru Welsh Water public map • indicative EDM • reporting regions only')}

from energy import create_feeds, source_fresh, SOURCE_MAX_AGE, OUTAGE_MAX_AGE, OPERATORS
FEEDS.update(create_feeds(js,iso,num,txt,point,fetch=fetch))
from extensions import create_feeds as create_extensions
from operations import authorized, control, set_control, report as ops_report, started as ops_started, finished as ops_finished, scheduled as ops_scheduled, worker_health
FEEDS.update(create_extensions(js,fetch,rss,iso,num,txt,point))
from coverage_registry import build as build_coverage
from waze_traffic import create_feed as create_waze_feed
FEEDS.update(create_waze_feed(js,iso,num,txt,point))
from ni_grid import create_feeds as create_ni_feeds
FEEDS.update(create_ni_feeds(js,num))
SOURCE_MAX_AGE.update({'energy_ni_demand':60,'energy_ni_generation':60,'energy_ni_wind':60})
from met_forecast import load as load_met_forecast, fresh as met_fresh
FEEDS['weather_met']=(lambda:load_met_forecast(iso,num),1800,5400,'Forecast data from MET Norway · CC BY 4.0 · four capital-city samples, not observations')
from scottish_roadworks import load as load_srwr
FEEDS['traffic_scotland_works']=(lambda:load_srwr(iso,num,txt,point),21600,172800,'Scottish Road Works Register · OGL v3.0 · daily registered phases, not live incidents')
from nrw import create_feeds as create_nrw_feeds
FEEDS.update(create_nrw_feeds(iso,num,txt,point,timestamp_current))
from rainfall import load as load_rainfall
FEEDS['rainfall_ea']=(lambda:load_rainfall(js,iso,num,txt,point),900,3600,'This uses Environment Agency rainfall data from the real-time data API (Beta) · OGL v3.0 · observed 15-minute totals')
from seismic import BGS_INDUCED, create_emsc, evidence as seismic_evidence
FEEDS.update({'quake_induced':(lambda:quakes(BGS_INDUCED),1800,7200,'Contains British Geological Survey materials © UKRI '+str(dt.datetime.now(UTC).year)+' · induced seismicity · OGL'),'quake_emsc':(create_emsc(fetch,iso,num,txt,point),1800,7200,'EMSC / SeismicPortal · CC BY 4.0 · regional reports M≥1.5')})

from met_warnings import create_feed as create_warnings, current as current_warnings
FEEDS.update(create_warnings(js,txt,point))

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
    if k=='powercuts':return [r for r in rows if r.get('customers',0)>=100 and not r.get('planned')]
    return []

def is_recent_event(k,r):
    stamp=r.get('time')
    if not stamp:return False
    try: age=(dt.datetime.now(UTC)-dt.datetime.fromisoformat(stamp)).total_seconds()
    except (ValueError,TypeError):return False
    return -60<=age<=({'quake':86400,'flood':21600,'sewage':7200,'powercuts':7200}.get(k,3600))

def major_report(k,r):
    return (k=='flood' and r.get('severity')==1
            or k=='quake' and (r.get('magnitude') or 0)>=4
            or k=='powercuts' and (r.get('customers') or 0)>=5000)

def material_update(k,old,new):
    if k=='flood':return old.get('severity')!=new.get('severity')
    if k=='quake':return abs((new.get('magnitude') or 0)-(old.get('magnitude') or 0))>=.5
    if k=='powercuts':
        a,b=old.get('customers',0),new.get('customers',0)
        if abs(a-b)>=max(100,a*.25):return True
        x,y=old.get('etr'),new.get('etr')
        if x and y:return abs((dt.datetime.fromisoformat(x)-dt.datetime.fromisoformat(y)).total_seconds())>=3600
    return False

def incident_identity(k,r):
    return str(r['id']) if k in ('flood','quake') else str(r['id'])+':'+str(r.get('time'))

def reporting_provider(k,r,coverage):
    if k not in ('sewage','powercuts'):return True
    v=(coverage or {}).get(r.get('company'),{})
    return v.get('status')=='available' and (source_fresh(v.get('updated'),OUTAGE_MAX_AGE) if k=='powercuts' else timestamp_current(r.get('updated'),OVERFLOW_MAX_AGE))

def confirmed_resolutions(k,rows,explicit,previous,coverage,baseline):
    # Retain only explicit source evidence matched to a previously known report.
    if k not in ('flood','sewage','powercuts'):return []
    prior={r['id']:r for r in previous.get('resolutions',[])}
    if baseline:
        prior.update({r['id']:r for r in event_candidates(k,previous.get('rows') or []) if reporting_provider(k,r,previous.get('coverage'))})
    if k=='sewage':
        explicit=[{**r,'resolvedAt':r.get('time'),'resolution':'Monitor indicates overflow stopped'} for r in rows if r.get('status')==0]
    active_ids={r['id'] for r in rows if k!='sewage' or r.get('status')==1}
    out=[]
    for evidence in explicit:
        old=prior.get(evidence.get('id'));stamp=evidence.get('resolvedAt')
        if not old or evidence['id'] in active_ids or not timestamp_current(stamp,7200,future=60) or not old.get('time') or stamp<=old['time']:continue
        if k=='powercuts' and evidence.get('time')!=old['time']:continue
        if k=='sewage' and not reporting_provider(k,evidence,coverage):continue
        if k=='powercuts' and not reporting_provider(k,old,coverage):continue
        if old.get('resolvedAt') and old['resolvedAt']!=stamp:continue
        if 'lat' not in old or 'lon' not in old:continue
        out.append({**old,'resolvedAt':stamp,'resolution':evidence['resolution'],**({'updated':evidence['updated']} if k=='sewage' else {})})
    return out

def provider_incomplete(v):
    return v.get('status')!='available' or bool(v.get('partial') or v.get('reconciliation',{}).get('withheld'))

def reconciled_source_set(coverage):
    # Track changes in reporting source composition, not only operator coverage.
    return {(name,label) for name,v in (coverage or {}).items() if v.get('status')=='available'
            for label,s in v.get('reconciliation',{}).get('sources',{}).items() if s.get('status')=='available'}

def reconciliation_alert_baseline(row,previous,prior=None):
    evidence=row.get('sourceEvidence')
    if not evidence:return True
    old=previous.get('coverage',{}).get(row.get('company'),{}).get('reconciliation',{})
    # A recovering feed or a previously withheld conflict is not a new incident.
    if any(x.get('id')==row.get('id') for x in old.get('withheldRecords',[])):return False
    common={s for s in evidence.get('agreeingSources',[]) if old.get('sources',{}).get(s,{}).get('status')=='available'
            and source_fresh(old['sources'][s].get('updated'),OUTAGE_MAX_AGE)}
    if prior and prior.get('sourceEvidence'):
        common &= set(prior['sourceEvidence'].get('agreeingSources',[]))
    return bool(common)

def store(k,rows):
    coverage=rows.get('coverage') if isinstance(rows,dict) else None
    explicit=rows.get('resolutions',[]) if isinstance(rows,dict) else []
    if isinstance(rows,dict): rows=rows['rows']
    with LOCK:
        previous=STATE.get(k,{}); old=SEEN.get(k); candidates=event_candidates(k,rows)
        token_for=lambda r:str(r['id'])+':'+str(r.get('time'))
        ids={token_for(r) for r in candidates}
        majors={token_for(r)+':major' for r in candidates if major_report(k,r)}
        baseline=old is not None and not previous.get('error') and timestamp_current(previous.get('fetchedAt'),FEEDS[k][2])
        resolutions=confirmed_resolutions(k,rows,explicit,previous,coverage,baseline)
        if baseline:
            before={incident_identity(k,r):r for r in previous.get('rows') or []} if k in ('flood','quake','powercuts') else {}
            for r in candidates:
                token=token_for(r);prior=before.get(incident_identity(k,r))
                eligible_before=prior is not None and bool(event_candidates(k,[prior]))
                escalation=prior is not None and not major_report(k,prior) and major_report(k,r) and token+':major' not in old
                fresh_new=token not in old and not eligible_before and is_recent_event(k,r)
                recent_update=any(e.get('topic')==k and incident_identity(k,e)==incident_identity(k,r) and timestamp_current(e.get('detectedAt'),300) for e in EVENT)
                updated=eligible_before and material_update(k,prior,r) and not recent_update
                baseline_ok=(not coverage or previous.get('coverage',{}).get(r.get('company'),{}).get('status')=='available') and reporting_provider(k,r,coverage) and (k!='powercuts' or source_fresh(previous.get('coverage',{}).get(r.get('company'),{}).get('updated'),OUTAGE_MAX_AGE))
                if (fresh_new or escalation or updated) and baseline_ok and (k!='powercuts' or reconciliation_alert_baseline(r,previous,prior)) and r.get('time') and 'lat' in r and 'lon' in r:
                    kind='major' if escalation or major_report(k,r) else 'update' if updated else 'new'
                    stamp=now()
                    event_token=token+':major' if escalation else token+':update:'+stamp if updated else token
                    EVENT.append(dict(r,topic=k,eventId=k+':'+event_token,detectedAt=stamp,escalated=escalation,incidentKind=kind))
            prior_closed={(r['id'],r['resolvedAt']) for r in previous.get('resolutions',[])}
            for r in resolutions:
                if (r['id'],r['resolvedAt']) not in prior_closed:
                    token=token_for(r)+':resolved:'+r['resolvedAt']
                    if token not in old:
                        EVENT.append(dict(r,topic=k,eventId=k+':'+token,detectedAt=now(),incidentKind='resolved'))
                        ids.add(token)
        SEEN[k]=ids | majors | (old or set())
        if len(SEEN[k])>15000:SEEN[k]=ids | majors | {e['eventId'].split(':',1)[1] for e in EVENT if e.get('topic')==k}
        del EVENT[:-50]
        STATE[k]={'rows':rows,'fetchedAt':now(),'error':None,'source':FEEDS[k][3],**({'coverage':coverage} if coverage is not None else {}),**({'resolutions':resolutions} if k in ('flood','sewage','powercuts') else {})}
        if coverage is not None and {n for n,v in coverage.items() if v['status']=='available'} != {n for n,v in previous.get('coverage',{}).items() if v['status']=='available'}: HISTORY[k]=[]
        if k=='powercuts' and reconciled_source_set(coverage)!=reconciled_source_set(previous.get('coverage')):HISTORY[k]=[]
        if k in MODEL_MAX_AGE and {r['id'] for r in rows}!={r['id'] for r in previous.get('rows') or []}:HISTORY[k]=[]
        h=HISTORY.setdefault(k,[]); h.append({'time':now(),'value':history_value(k,rows)}); del h[:-288]
        persist()

def persist(force=False):
    # Bound synchronous file writes even when multiple feeds finish together.
    global LAST_PERSIST
    if os.getenv('NO_POLL')=='1' or os.getenv('DISABLE_CACHE')=='1':return
    if not force and time.monotonic()-LAST_PERSIST<60:return
    LAST_PERSIST=time.monotonic()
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
                if k in ('sewage','powercuts') and isinstance(v,dict):
                    # Preserve previous coverage for history comparison, not as a live provider state.
                    STATE[k]={'rows':None,'fetchedAt':None,'source':FEEDS[k][3],'coverage':v}
    except (OSError,ValueError,TypeError,KeyError,AttributeError):pass

def retry_delay(interval,failures):
    return min(interval,60*2**min(max(0,failures-1),5))

def rate_limit_delay(interval,failures,retry=None,at=None):
    # Without a Retry-After header, successive 429s increase the cooldown.
    delay=max(interval,min(21600,interval*2**min(max(failures-1,0),6)))
    if retry:
        try:seconds=int(retry)
        except (ValueError,TypeError):
            stamp=iso(retry);seconds=(dt.datetime.fromisoformat(stamp)-(at or dt.datetime.now(UTC))).total_seconds() if stamp else 0
        delay=max(delay,min(86400,seconds))
    return delay

def worker(k):
    fn,interval,_,source=FEEDS[k]
    failures=0
    while not STOP.is_set():
        delay=interval
        began=time.monotonic()
        ops_started(k)
        try:
            response=fn()
            store(k,response)
            rr=response['rows'] if isinstance(response,dict) else response
            ops_finished(k,True,round((time.monotonic()-began)*1000),len(rr),history_value(k,rr),isinstance(response,dict) and any(provider_incomplete(v) for v in response.get('coverage',{}).values()))
            failures=0
        except Exception as e:
            failures+=1
            ops_finished(k,False,round((time.monotonic()-began)*1000))
            with LOCK:STATE.setdefault(k,{'rows':None,'fetchedAt':None,'source':source})['error']=str(e)[:160]
            print(k,'feed error:',str(e),flush=True)
            if getattr(e,'code',None)==429:
                delay=rate_limit_delay(interval,failures,(getattr(e,'headers',None) or {}).get('Retry-After'))
            else:delay=retry_delay(interval,failures)
        # Spread simultaneous provider retries; never shorten upstream cooldown.
        delay+=random.uniform(0,min(30,delay*.05))
        ops_scheduled(k,delay)
        STOP.wait(delay)


def snapshot():
    with LOCK:
        result={}; at=dt.datetime.now(UTC)
        for k,(_,_,ttl,source) in FEEDS.items():
            d=STATE.get(k,{'rows':None,'fetchedAt':None,'error':None,'source':source}); stamp=d.get('fetchedAt'); age=(at-dt.datetime.fromisoformat(stamp)).total_seconds() if stamp else None
            status='pending' if not stamp and not d.get('error') else 'unavailable' if not stamp else 'stale' if d.get('error') or age>ttl else 'available'
            # A recent HTTP response does not make an old source observation current.
            if status=='available' and k in MODEL_MAX_AGE:
                d={**d,'rows':[r for r in d['rows'] or [] if timestamp_current(r.get('time'),MODEL_MAX_AGE[k],at)]}
                if not d['rows']:status='stale'
            if status=='available' and k in ('coastal','marine','scottish_levels','english_levels','rainfall_ea','observations_nrw'):
                d={**d,'rows':[r for r in d['rows'] or [] if timestamp_current(r.get('time'),7200,at)]}
                if not d['rows']:status='stale'
            if status=='available' and k=='outlook_nrw' and not any(timestamp_current(r.get('time'),172800,at) for r in d['rows'] or []):status='stale'
            if status=='available' and k=='traffic_scotland_works':
                rr=d['rows'] or []
                if rr and not all(timestamp_current(r.get('archiveAt'),172800,at) for r in rr):status='stale'
                else:d={**d,'rows':[r for r in rr if r.get('start','')<=at.isoformat()<=r.get('end','')]}
            if status=='available' and k=='weather_warnings':
                d={**d,'rows':current_warnings(d['rows'],at)}
            if status=='available' and k=='traffic_ni_works':
                d={**d,'rows':[r for r in d['rows'] or [] if r.get('start','')<=at.isoformat()<=r.get('end','')]}
            if status=='available' and k=='weather_met':
                d={**d,'rows':[r for r in d['rows'] or [] if met_fresh(r,at)]}
                if not d['rows']:status='stale'
            if status=='available' and k=='radar':
                d={**d,'rows':[r for r in d['rows'] or [] if timestamp_current(r.get('time'),9000,at,120)]}
                if not any(timestamp_current(r.get('time'),2700,at,120) for r in d['rows']):status='stale'
            if status=='available' and k in SOURCE_MAX_AGE:
                measured=max((r['time'] for r in d['rows'] or [] if r.get('time')),default=None)
                if not source_fresh(measured,SOURCE_MAX_AGE[k],at):status='stale'
            if status=='available' and k=='energy_forecast':
                if not any(source_fresh(r.get('published'),1440,at) and r.get('time','')>at.isoformat() for r in d['rows'] or []):status='stale'
            snapshot_history=HISTORY.get(k,[])[:]
            if k in MODEL_MAX_AGE and len(d.get('rows') or [])!=len(STATE.get(k,{}).get('rows') or []):snapshot_history=[]
            if k=='sewage' and ('coverage' in d or d.get('rows') is None):
                # The dataset may still be fetch-fresh while individual monitors age out.
                # Keep unknown monitors, but never count their old status as active.
                rows=[r if timestamp_current(r.get('updated'),OVERFLOW_MAX_AGE,at) else {**r,'status':None} for r in d.get('rows') or []]
                previous_coverage=d.get('coverage',{})
                grouped={name:[] for name in OVERFLOW_PROVIDERS}
                for r in rows:
                    if r.get('company') in grouped:grouped[r['company']].append(r)
                coverage={}
                reporting=set()
                for name in OVERFLOW_PROVIDERS:
                    v=dict(previous_coverage.get(name,{}))
                    provider_rows=grouped[name]
                    if v.get('status')=='available' and status=='available' and any(timestamp_current(r.get('updated'),OVERFLOW_MAX_AGE,at) for r in provider_rows):
                        reporting.add(name);v.update(monitors=len(provider_rows),known=sum(r.get('status') in (0,1) for r in provider_rows),active=sum(r.get('status')==1 for r in provider_rows))
                    else:
                        v.update(status='pending' if status=='pending' else 'stale' if v.get('status')=='available' else 'unavailable',monitors=None,known=None,active=None)
                    coverage[name]=v
                rows=[r for r in rows if r.get('company') in reporting]
                if reporting!={n for n,v in previous_coverage.items() if v.get('status')=='available'}:snapshot_history=[]
                d={**d,'rows':rows if d.get('rows') is not None else None,'coverage':coverage}
                if status=='available' and not reporting:status='stale'
            if k=='powercuts':
                # A provider can age out between polls. Never keep its stale rows in
                # a still-available partial feed, or report stale coverage as live.
                coverage={}
                for name in OPERATORS:
                    v=dict(d.get('coverage',{}).get(name,{}))
                    provider_rows=[r for r in d.get('rows') or [] if r.get('company')==name]
                    if v.get('status')=='available':
                        if status!='available' or not source_fresh(v.get('updated'),OUTAGE_MAX_AGE,at) or any(not source_fresh(r.get('updated'),OUTAGE_MAX_AGE,at) for r in provider_rows):
                            v.update(status='pending' if status=='pending' else 'stale',customers=None,incidents=None)
                    else:v.update(status=v.get('status','pending' if status=='pending' else 'unavailable'),customers=None,incidents=None)
                    coverage[name]=v
                reporting={n for n,v in coverage.items() if v['status']=='available'}
                if reporting!={n for n,v in d.get('coverage',{}).items() if v.get('status')=='available'}:snapshot_history=[]
                d={**d,'coverage':coverage,'rows':[r for r in d['rows'] if r.get('company') in reporting] if d.get('rows') is not None else None}
                if status=='available' and not reporting:status='stale'
            if k in ('flood','sewage','powercuts'):
                d={**d,'resolutions':[r for r in d.get('resolutions',[]) if status=='available' and timestamp_current(r.get('resolvedAt'),7200) and reporting_provider(k,r,d.get('coverage'))]}
            result[k]={**d,**({'configuredProviders':list(OVERFLOW_PROVIDERS)} if k=='sewage' else {}),'error': 'Upstream request failed' if d.get('error') else None,'status':status,'history':snapshot_history,'count':count(k,d['rows']) if status=='available' and d.get('rows') is not None else None}
        return {'generatedAt':now(),'feeds':result,'coverageMatrix':build_coverage(result),'seismicEvidence':seismic_evidence(result),'events':[e for e in EVENT if (at-dt.datetime.fromisoformat(e['detectedAt'])).total_seconds()<900]}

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
    return {**snap,'feeds':feeds,'coverageMatrix':build_coverage(feeds),'seismicEvidence':seismic_evidence(feeds),'control':control()}

# Short-lived shared snapshot bounds repeated expiry scans and serialization work
# for concurrent OBS/browser/health requests. Direct snapshot() remains uncached.
API_LOCK=threading.Lock()
API_CACHE={'at':-float('inf'),'snapshot':None}
def api_snapshot():
    if os.getenv('NO_POLL')=='1' or os.getenv('DISABLE_CACHE')=='1':return snapshot()
    with API_LOCK:
        t=time.monotonic()
        if API_CACHE['snapshot'] is None or t-API_CACHE['at']>=1:
            API_CACHE.update(at=t,snapshot=snapshot())
        return API_CACHE['snapshot']

class BoundedHTTPServer(ThreadingHTTPServer):
    daemon_threads=True
    request_queue_size=64
    def __init__(self,*args,**kwargs):
        self.slots=threading.BoundedSemaphore(48)
        super().__init__(*args,**kwargs)
    def get_request(self):
        sock,addr=super().get_request()
        sock.settimeout(15)
        return sock,addr
    def process_request(self,request,client_address):
        if not self.slots.acquire(blocking=False):
            try:
                request.settimeout(.2)
                request.sendall(b'HTTP/1.1 503 Service Unavailable\r\nContent-Length: 0\r\nConnection: close\r\nRetry-After: 3\r\n\r\n')
            except OSError:pass
            self.shutdown_request(request)
            return
        try:super().process_request(request,client_address)
        except BaseException:
            self.slots.release()
            raise
    def process_request_thread(self,request,client_address):
        try:super().process_request_thread(request,client_address)
        finally:self.slots.release()

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT/'public'),**kwargs)
    def list_directory(self,path):
        self.send_error(404,'Not found')
        return None
    def do_HEAD(self):
        self.do_GET()
    def end_headers(self):
        # HTML and executable assets must revalidate after a Railway rollout.
        if u.urlsplit(self.path).path.endswith(('.html','.js','.css')) or u.urlsplit(self.path).path in ('/','/broadcast'):
            self.send_header('Cache-Control','no-cache')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Permissions-Policy','camera=(), microphone=(), geolocation=()')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://tilecache.rainviewer.com; connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'self'")
        super().end_headers()
    def ops_json(self,data,status=200):
        b=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(b)));self.end_headers()
        if self.command!='HEAD':
            try:self.wfile.write(b)
            except (BrokenPipeError,ConnectionResetError):pass
    def do_POST(self):
        if u.urlsplit(self.path).path!='/api/ops/control':self.ops_json({'error':'Not found'},404);return
        if not authorized(self.headers.get('Authorization')):self.ops_json({'error':'Unauthorized'},401);return
        if self.headers.get('Content-Type','').split(';',1)[0].strip().lower()!='application/json':
            self.ops_json({'error':'Expected application/json'},415);return
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 1<=size<=1024:raise ValueError('Invalid request length')
            self.connection.settimeout(5)
            data=json.loads(self.rfile.read(size))
            self.ops_json(set_control(data))
        except (ValueError,OSError):self.ops_json({'error':'Invalid control request'},400)
    def do_GET(self):
        p=u.urlsplit(self.path).path
        if p=='/api/ops':
            if not authorized(self.headers.get('Authorization')):self.ops_json({'error':'Unauthorized'},401);return
            self.ops_json(ops_report(api_snapshot()));return
        if p=='/ops':self.path='/ops.html';p='/ops.html'
        if p in ('/api/live','/api/broadcast','/health','/ready'):
            snap=api_snapshot()
            statuses={k:v['status'] for k,v in snap['feeds'].items()}
            core=('weather','weather_grid','flood','quake','air','sewage')
            ready=all(statuses.get(k)=='available' for k in core)
            partial=[k for k,v in snap['feeds'].get('sewage',{}).get('coverage',{}).items() if v.get('status')!='available']
            data=snap if p=='/api/live' else broadcast_snapshot(snap) if p=='/api/broadcast' else {'ok':True if p=='/health' else ready,'ready':ready,'revision':os.getenv('RAILWAY_GIT_COMMIT_SHA') or os.getenv('BRITAIN_LIVE_REVISION'),'feeds':statuses,'partialOverflowProviders':partial,'workers':worker_health(),'partialPowercutProviders':[k for k,v in snap['feeds'].get('powercuts',{}).get('coverage',{}).items() if provider_incomplete(v)]}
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
            try:
                if self.command!='HEAD':self.wfile.write(b)
            except (BrokenPipeError,ConnectionResetError):pass
            return
        if p=='/broadcast':self.path='/index.html'
        if self.command=='HEAD':super().do_HEAD()
        else:super().do_GET()

if __name__=='__main__':
    if os.getenv('NO_POLL')!='1':
        restore()
        for k in FEEDS:threading.Thread(target=worker,args=(k,),daemon=True).start()
    server=BoundedHTTPServer(('0.0.0.0',int(os.getenv('PORT','8080'))),Handler);print('Britain Live listening',server.server_address,flush=True)
    try:server.serve_forever()
    finally:
        STOP.set();server.server_close()
        with LOCK:persist(force=True)
