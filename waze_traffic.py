"""Waze for Cities approved partner feed. Disabled without explicit permission.
No public map scraping, contributor identity, or secret URL in public state/logs.
"""
import datetime as dt
import os
import re
from urllib.parse import urlsplit, parse_qsl, urlencode

UTC=dt.timezone.utc
LABELS={'ACCIDENT':'Reported collision','ROAD_CLOSED':'Reported road closure','JAM':'Reported congestion','WEATHERHAZARD':'Reported road hazard','HAZARD':'Reported road hazard','CONSTRUCTION':'Reported roadworks'}
def configured_url(env=None):
    env=os.environ if env is None else env
    if env.get('WAZE_PUBLIC_BROADCAST_APPROVED')!='1':return None
    raw=env.get('WAZE_PARTNER_FEED_URL','').strip()
    try:
        u=urlsplit(raw)
        if u.scheme!='https' or u.netloc!='www.waze.com' or u.fragment or not re.fullmatch(r'/partnerhub-api/partners/[A-Za-z0-9_-]+/waze-feeds/[A-Za-z0-9_-]+/?',u.path):return None
        # Only user-reported alerts, so official partner alerts are not falsely
        # treated as an independent source. Provider scores remain just that.
        return u._replace(query=urlencode({'format':1,'types':'alerts','fa':'false'})).geturl()
    except ValueError:return None

def parse_alerts(payload,iso,num,txt,point,now=None):
    now=now or dt.datetime.now(UTC)
    if not isinstance(payload,dict) or not isinstance(payload.get('alerts'),list) or len(payload['alerts'])>30000:raise ValueError('Unexpected Waze alerts response')
    out={}
    for item in payload['alerts']:
        if not isinstance(item,dict):raise ValueError('Malformed Waze alert')
        ident=item.get('uuid'); kind=item.get('type'); country=item.get('country')
        if not isinstance(ident,str) or not ident or not isinstance(kind,str) or not isinstance(country,str):raise ValueError('Incomplete Waze alert identity')
        if country.upper() not in ('GB','UK','GBR') or kind not in LABELS or item.get('reportByMunicipalityUser') is True:continue
        location=item.get('location')
        p=point(location.get('y'),location.get('x')) if isinstance(location,dict) else {}
        stamp=iso(item.get('pubMillis'))
        if not p or not stamp:raise ValueError('Missing Waze alert coordinates or publication time')
        age=(now-dt.datetime.fromisoformat(stamp)).total_seconds()
        if age < -300:raise ValueError('Future Waze alert')
        if age>7200:continue
        place=' · '.join(dict.fromkeys(filter(None,(txt(item.get('street'))[:90],txt(item.get('city'))[:70]))))
        reliability=num(item.get('reliability')); confidence=num(item.get('confidence'))
        row={**p,'id':'Waze:'+ident[:100],'name':(LABELS[kind]+(' — '+place if place else ''))[:160],'time':stamp,'detail':'Crowdsourced Waze report · not independently confirmed','nation':'UK approved Waze area','type':kind,'url':'https://www.waze.com/live-map'}
        if reliability is not None and 0<=reliability<=10:row['reliability']=reliability
        if confidence is not None and -1<=confidence<=5:row['confidence']=confidence
        if ident not in out or stamp>out[ident]['time']:out[ident]=row
    return sorted(out.values(),key=lambda x:x['time'],reverse=True)

class PartnerFetchError(RuntimeError):
    def __init__(self,exc):
        self.code=getattr(exc,'code',None)
        self.headers={'Retry-After':(getattr(exc,'headers',None) or {}).get('Retry-After','')}
        super().__init__('Waze partner feed request failed'+(' (HTTP '+str(self.code)+')' if isinstance(self.code,int) else ''))

def create_feed(js,iso,num,txt,point,env=None):
    url=configured_url(env)
    if not url:return {}
    def load():
        try:payload=js(url)
        except Exception as exc:raise PartnerFetchError(exc) from None
        return parse_alerts(payload,iso,num,txt,point)
    return {'traffic_waze':(load,300,900,'Waze · crowdsourced traffic reports in approved areas · not independently confirmed')}
