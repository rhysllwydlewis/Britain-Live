"""Supplementary seismic catalogues, deliberately excluded from primary BGS totals."""
import datetime as dt
import math
import json
from urllib.parse import urlencode
UTC=dt.timezone.utc
BGS_INDUCED='https://www.earthquakes.bgs.ac.uk/feeds/MhInduced.xml'
EMSC='https://www.seismicportal.eu/fdsnws/event/1/query'
def parse_emsc(raw,iso,num,txt,point,at=None):
    at=at or dt.datetime.now(UTC)
    if not raw: return [] # documented HTTP 204, checked by caller
    payload=json.loads(raw)
    items=payload.get('features') if isinstance(payload,dict) and payload.get('type')=='FeatureCollection' else None
    if not isinstance(items,list) or len(items)>=500:raise ValueError('EMSC response missing or truncated')
    out={}
    for f in items:
        p=f.get('properties') or {};g=f.get('geometry') or {};c=g.get('coordinates') or []
        coord=point(c[1],c[0]) if g.get('type')=='Point' and len(c)>=2 else {}
        ident=txt(p.get('unid') or f.get('id'));stamp=iso(p.get('time'));mag=num(p.get('mag'))
        if not coord or not ident or not stamp or mag is None:raise ValueError('Incomplete EMSC event')
        if not 0<=(at-dt.datetime.fromisoformat(stamp)).total_seconds()<=604800 or not 1.5<=mag<=10:continue
        row={**coord,'id':'EMSC:'+ident,'name':txt(p.get('flynn_region'))[:120] or 'Regional seismic report','time':stamp,'magnitude':mag,'magnitudeType':txt(p.get('magtype'))[:16],'authority':txt(p.get('auth'))[:32]}
        if row['id'] in out and out[row['id']]!=row:raise ValueError('Conflicting EMSC event identity')
        out[row['id']]=row
    return sorted(out.values(),key=lambda r:r['time'],reverse=True)
def create_emsc(fetch,iso,num,txt,point):
    def load():
        at=dt.datetime.now(UTC)
        args={'format':'json','starttime':(at-dt.timedelta(days=7)).strftime('%Y-%m-%dT%H:%M:%S'),'endtime':at.strftime('%Y-%m-%dT%H:%M:%S'),'minlatitude':48,'maxlatitude':62,'minlongitude':-13,'maxlongitude':5,'minmagnitude':1.5,'limit':500,'nodata':204}
        raw=fetch(EMSC+'?'+urlencode(args))
        return parse_emsc(raw,iso,num,txt,point,at)
    return load
def distance(a,b):
    x,y=math.radians(a['lat']),math.radians(b['lat'])
    d=math.sin((y-x)/2)**2+math.cos(x)*math.cos(y)*math.sin(math.radians(b['lon']-a['lon'])/2)**2
    return 12742*math.asin(math.sqrt(min(1,max(0,d))))
def match(primary,secondary):
    """Reciprocal unique candidate, not an assertion of independent origin."""
    candidates={};reverse={}
    for a in primary:
        for b in secondary:
            try:
                seconds=abs((dt.datetime.fromisoformat(a['time'])-dt.datetime.fromisoformat(b['time'])).total_seconds())
                km=distance(a,b);delta=abs(a['magnitude']-b['magnitude'])
                if not all(math.isfinite(v) for v in (seconds,km,delta)) or seconds>60 or km>25 or delta>.7:continue
            except (KeyError,TypeError,ValueError,OverflowError):continue
            candidates.setdefault(a['id'],[]).append((b,seconds,km,delta))
            reverse.setdefault(b['id'],[]).append(a['id'])
    result={}
    for k,items in candidates.items():
        if len(items)!=1:continue
        b,seconds,km,delta=items[0]
        if len(reverse[b['id']])==1:result[k]={'id':b['id'],'authority':b.get('authority'),'seconds':round(seconds,1),'km':round(km,1),'magnitudeDifference':round(delta,2)}
    return result
def evidence(feeds):
    def current(k):
        f=feeds.get(k,{})
        return f.get('rows') or [] if f.get('status')=='available' else None
    a,b,c=current('quake'),current('quake_induced'),current('quake_emsc')
    if a is None: return {'primaryAvailable':False,'inducedAvailable':b is not None,'emscAvailable':c is not None,'inducedMatches':None,'emscMatches':None}
    return {'primaryAvailable':True,'inducedAvailable':b is not None,'emscAvailable':c is not None,'inducedMatches':match(a,b) if b is not None else None,'emscMatches':match(a,c) if c is not None else None}
