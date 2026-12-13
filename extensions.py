"""Additional independent public feeds; data is never inferred from an empty response."""
import datetime as dt, re, csv, io, math
UTC=dt.timezone.utc
EA='https://environment.data.gov.uk/flood-monitoring/'
TRAFFIC='https://traffic.wales/feeds/incidents-events/rss.xml'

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
                if m.get('unitName')!='mAOD' and not identity.endswith('-mAOD'):continue
                reading=m.get('latestReading') or {};stamp=iso(reading.get('dateTime'));value=num(reading.get('value'))
                p=point(s.get('lat'),s.get('long'))
                if not stamp or value is None or not p or not -300<=(now-dt.datetime.fromisoformat(stamp)).total_seconds()<=7200:continue
                k=str(s.get('stationReference') or s.get('@id') or identity)
                row={**p,'id':k,'name':txt(s.get('label')) or k,'time':stamp,'value':value,'unit':'mAOD'}
                if k not in out or stamp>out[k]['time']:out[k]=row
        if not out:raise ValueError('No fresh tide gauge measurements')
        return sorted(out.values(),key=lambda r:r['name'])
    def traffic():
        entries=rss(fetch(TRAFFIC)); out={}
        for r in entries:
            title=txt(r.get('title')); key=r.get('guid') or r.get('link')
            if not title or not key:continue
            p={}; parts=r.get('point','').split()
            if len(parts)==2:p=point(*parts)
            if not p:p=point(r.get('lat'),r.get('long') or r.get('lon'))
            stamp=iso(r.get('pubdate') or r.get('updated') or r.get('date'))
            out[str(key)]={**p,'id':str(key),'name':title[:160],'time':stamp,'detail':txt(r.get('description'))[:280]}
        if entries and not out:raise ValueError('Unrecognised traffic feed')
        return list(out.values())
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
            'coastal':(coast,900,3600,'This uses Environment Agency tide gauge data from the real-time data API (Beta) · OGL v3.0 · sampled stations'),
            'traffic':(traffic,600,1800,'Traffic Wales © Crown copyright · motorway and trunk-road notices · Wales only')}
