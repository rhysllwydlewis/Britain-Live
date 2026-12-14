"""NI source qualification. Read-only public endpoints; no registrations or private data."""
import sys,json,io,zipfile,re
from pathlib import Path
from urllib.parse import urlencode,urlsplit
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
from html.parser import HTMLParser
NI_SITES={'Belfast','Derry','Armagh','Omagh','Enniskillen','Newry','Ballymena','Coleraine'}
def get_xml(url):
    root=ET.fromstring(server.fetch(url))
    return {'root':root.tag,'operations':sorted({x.get('name') for x in root.iter() if x.tag.split('}')[-1]=='Operation' and x.get('name')}),'elementCount':sum(1 for _ in root.iter()),'exceptions':[server.txt(x.text)[:200] for x in root.iter() if x.tag.split('}')[-1]=='ExceptionText'][:3]}
def kml():
    raw=server.fetch('https://www.airqualityni.co.uk/assets/google-earth/northernireland_airpollution.kmz')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        files=[x for x in z.infolist() if x.filename.lower().endswith('.kml') and x.file_size<4_000_000]
        if len(files)!=1:raise ValueError('Unexpected KMZ structure')
        root=ET.fromstring(z.read(files[0]))
    tag=lambda e:e.tag.split('}')[-1]
    links=[]
    for n in root.iter():
        if tag(n)=='href' and n.text:
            u=urlsplit(n.text)
            if u.hostname and u.hostname.endswith('airqualityni.co.uk'):
                links.append(u.scheme+'://'+u.netloc+u.path)
    return {'root':root.tag,'publicNetworkLinks':sorted(set(links))[:20],'placemarks':sum(tag(x)=='Placemark' for x in root.iter())}
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.scripts=[];self.tables=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='script' and a.get('src'):
            u=urlsplit(a['src']);self.scripts.append(u.path)
        if tag=='table':self.tables+=1
def page(url):
    b=server.fetch(url);p=Page();p.feed(b.decode('utf-8',errors='replace'))
    return {'bytes':len(b),'tables':p.tables,'scriptPaths':p.scripts[:20]}
def metar():
    rows=server.js('https://aviationweather.gov/api/data/metar?'+urlencode({'ids':'EGAA,EGAC,EGAE,EGAB','format':'json'}))
    if not isinstance(rows,list):raise ValueError('Unexpected observation array')
    return {'count':len(rows),'observations':[{k:r.get(k) for k in ('icaoId','obsTime','reportTime','temp','dewp','wspd','wdir','lat','lon')} for r in rows]}
def model_scope():
    result={}
    for key in ('weather','air'):
        rr=[r for r in server.FEEDS[key][0]() if r['name'] in NI_SITES]
        result[key]={'expected':sorted(NI_SITES),'reporting':sorted(r['name'] for r in rr),'count':len(rr)}
    return result
def tide_scope():
    rows=server.FEEDS['coastal'][0]()
    # Use only explicitly identified NI stations, not approximate rectangles.
    return {'observations':[r for r in rows if r.get('name') in ('Bangor','Portrush')]}
def run(pair):
    key,fn=pair
    try:return key,fn()
    except Exception as e:return key,{'error':type(e).__name__+(' '+str(e.code) if isinstance(getattr(e,'code',None),int) else ': '+str(e)[:180])}
if __name__=='__main__':
    checks=[
        ('niAirSOS',lambda:get_xml('https://www.airqualityni.co.uk/data/sos/service?request=GetCapabilities&service=SOS')),
        ('niAirKMZ',kml),
        ('niAirCurrent',lambda:page('https://www.airqualityni.co.uk/home/current-levels')),
        ('dfiHydromet',lambda:page('https://www.hydrometcloud.de/Rivers_Agency/index.jsp?menu=index')),
        ('translinkPublishedRail',lambda:page('https://tiger.worldline.global/toc/NIR')),
        ('niAirportObservations',metar),
        ('niModelCoverage',model_scope),
        ('niCoastal',tide_scope)]
    with ThreadPoolExecutor(max_workers=4) as pool:result=dict(pool.map(run,checks))
    print(json.dumps({'checkedAt':server.now(),**result},indent=2,ensure_ascii=False),flush=True)
