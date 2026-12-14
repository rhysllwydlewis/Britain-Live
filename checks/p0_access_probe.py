"""One-shot public-source checks, no accounts, no keys, no raw content in logs."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
from urllib.parse import urlsplit
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError
ROOT='https://rss.trafficwatchni.com/trafficwatchni_'
URLS={x:ROOT+x+'_rss.xml' for x in ('incidents','roadworks','events','incidents_belfast','roadworks_belfast','events_belfast')}
def traffic(item):
    key,url=item
    try:
        entries=server.rss(server.fetch(url))
        count=0
        for e in entries:
            link=e.get('link') or (e.get('guid') if e.get('_guid_permalink') is True else '') or ''
            p=urlsplit(link)
            if p.scheme in ('http','https') and p.netloc.lower() in ('trafficwatchni.com','www.trafficwatchni.com') and p.path.startswith('/twni/'):count+=1
        return {'source':key,'entries':len(entries),'officialLinks':count,'eligibleForIntegration':bool(entries and count==len(entries))}
    except Exception as exc:return {'source':key,'error':str(exc)[:160]}
if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(traffic,URLS.items()))
    print(json.dumps({'checkedAt':server.now(),'trafficWatchNI':rows},indent=2),flush=True)
