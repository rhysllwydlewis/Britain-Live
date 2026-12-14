"""Northern Ireland actual demand/wind from EirGrid Group Smart Grid Dashboard.
Open data licence: https://www.smartgriddashboard.com/ni/open-data-license/
Do not mix NI with all-island or GB series.
"""
import datetime as dt
from urllib.parse import urlencode
from zoneinfo import ZoneInfo
UTC=dt.timezone.utc
ATTRIBUTION='Supported by EirGrid Group Data'
DEMAND='https://www.smartgriddashboard.com/DashboardService.svc/data'
WIND='https://www.vargen.smartgriddashboard.com/api/export'
def local_timestamp(value):
    if not isinstance(value,str):return None
    try:
        d=dt.datetime.fromisoformat(value.replace('Z','+00:00'))
        if d.tzinfo:return d.astimezone(UTC)
    except ValueError:pass
    for fmt in ('%d-%b-%Y %H:%M:%S','%d-%b-%Y %H:%M'):
        try:d=dt.datetime.strptime(value,fmt);break
        except ValueError:continue
    else:return None
    zone=ZoneInfo('Europe/Dublin')
    a,b=d.replace(tzinfo=zone,fold=0),d.replace(tzinfo=zone,fold=1)
    # Do not guess ambiguous or nonexistent clock-change times.
    if a.utcoffset()!=b.utcoffset():return None
    return a.astimezone(UTC)
def parse(payload,kind,num,now=None):
    now=now or dt.datetime.now(UTC)
    if not isinstance(payload,dict) or payload.get('ErrorMessage') or not isinstance(payload.get('Rows'),list) or len(payload['Rows'])>1000:raise ValueError('Invalid NI system series')
    allowed={'demand':{'SYSTEM DEMAND','DEMAND_ACTUAL','DEMAND ACTUAL'},'wind':{'WIND_ACTUAL'}}[kind]
    out={}
    for row in payload['Rows']:
        if not isinstance(row,dict):raise ValueError('Invalid NI series row')
        if str(row.get('Region','')).upper()!='NI' or str(row.get('FieldName','')).upper() not in allowed:continue
        at=local_timestamp(row.get('EffectiveTime') or row.get('Effective_Date') or row.get('Effective_Time'))
        value=num(row.get('Value',row.get('value')))
        if not at or value is None or not 0<=value<=20000 or not -120<=(now-at).total_seconds()<=172800:continue
        stamp=at.isoformat()
        if stamp in out and out[stamp]['value']!=value:raise ValueError('Conflicting NI series values')
        out[stamp]={'id':'NI:'+kind+':'+stamp,'time':stamp,'value':value,'unit':'MW','region':'NI'}
    rows=sorted(out.values(),key=lambda r:r['time'])
    if not rows or (now-dt.datetime.fromisoformat(rows[-1]['time'])).total_seconds()>3600:raise ValueError('No fresh NI actual measurements')
    return rows
def create_feeds(js,num):
    def read(kind):
        now=dt.datetime.now(UTC);local=now.astimezone(ZoneInfo('Europe/Dublin'));start=local.date()-dt.timedelta(days=1)
        if kind=='demand':
            url=DEMAND+'?'+urlencode({'area':'demandActual','region':'NI','datefrom':start.strftime('%d-%b-%Y'),'dateto':(local.date()+dt.timedelta(days=1)).strftime('%d-%b-%Y')})
        else:url=WIND+'/'+start.strftime('%Y%m%d')+'0000/'+local.strftime('%Y%m%d%H%M')+'/NI/WIND?FORMAT=JSON'
        return parse(js(url),kind,num,now)
    return {'energy_ni_demand':(lambda:read('demand'),900,1800,ATTRIBUTION+' · Northern Ireland actual demand · MW'),
            'energy_ni_wind':(lambda:read('wind'),900,1800,ATTRIBUTION+' · Northern Ireland actual wind output · MW')}
