"""Independent MET Norway capital-city short-term model forecast.
Respect the provider's Expires/Last-Modified headers; never blend into Open-Meteo data.
"""
import datetime as dt
import email.utils
import json
import math
import threading
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from urllib.error import HTTPError
UTC=dt.timezone.utc
SITES=(('London',51.51,-.13),('Cardiff',51.48,-3.18),('Edinburgh',55.95,-3.19),('Belfast',54.60,-5.93))
BASE='https://api.met.no/weatherapi/locationforecast/2.0/compact'
UA='BritainLive/3.4 (https://github.com/rhysllwydlewis/Britain-Live)'
CACHE={}
LOCK=threading.Lock()
def date_header(s):
    try:return email.utils.parsedate_to_datetime(s).astimezone(UTC)
    except (TypeError,ValueError,OverflowError,AttributeError):return None
def fetch_cached(url,at):
    with LOCK:
        old=CACHE.get(url)
        if old and old['expires']>at:return old['body']
        headers={'User-Agent':UA,'Accept':'application/json'}
        if old and old.get('modified'):headers['If-Modified-Since']=old['modified']
        try:
            with urlopen(Request(url,headers=headers),timeout=18) as res:
                raw=res.read(2_000_001)
                if len(raw)>2_000_000:raise ValueError('MET response too large')
                body=json.loads(raw);modified=res.headers.get('Last-Modified');expiry=date_header(res.headers.get('Expires'))
        except HTTPError as exc:
            if exc.code!=304 or not old:raise
            body=old['body'];modified=old.get('modified');expiry=date_header(exc.headers.get('Expires'))
        CACHE[url]={'body':body,'modified':modified,'expires':max(at+dt.timedelta(minutes=30),expiry or at)}
        return body
def parse(payload,site,at,iso,num):
    p=payload.get('properties') if isinstance(payload,dict) else None
    if not isinstance(p,dict):raise ValueError('Invalid MET forecast')
    meta=p.get('meta') or {};units=meta.get('units') or {};issued=iso(meta.get('updated_at'))
    if units.get('air_temperature')!='celsius' or units.get('wind_speed')!='m/s' or units.get('precipitation_amount')!='mm' or not issued:raise ValueError('Unexpected MET units or issue time')
    if not -300<=(at-dt.datetime.fromisoformat(issued)).total_seconds()<=43200:raise ValueError('MET model issue stale')
    forecast=[]
    for item in p.get('timeseries',[]):
        t=iso(item.get('time'));d=item.get('data') or {}
        if not t:continue
        age=(dt.datetime.fromisoformat(t)-at).total_seconds()
        if not -3600<=age<=21600:continue
        values=(d.get('instant') or {}).get('details') or {}
        temp=num(values.get('air_temperature'));wind=num(values.get('wind_speed'))
        rain=num(((d.get('next_1_hours') or {}).get('details') or {}).get('precipitation_amount'))
        if temp is None or wind is None or wind<0:continue
        forecast.append({'time':t,'temp':temp,'wind':round(wind*2.236936,1),'rain':rain if rain is not None and rain>=0 else None})
    forecast.sort(key=lambda x:x['time'])
    if not forecast or abs((dt.datetime.fromisoformat(forecast[0]['time'])-at).total_seconds())>7200:raise ValueError('No near-term MET forecast')
    name,lat,lon=site
    return {'id':'MET:'+name,'name':name,'lat':lat,'lon':lon,'time':forecast[0]['time'],'published':issued,'temp':forecast[0]['temp'],'wind':forecast[0]['wind'],'rain':forecast[0]['rain'],'forecast':forecast}
def load(iso,num,fetch=fetch_cached,at=None):
    at=at or dt.datetime.now(UTC);rows=[]
    for site in SITES:
        url=BASE+'?'+urlencode({'lat':site[1],'lon':site[2]})
        try:rows.append(parse(fetch(url,at),site,at,iso,num))
        except Exception as exc:print('MET forecast site '+site[0]+': '+str(exc)[:140],flush=True)
    if not rows:raise ValueError('MET Norway capital forecasts unavailable')
    return rows
def fresh(row,at):
    try:return -7200<=(at-dt.datetime.fromisoformat(row['time'])).total_seconds()<=7200 and -300<=(at-dt.datetime.fromisoformat(row['published'])).total_seconds()<=43200
    except (TypeError,ValueError,KeyError):return False
