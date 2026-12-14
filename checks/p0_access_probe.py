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
def warning_candidates():
    # Only inspect public, officially advertised resources; no public display or
    # undocumented endpoints until their specific reuse rules are cleared.
    result={}
    try:
        data=server.js('https://www.arcgis.com/sharing/rest/content/items/3f33c180f82a460ebc6f241d68841cd7?f=pjson')
        if data.get('error'):raise ValueError('ArcGIS item inaccessible')
        result['metOfficeEsri']={k:data.get(k) for k in ('title','type','access','url','licenseInfo','accessInformation')}
    except Exception as exc:result['metOfficeEsri']={'error':str(exc)[:160]}
    try:
        import xml.etree.ElementTree as ET
        root=ET.fromstring(server.fetch('https://feeds.meteoalarm.org/feeds/meteoalarm-legacy-atom-united-kingdom'))
        if root.tag!='{http://www.w3.org/2005/Atom}feed':raise ValueError('Not an Atom feed')
        entries=root.findall('{http://www.w3.org/2005/Atom}entry')
        result['meteoalarm']={'entries':len(entries),'updated':root.findtext('{http://www.w3.org/2005/Atom}updated'),'rights':root.findtext('{http://www.w3.org/2005/Atom}rights'),'entryFieldNames':sorted({c.tag.split('}')[-1] for e in entries[:10] for c in e})}
    except Exception as exc:result['meteoalarm']={'error':str(exc)[:160]}
    return result
if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(traffic,URLS.items()))
    print(json.dumps({'checkedAt':server.now(),'trafficWatchNI':rows,'warningCandidates':warning_candidates()},indent=2),flush=True)
