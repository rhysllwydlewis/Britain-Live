"""Additional independent public feeds; data is never inferred from an empty response."""
import datetime as dt, re
UTC=dt.timezone.utc
EA='https://environment.data.gov.uk/flood-monitoring/'
TRAFFIC='https://traffic.wales/feeds/incidents-events/rss.xml'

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
    return {'coastal':(coast,900,3600,'This uses Environment Agency tide gauge data from the real-time data API (Beta) · OGL v3.0 · sampled stations'),
            'traffic':(traffic,600,1800,'Traffic Wales © Crown copyright · motorway and trunk-road notices · Wales only')}
