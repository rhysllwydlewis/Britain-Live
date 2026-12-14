"""Additional independent public feeds; data is never inferred from an empty response."""
import datetime as dt, re, csv, io, math
from urllib.parse import urlencode,urlsplit
import xml.etree.ElementTree as ET
UTC=dt.timezone.utc
EA='https://environment.data.gov.uk/flood-monitoring/'
TRAFFIC='https://traffic.wales/feeds/incidents-events/rss.xml'
TRAFFIC_NI='https://rss.trafficwatchni.com/trafficwatchni_incidents_rss.xml'
SEPA='https://timeseries.sepa.org.uk/KiWIS/KiWIS'
TFL='https://api.tfl.gov.uk/Road/all/Disruption?stripContent=true'
MARINE='https://marine-api.open-meteo.com/v1/marine'
SEA_SITES=(('Western Approaches',49.8,-6.8),('English Channel',50.2,-1.2),('Southern North Sea',52.1,2.1),('Cardigan Bay',52.3,-5.1),('Irish Sea',53.7,-5.1),('North Channel',55.1,-5.7),('Outer Hebrides',57.5,-8.5),('Northern North Sea',57.7,0.6),('Shetland waters',60.4,-1.9),('Celtic Sea',50.7,-8.2))

REPD='https://assets.publishing.service.gov.uk/media/6af42ff0a4004bdbe54e54a5/REPD_Publication_Q3_2026.csv'
def grid_latlon(e,n):
    # Inverse British National Grid projection (Airy 1830). For a national
    # broadcast approximate OSGB36 angles suffice; round to 0.02 degrees.
    a,b,f0=6377563.396,6356256.909,0.9996012717
    lat0,lon0=math.radians(49),math.radians(-2)
    e0,n0=400000,-100000
    ecc=1-b*b/(a*a);q=(a-b)/(a+b);lat=lat0;m=0
    for _ in range(15):
        lat+=(n-n0-m)/(a*f0)
        m=b*f0*((1+q+1.25*q*q+1.25*q**3)*(lat-lat0)-(3*q+3*q*q+2.625*q**3)*math.sin(lat-lat0)*math.cos(lat+lat0)+(1.875*q*q+1.875*q**3)*math.sin(2*(lat-lat0))*math.cos(2*(lat+lat0))-35/24*q**3*math.sin(3*(lat-lat0))*math.cos(3*(lat+lat0)))
        if abs(n-n0-m)<.001:break
    s=math.sin(lat);t=math.tan(lat);nu=a*f0/math.sqrt(1-ecc*s*s);rho=a*f0*(1-ecc)/(1-ecc*s*s)**1.5;eta=nu/rho-1;de=e-e0
    phi=lat-t/(2*rho*nu)*de**2+t/(24*rho*nu**3)*(5+3*t*t+eta-9*t*t*eta)*de**4-t/(720*rho*nu**5)*(61+90*t*t+45*t**4)*de**6
    lam=lon0+de/(nu*math.cos(lat))-(nu/rho+2*t*t)*de**3/(6*nu**3*math.cos(lat))+(5+28*t*t+24*t**4)*de**5/(120*nu**5*math.cos(lat))
    return round(math.degrees(phi)*50)/50,round(math.degrees(lam)*50)/50

