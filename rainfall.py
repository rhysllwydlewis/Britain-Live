"""EA observed 15-minute rainfall; never substitute a model estimate or a rate."""
import datetime as dt
from urllib.parse import urlsplit
EA='https://environment.data.gov.uk/flood-monitoring/'
UTC=dt.timezone.utc
def measure_id(value):
    if isinstance(value,dict):value=value.get('@id')
    if not isinstance(value,str):return None
    u=urlsplit(value)
    if u.scheme not in ('http','https') or u.netloc!='environment.data.gov.uk' or u.query or u.fragment or not u.path.startswith('/flood-monitoring/id/measures/'):return None
    return u.path.rsplit('/',1)[-1] or None
def load(js,iso,num,txt,point,at=None):
    at=at or dt.datetime.now(UTC)
    inventory=js(EA+'id/stations?parameter=rainfall&_limit=10000')
    latest=js(EA+'data/readings?parameter=rainfall&latest&_limit=10000')
    stations=inventory.get('items') if isinstance(inventory,dict) else None
    readings=latest.get('items') if isinstance(latest,dict) else None
    if not isinstance(stations,list) or not stations or len(stations)>=10000 or not isinstance(readings,list) or len(readings)>=10000:raise ValueError('Rainfall inventory/readings missing or truncated')
    def pair(row):
        if not isinstance(row,dict):return None
        stamp=iso(row.get('dateTime'));value=num(row.get('value'))
        if not stamp or value is None or value<0 or not -300<=(at-dt.datetime.fromisoformat(stamp)).total_seconds()<=7200:return None
        return stamp,value
    lookup={}
    for row in readings:
        if not isinstance(row,dict):continue
        k=measure_id(row.get('measure'));v=pair(row)
        if k and v and (k not in lookup or v[0]>lookup[k][0]):lookup[k]=v
    out={}
    for s in stations:
        if not isinstance(s,dict):continue
        ident=txt(s.get('stationReference'));name=txt(s.get('label'));p=point(s.get('lat'),s.get('long'))
        if not ident or not p:continue
        measures=s.get('measures') or []
        if isinstance(measures,dict):measures=[measures]
        if not isinstance(measures,list):continue
        for m in measures:
            if not isinstance(m,dict) or m.get('parameter')!='rainfall' or num(m.get('period'))!=900 or m.get('unitName')!='mm' or m.get('valueType') not in (None,'total') or (m.get('valueType') is None and m.get('qualifier')!='Tipping Bucket Raingauge'):continue
            k=measure_id(m.get('@id'))
            if not k:continue
            v=lookup.get(k);inline=pair(m.get('latestReading'))
            if inline and (not v or inline[0]>v[0]):v=inline
            if not v:continue
            stamp,value=v
            row={**p,'id':'EA-rain:'+ident,'name':(name or ident)[:120],'time':stamp,'value':value,'unit':'mm','period':900,'area':txt(s.get('eaAreaName') or s.get('eaRegionName'))[:100]}
            if ident not in out or stamp>out[ident]['time']:out[ident]=row
    if not out:raise ValueError('No fresh mapped 15-minute rain observations')
    return sorted(out.values(),key=lambda r:(-r['value'],r['name']))
