"""SRWR daily registered road activities. Not live traffic or confirmed obstruction."""
import csv
import datetime as dt
import email.utils
import io
import re
import zipfile
from urllib.request import Request,urlopen
from urllib.parse import urlsplit
UTC=dt.timezone.utc
URL='https://downloads.srwr.scot/export/disruptions-daily/'
MAX_ARCHIVE=30_000_000
MAX_CSV=60_000_000
csv.field_size_limit(4_000_000)
REQUIRED={'ActivityReference','PhaseNumber','LocalReference','ActivityStatus','Category','TrafficImpact','TrafficManagement','StartDateTimeUTC','EndDateTimeUTC','LastUpdatedDateTimeUTC','RoadAuthorityName','Street','Town','Latitude','Longitude'}
def parse(raw,archive_at,iso,num,txt,point,at=None):
    at=at or dt.datetime.now(UTC)
    if not -300<=(at-archive_at).total_seconds()<=172800:raise ValueError('SRWR daily archive stale')
    out={}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if len(z.infolist())>20 or any(f.file_size>MAX_CSV for f in z.infolist()):raise ValueError('SRWR archive size limit')
        files=z.namelist()
        if files.count('CurrentActivities.csv')!=1:raise ValueError('SRWR current CSV missing or duplicate')
        with z.open('CurrentActivities.csv') as binary:
            reader=csv.DictReader(io.TextIOWrapper(binary,encoding='utf-8-sig',errors='strict'))
            if not REQUIRED.issubset(reader.fieldnames or []):raise ValueError('Unexpected SRWR schema')
            seen=0
            for r in reader:
                seen+=1
                if seen>100000:raise ValueError('SRWR row limit')
                state=r['ActivityStatus']
                if state not in ('In Progress','Commenced'):continue
                start=iso(r['StartDateTimeUTC']);end=iso(r['EndDateTimeUTC']);updated=iso(r['LastUpdatedDateTimeUTC'])
                if not start or not end or not updated or not start<=at.isoformat()<=end or updated>archive_at.isoformat():continue
                ref=txt(r['ActivityReference']);phase=txt(r['PhaseNumber']);local=txt(r['LocalReference'])
                if not ref or not phase or not local:continue
                # Phase, not each street segment, is the counted unit.
                ident='SRWR:'+ref+':'+phase
                p=point(r['Latitude'],r['Longitude'])
                street=txt(r['Street']);town=txt(r['Town']);authority=txt(r['RoadAuthorityName'])
                name=' · '.join(dict.fromkeys(filter(None,(street,town)))) or authority or 'Registered activity'
                impact=txt(r['TrafficImpact']);management=txt(r['TrafficManagement'])
                row={**p,'id':ident,'name':name[:140],'time':updated,'start':start,'end':end,'archiveAt':archive_at.isoformat(),'detail':' · '.join(filter(None,(impact,management,state)))[:180],'nation':'Scotland','area':authority[:100],'status':state,'category':txt(r['Category'])[:60],'impact':impact[:60]}
                old=out.get(ident)
                if old is None or (bool(p),updated)>(('lat' in old),old['time']):out[ident]=row
            if seen==0:raise ValueError('SRWR current archive unexpectedly empty')
    return sorted(out.values(),key=lambda r:(r['impact']!='Road Closure',r['impact']!='High',r['name']))
def load(iso,num,txt,point,at=None):
    at=at or dt.datetime.now(UTC)
    try:
        with urlopen(Request(URL,headers={'User-Agent':'BritainLive source qualification'}),timeout=35) as r:
            u=urlsplit(r.geturl())
            if u.scheme!='https' or u.hostname!='srwrexport.blob.core.windows.net' or not re.fullmatch(r'/prod-disruptions-export/SRWRDisruptionsExport\d{8}\.zip',u.path):raise ValueError('Unexpected SRWR archive host/path')
            archive_at=email.utils.parsedate_to_datetime(r.headers['Last-Modified']).astimezone(UTC)
            if u.path[-12:-4]!=archive_at.strftime('%Y%m%d'):raise ValueError('SRWR date mismatch')
            raw=r.read(MAX_ARCHIVE+1)
            if len(raw)>MAX_ARCHIVE:raise ValueError('SRWR compressed size limit')
    except Exception as exc:
        # Provider issues a short-lived signed redirect: never print URL/token.
        raise ValueError('SRWR daily archive request or metadata failed: '+type(exc).__name__+(' '+str(exc.code) if isinstance(getattr(exc,'code',None),int) else '')) from None
    return parse(raw,archive_at,iso,num,txt,point,at)