def create_feeds(js,fetch,rss,iso,num,txt,point):
    def coast():
        result=js(EA+'id/stations?type=TideGauge&unitName=mAOD')
        items=result.get('items')
        if not isinstance(items,list) or not items:raise ValueError('No tide gauge stations')
        now=dt.datetime.now(UTC); out={}
        for s in items:
            if not isinstance(s,dict):continue
            measures=s.get('measures') or []
            if isinstance(measures,dict):measures=[measures]
            for m in measures:
                if not isinstance(m,dict):continue
                identity=m.get('@id','')
                # Common vertical datum only; do not mix local chart datum and mAOD.
                if m.get('unitName')!='mAOD' and not (isinstance(identity,str) and identity.endswith('-mAOD')):continue
                reading=m.get('latestReading') or {};stamp=iso(reading.get('dateTime'));value=num(reading.get('value'))
                p=point(s.get('lat'),s.get('long'))
                if not stamp or value is None or not p or not -300<=(now-dt.datetime.fromisoformat(stamp)).total_seconds()<=7200:continue
                k=str(s.get('stationReference') or s.get('@id') or identity)
                row={**p,'id':k,'name':txt(s.get('label')) or k,'time':stamp,'value':value,'unit':'mAOD'}
                if k not in out or stamp>out[k]['time']:out[k]=row
        # The station listing may omit or cache inline latestReading. Join the
        # documented latest-readings endpoint to the measure IDs instead.
        if len(out)<max(1,len(items)//2):
            try:
                readings=js(EA+'data/readings?stationType=TideGauge&unitName=mAOD&latest&_limit=1000').get('items')
                if not isinstance(readings,list):raise ValueError('Invalid tide readings')
            except Exception:
                # A supplemental request must not invalidate already verified gauge readings.
                if not out:raise
                readings=[]
            by_measure={}
            for reading in readings:
                if not isinstance(reading,dict):continue
                ref=reading.get('measure')
                if isinstance(ref,dict):ref=ref.get('@id')
                if isinstance(ref,str):
                    key=ref.rsplit('/',1)[-1];stamp=iso(reading.get('dateTime'))
                    old=by_measure.get(key,{})
                    if stamp and stamp>(iso(old.get('dateTime')) or ''):by_measure[key]=reading
            for s in items:
                if not isinstance(s,dict):continue
                measures=s.get('measures') or []
                if isinstance(measures,dict):measures=[measures]
                for m in measures:
                    if not isinstance(m,dict):continue
                    identity=m.get('@id','')
                    if not isinstance(identity,str) or not identity or (m.get('unitName')!='mAOD' and not identity.endswith('-mAOD')):continue
                    reading=by_measure.get(identity.rsplit('/',1)[-1],{});stamp=iso(reading.get('dateTime'));value=num(reading.get('value'));p=point(s.get('lat'),s.get('long'))
                    if not stamp or value is None or not p or not -300<=(now-dt.datetime.fromisoformat(stamp)).total_seconds()<=7200:continue
                    k=str(s.get('stationReference') or s.get('@id') or identity)
                    if k not in out or stamp>out[k]['time']:out[k]={**p,'id':k,'name':txt(s.get('label')) or k,'time':stamp,'value':value,'unit':'mAOD'}
        if not out:raise ValueError('No fresh tide gauge measurements')
        return sorted(out.values(),key=lambda r:r['name'])
    def marine():
        params={'latitude':','.join(str(s[1]) for s in SEA_SITES),'longitude':','.join(str(s[2]) for s in SEA_SITES),'current':'wave_height,wave_period,wave_direction','timezone':'UTC','cell_selection':'sea','forecast_days':1}
        response=js(MARINE+'?'+urlencode(params));out=[];now=dt.datetime.now(UTC)
        if not isinstance(response,list) or len(response)!=len(SEA_SITES):raise ValueError('Unexpected marine sample count')
        for (name,lat,lon),row in zip(SEA_SITES,response):
            if not isinstance(row,dict):continue
            current=row.get('current') or {};stamp=iso(current.get('time'));height=num(current.get('wave_height'));period=num(current.get('wave_period'));direction=num(current.get('wave_direction'))
            if not stamp or height is None or height<0 or not -300<=(now-dt.datetime.fromisoformat(stamp)).total_seconds()<=7200:continue
            out.append({'id':name,'name':name,'lat':lat,'lon':lon,'time':stamp,'value':height,'period':period if period is not None and period>0 else None,'direction':direction if direction is not None and 0<=direction<=360 else None})
        if not out:raise ValueError('No fresh marine model samples')
        return out
    def road_feed(url,nation,strict_links=False):
        raw=fetch(url);root=ET.fromstring(raw)
        if root.tag.split('}')[-1].lower()=='rss' and not any(c.tag.split('}')[-1].lower()=='channel' for c in root):raise ValueError('Missing RSS channel')
        entries=rss(raw);out={};missing_identity=0;rejected_links=0
        for r in entries:
            title=txt(r.get('title')); key=r.get('guid') or r.get('link')
            if not title or not key:
                missing_identity+=1;continue
            p={}; parts=r.get('point','').split()
            if len(parts)==2:p=point(*parts)
            if not p:p=point(r.get('lat'),r.get('long') or r.get('lon'))
            stamp=iso(r.get('pubdate') or r.get('updated') or r.get('date'))
            link=r.get('link') or '';parts_url=urlsplit(link)
            host=(parts_url.hostname or '').lower()
            # Older official RSS items may publish HTTP links. Upgrade only the known NI website hosts, preserving the path, query and fragment.
            if strict_links and parts_url.scheme=='http' and host in ('trafficwatchni.com','www.trafficwatchni.com') and parts_url.netloc.lower()==host:
                link=parts_url._replace(scheme='https').geturl();parts_url=urlsplit(link)
            safe=parts_url.scheme=='https' and parts_url.netloc.lower()==host and host in (('trafficwatchni.com','www.trafficwatchni.com') if strict_links else ('traffic.wales','www.traffic.wales','trafficwatchni.com','www.trafficwatchni.com'))
            if strict_links and not safe:
                rejected_links+=1;continue
            out[str(key)]={**p,'id':nation+':'+str(key),'name':title[:160],'time':stamp,'detail':txt(r.get('description'))[:280],'nation':nation,'url':link if safe else None}
        if entries and not out:raise ValueError(f'Unrecognised traffic feed: {len(entries)} entries, {missing_identity} missing title/identity, {rejected_links} non-approved links')
        return list(out.values())
    def traffic():return road_feed(TRAFFIC,'Wales')
    def traffic_ni():return road_feed(TRAFFIC_NI,'Northern Ireland',True)
    def scottish_levels():
        # SEPA's documented latest stage layer. Local gauge datums are not comparable;
        # this is not an official flood warning or a ranking of flood risk.
        params={'service':'kisters','type':'queryServices','datasource':0,'request':'getTimeseriesValueLayer','timeseriesgroup_id':41804,'format':'geojson','returnfields':'timestamp,ts_value,q_code','metadata':'true','md_returnfields':'station_name,station_no,ts_path,ts_unitsymbol,stationparameter_name'}
        data=js(SEPA+'?'+urlencode(params));at=dt.datetime.now(UTC);out={}
        if not isinstance(data,dict) or data.get('type')!='FeatureCollection' or not isinstance(data.get('features'),list):raise ValueError('Invalid SEPA level response')
        for feature in data['features']:
            if not isinstance(feature,dict):continue
            p=feature.get('properties') or {};g=feature.get('geometry') or {}
            if not isinstance(p,dict) or not isinstance(g,dict) or p.get('stationparameter_name')!='Level' or p.get('ts_unitsymbol')!='m':continue
            quality=num(p.get('q_code'));stamp=iso(p.get('timestamp'));value=num(p.get('ts_value'));ident=txt(p.get('station_no'));name=txt(p.get('station_name'))
            if quality not in (50,100,140,254) or not stamp or value is None or not ident or not name or not -300<=(at-dt.datetime.fromisoformat(stamp)).total_seconds()<=7200:continue
            coords=g.get('coordinates');coord=point(coords[1],coords[0]) if g.get('type')=='Point' and isinstance(coords,list) and len(coords)==2 else {}
            if not coord:continue
            row={**coord,'id':'SEPA:'+ident,'name':name,'time':stamp,'value':value,'unit':'m','quality':int(quality)}
            if ident not in out or stamp>out[ident]['time']:out[ident]=row
        if not out:raise ValueError('No recent usable Scottish gauge readings')
        return sorted(out.values(),key=lambda x:x['name'])
    def traffic_london():
        # TfL's current-disruptions endpoint has a published, keyless JSON schema.
        # Dates and recurring schedules are checked independently; no inferred coordinates.
        payload=js(TFL);at=dt.datetime.now(UTC);out={};recognised=0
        if not isinstance(payload,list) or len(payload)>5000:raise ValueError('Invalid TfL road disruptions response')
        for item in payload:
            if not isinstance(item,dict):raise ValueError('Invalid TfL road disruption')
            ident=txt(item.get('id'));name=txt(item.get('location'));start=iso(item.get('startDateTime'));end=iso(item.get('endDateTime'));stamp=iso(item.get('lastModifiedTime') or item.get('currentUpdateDateTime'))
            if not ident or not name or not start or not end or not stamp:raise ValueError('Incomplete TfL road disruption')
            recognised+=1
            start_at,end_at,updated=map(dt.datetime.fromisoformat,(start,end,stamp))
            if end_at<start_at or updated>at+dt.timedelta(minutes=5):raise ValueError('Invalid TfL disruption dates')
            if not start_at<=at<=end_at or item.get('isProvisional') is True:continue
            schedules=item.get('recurringSchedules') or []
            if not isinstance(schedules,list):raise ValueError('Invalid TfL recurring schedule')
            if schedules:
                intervals=[]
                for schedule in schedules:
                    if not isinstance(schedule,dict):raise ValueError('Invalid TfL schedule entry')
                    a,b=iso(schedule.get('startTime')),iso(schedule.get('endTime'))
                    if not a or not b:raise ValueError('Incomplete TfL schedule entry')
                    intervals.append((dt.datetime.fromisoformat(a),dt.datetime.fromisoformat(b)))
                if not any(a<=at<=b for a,b in intervals):continue
            geo=item.get('geography') or {};coords=geo.get('coordinates') if isinstance(geo,dict) and geo.get('type')=='Point' else None
            p=point(coords[1],coords[0]) if isinstance(coords,list) and len(coords)==2 else {}
            detail=' · '.join(filter(None,(txt(item.get('severity')),txt(item.get('subCategory') or item.get('category')),txt(item.get('currentUpdate') or item.get('comments')))))
            row={**p,'id':'London:'+ident,'name':name[:160],'time':stamp,'detail':detail[:280],'nation':'England (London)','severity':txt(item.get('severity')),'url':'https://tfl.gov.uk/traffic/status/'}
            if ident in out and out[ident]['time']>stamp:continue
            out[ident]=row
        if payload and not recognised:raise ValueError('Unrecognised TfL response')
        return list(out.values())
    def water_resources():
        # Official weekly publication, not a live incident or drinking-water test.
        now=dt.datetime.now(UTC)
        base='/government/publications/dry-weather-and-drought-in-england-'
        candidates=[]
        for year in (now.year,now.year-1):
            parent=base+str(year)+'-summary-reports'
            try: listing=js('https://www.gov.uk/api/content'+parent)
            except Exception:continue
            for attachment in (listing.get('details') or {}).get('attachments',[]):
                path=attachment.get('url','');title=txt(attachment.get('title'))
                if not isinstance(path,str) or not path.startswith(parent+'/') or not re.fullmatch(r'/[a-z0-9/-]+',path):continue
                match=re.search(r'(\d{1,2}) ([A-Za-z]+) (\d{4})
        raw=fetch(REPD)
        try:decoded=raw.decode('utf-8-sig')
        except UnicodeDecodeError:decoded=raw.decode('cp1252')
        reader=csv.DictReader(io.StringIO(decoded))
        required={'Ref ID','Site Name','Technology Type','Installed Capacity (MWelec)','Development Status (short)','X-coordinate','Y-coordinate','Country'}
        if not required.issubset(reader.fieldnames or []):raise ValueError('Unexpected REPD schema')
        out={}
        for r in reader:
            if r['Development Status (short)'].strip()!='Operational' or r['Country'].strip() not in ('England','Scotland','Wales'):continue
            cap=num(r['Installed Capacity (MWelec)']);e=num(r['X-coordinate']);n=num(r['Y-coordinate'])
            if cap is None or cap<20 or e is None or n is None or not -200000<=e<=1000000 or not -100000<=n<=1500000:continue
            lat,lon=grid_latlon(e,n);p=point(lat,lon)
            if not p or not r['Ref ID']:continue
            key=r['Ref ID'];out[key]={**p,'id':key,'name':txt(r['Site Name'])[:100],'technology':txt(r['Technology Type']),'value':cap,'time':'2026-11-13T00:00:00+00:00'}
        if not out:raise ValueError('No operational REPD projects')
        return sorted(out.values(),key=lambda x:-x['value'])[:200]
    return {'water_resources':(water_resources,21600,43200,'Environment Agency weekly drought reports · Crown copyright · OGL v3.0 · England only'),
            'energy_sites':(sites,86400,172800,'DESNZ REPD October 2026, published 13 Nov · OGL v3.0 · selected operational projects ≥20 MW · approximate locations, not live output'),
            'marine':(marine,1800,5400,'Open-Meteo Marine API · model wave height and period at offshore samples · not navigational advice'),
            'scottish_levels':(scottish_levels,900,3600,'SEPA hydrometric data · Open Government Licence v3.0 · provisional local gauge levels, not warnings'),
            'traffic_london':(traffic_london,300,1200,'Powered by TfL Open Data · published London road disruptions · not all England'),
            'traffic_ni':(traffic_ni,600,1800,'DfI Traffic Information and Control Centre · TrafficWatchNI · trunk roads and motorways'),
            'coastal':(coast,900,3600,'This uses Environment Agency tide gauge data from the real-time data API (Beta) · OGL v3.0 · sampled stations'),
            'traffic':(traffic,600,1800,'Traffic Wales © Crown copyright · motorway and trunk-road notices · Wales only')}
,title)
                if not match:continue
                try:end=dt.datetime.strptime(match.group(0),'%d %B %Y').replace(tzinfo=UTC)
                except ValueError:continue
                if -86400<=(now-end).total_seconds()<=21*86400:candidates.append((end,path,title))
        if not candidates:raise ValueError('No current EA drought publication')
        end,path,title=max(candidates)
        report=js('https://www.gov.uk/api/content'+path)
        published=iso(report.get('public_updated_at'));body=(report.get('details') or {}).get('body')
        if not isinstance(body,str) or not published or dt.datetime.fromisoformat(published)>now+dt.timedelta(minutes=5):raise ValueError('Invalid EA drought publication')
        def section(heading,tag='h2'):
            match=re.search(r'<'+tag+r'\b[^>]*id=["\']'+re.escape(heading)+r'["\'][^>]*>.*?</'+tag+r'>(.*?)(?=<'+tag+r'\b|$)',body,re.S|re.I)
            return match.group(1) if match else ''
        def items(block):
            match=re.search(r'<ul\b[^>]*>(.*?)</ul>',block,re.S|re.I)
            return [txt(x) for x in re.findall(r'<li\b[^>]*>(.*?)</li>',match.group(1),re.S|re.I)] if match else []
        restrictions=section('active-temporary-use-bans-tubs')
        if not restrictions:raise ValueError('EA restrictions section missing')
        # Extract the incumbent company list only; NAVs are a separate list.
        bans=items(restrictions)
        if not bans and not re.search(r'\bno\b.{0,70}\b(?:temporary use bans|TUBs)\b',txt(restrictions),re.I):raise ValueError('Unrecognised EA restrictions section')
        summary=txt(section('summary'))
        reservoir=re.search(r'storage across England to (\d+(?:\.\d+)?)% of capacity',summary,re.I)
        level=num(reservoir.group(1)) if reservoir else None
        if level is not None and not 0<=level<=100:raise ValueError('Invalid reservoir percentage')
        severe=items(section('environment-agency-areas-in-severe-drought','h3'))
        drought=items(section('environment-agency-areas-in-drought','h3'))
        return [{'id':path,'name':title,'time':end.isoformat(),'published':published,'reservoir':level,'bans':bans,'severe':severe,'drought':drought,'url':'https://www.gov.uk'+path,'nation':'England','detail':'Weekly Environment Agency report; not live supply interruptions'}]
    def sites():
        raw=fetch(REPD)
        try:decoded=raw.decode('utf-8-sig')
        except UnicodeDecodeError:decoded=raw.decode('cp1252')
        reader=csv.DictReader(io.StringIO(decoded))
        required={'Ref ID','Site Name','Technology Type','Installed Capacity (MWelec)','Development Status (short)','X-coordinate','Y-coordinate','Country'}
        if not required.issubset(reader.fieldnames or []):raise ValueError('Unexpected REPD schema')
        out={}
        for r in reader:
            if r['Development Status (short)'].strip()!='Operational' or r['Country'].strip() not in ('England','Scotland','Wales'):continue
            cap=num(r['Installed Capacity (MWelec)']);e=num(r['X-coordinate']);n=num(r['Y-coordinate'])
            if cap is None or cap<20 or e is None or n is None or not -200000<=e<=1000000 or not -100000<=n<=1500000:continue
            lat,lon=grid_latlon(e,n);p=point(lat,lon)
            if not p or not r['Ref ID']:continue
            key=r['Ref ID'];out[key]={**p,'id':key,'name':txt(r['Site Name'])[:100],'technology':txt(r['Technology Type']),'value':cap,'time':'2026-11-13T00:00:00+00:00'}
        if not out:raise ValueError('No operational REPD projects')
        return sorted(out.values(),key=lambda x:-x['value'])[:200]
    return {'energy_sites':(sites,86400,172800,'DESNZ REPD October 2026, published 13 Nov · OGL v3.0 · selected operational projects ≥20 MW · approximate locations, not live output'),
            'marine':(marine,1800,5400,'Open-Meteo Marine API · model wave height and period at offshore samples · not navigational advice'),
            'scottish_levels':(scottish_levels,900,3600,'SEPA hydrometric data · Open Government Licence v3.0 · provisional local gauge levels, not warnings'),
            'traffic_london':(traffic_london,300,1200,'Powered by TfL Open Data · published London road disruptions · not all England'),
            'traffic_ni':(traffic_ni,600,1800,'DfI Traffic Information and Control Centre · TrafficWatchNI · trunk roads and motorways'),
            'coastal':(coast,900,3600,'This uses Environment Agency tide gauge data from the real-time data API (Beta) · OGL v3.0 · sampled stations'),
            'traffic':(traffic,600,1800,'Traffic Wales © Crown copyright · motorway and trunk-road notices · Wales only')}
