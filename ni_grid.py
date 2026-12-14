"""Northern Ireland actual demand, generation and wind from EirGrid Group Smart Grid Dashboard.
V3.6: the legacy DashboardService.svc (HTTP 503) and vargen export (HTTP 500 .NET host failure)
endpoints are retired; the current dashboard serves the same series from /api/chart/ (verified
live 14 Dec 2026: NI SYSTEM_DEMAND and GEN_EXP 15-minute rows, latest 13:00 at a 13:08 UTC probe).
Open data licence: https://www.smartgriddashboard.com/ni/open-data-license/
Do not mix NI with all-island or GB series.
"""
import datetime as dt
from urllib.parse import urlencode
from zoneinfo import ZoneInfo
UTC=dt.timezone.utc
ATTRIBUTION='Supported by EirGrid Group Data'
CHART='https://www.smartgriddashboard.com/api/chart/'
SERIES={'demand':('demand','demandactual'),'generation':('generation','generationactual'),'wind':('wind','windactual')}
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
    if not isinstance(payload,dict) or payload.get('ErrorMessage') or payload.get('error') or not isinstance(payload.get('Rows'),list) or len(payload['Rows'])>1000:raise ValueError('Invalid NI system series')
    allowed={'demand':{'SYSTEM_DEMAND','SYSTEM DEMAND','DEMAND_ACTUAL','DEMAND ACTUAL'},'generation':{'GEN_EXP'},'wind':{'WIND_ACTUAL'}}[kind]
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
        now=dt.datetime.now(UTC);local=now.astimezone(ZoneInfo('Europe/Dublin'));chart,area=SERIES[kind]
        def url(day):return CHART+'?'+urlencode({'region':'NI','chartType':chart,'dateRange':'day','dateFrom':day.strftime('%d-%b-%Y'),'dateTo':day.strftime('%d-%b-%Y'),'areas':area})
        try:return parse(js(url(local.date())),kind,num,now)
        except ValueError:
            # Just after local midnight the new day holds only null placeholders; the previous
            # evening's measurements are still within the one-hour freshness limit.
            if local.hour>=2:raise
            return parse(js(url(local.date()-dt.timedelta(days=1))),kind,num,now)
    return {'energy_ni_demand':(lambda:read('demand'),900,1800,ATTRIBUTION+' · Northern Ireland actual demand · MW'),
            'energy_ni_generation':(lambda:read('generation'),900,1800,ATTRIBUTION+' · Northern Ireland actual system generation · MW'),
            'energy_ni_wind':(lambda:read('wind'),900,1800,ATTRIBUTION+' · Northern Ireland actual wind output · MW')}
