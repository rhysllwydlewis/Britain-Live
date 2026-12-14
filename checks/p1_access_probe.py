"""One-shot source qualification: official public sources only, no activation."""
import sys,json,io,csv,zipfile,datetime as dt,xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
MO='https://services.arcgis.com/Lq3V5RFuTBC9I7kv/arcgis/rest/services/Met_Office_National_Severe_Weather_Warning_Service_Live/FeatureServer'
def warnings():
    d=server.js(MO+'?f=json');out=[]
    for layer in d.get('layers',[])[:10]:
        u=MO+'/'+str(int(layer['id']))
        meta=server.js(u+'?f=json')
        query=server.js(u+'/query?'+urlencode({'where':'1=1','returnCountOnly':'true','f':'json'}))
        out.append({'id':layer['id'],'name':layer.get('name'),'fields':[{k:f.get(k) for k in ('name','type','alias','domain')} for f in meta.get('fields',[])],'geometryType':meta.get('geometryType'),'countResponse':query})
    if not out:raise ValueError('No service layers')
    return out
def scotland():
    csv.field_size_limit(4_000_000)
    url='https://downloads.srwr.scot/export/disruptions-daily/'
    with urlopen(Request(url,headers={'User-Agent':'BritainLive source qualification'}),timeout=30) as r:
        data=r.read(50_000_001);last=r.headers.get('Last-Modified');actual=r.geturl().split('?',1)[0]
    if len(data)>50_000_000:raise ValueError('Archive exceeds inspection cap')
    if not zipfile.is_zipfile(io.BytesIO(data)):return {'responseBytes':len(data),'lastModified':last,'finalUrl':actual,'archive':False}
    out=[]
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for info in z.infolist()[:30]:
            item={'name':info.filename,'size':info.file_size}
            if info.filename.lower().endswith('.csv') and info.file_size<100_000_000:
                with z.open(info) as f:
                    reader=csv.reader(io.TextIOWrapper(f,encoding='utf-8-sig',errors='replace'))
                    item['header']=next(reader,[])[:80]
                    item['sampleColumns']=len(next(reader,[]))
            out.append(item)
        with z.open('CurrentActivities.csv') as f:
            reader=csv.DictReader(io.TextIOWrapper(f,encoding='utf-8-sig',errors='strict'));from collections import Counter
            status=Counter();category=Counter();timings={}
            for row in reader:
                state=row['ActivityStatus'];status[state]+=1;category[row['Category']]+=1
                if state not in timings:timings[state]={k:row[k] for k in ('StartDateTimeUTC','EndDateTimeUTC','ActualStartDateTimeUTC','LastUpdatedDateTimeUTC','TrafficImpact','TrafficManagement')}
    return {'files':out,'lastModified':last,'finalUrl':actual,'statusCounts':dict(status),'categoryCounts':dict(category),'timingSamples':timings}
def air():
    base='https://uk-air.defra.gov.uk/sos-ukair/service'
    q=base+'?'+urlencode({'service':'SOS','version':'2.0.0','request':'GetCapabilities'})
    root=ET.fromstring(server.fetch(q))
    names=lambda x:x.tag.split('}')[-1]
    return {'root':names(root),'operations':sorted({x.get('name') for x in root.iter() if names(x)=='Operation' and x.get('name')}),'observedProperties':sorted({(x.text or '').strip() for x in root.iter() if names(x)=='observedProperty' and (x.text or '').strip()})[:40]}
def tides():
    payload=server.js('https://environment.data.gov.uk/flood-monitoring/id/stations?type=TideGauge&unitName=mAOD')
    stations=payload.get('items')
    if not isinstance(stations,list):raise ValueError('Invalid station inventory')
    live={r['id']:r for r in server.FEEDS['coastal'][0]()}
    return {'catalogueCount':len(stations),'reportingCount':len(live),'inventory':[{'id':s.get('stationReference'),'label':s.get('label'),'lat':s.get('lat'),'lon':s.get('long'),'region':s.get('eaRegionName'),'latest':live.get(str(s.get('stationReference')),{}).get('time')} for s in stations]}
def met():
    url='https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=51.48&lon=-3.18'
    with urlopen(Request(url,headers={'User-Agent':'BritainLive/3.4 (https://github.com/rhysllwydlewis/Britain-Live)'}),timeout=20) as r:
        d=json.load(r);expiry=r.headers.get('Expires');modified=r.headers.get('Last-Modified')
    p=d['properties'];t=p['timeseries'][0]
    return {'updatedAt':p['meta']['updated_at'],'units':p['meta']['units'],'firstTime':t['time'],'instant':list(t['data']['instant']['details']),'periods':list(t['data']),'expires':expiry,'lastModified':modified}
def rain_metadata():
    inv=server.js('https://environment.data.gov.uk/flood-monitoring/id/stations?parameter=rainfall&_limit=10000')['items']
    latest=server.js('https://environment.data.gov.uk/flood-monitoring/data/readings?parameter=rainfall&latest&_limit=10000')['items']
    from collections import Counter
    measures=[m for s in inv for m in (s.get('measures') if isinstance(s.get('measures'),list) else [s.get('measures')]) if isinstance(m,dict)]
    return {'stations':len(inv),'measureKinds':[{'kind':str(k),'count':v} for k,v in Counter((m.get('parameter'),m.get('period'),m.get('unitName'),m.get('valueType')) for m in measures).most_common(15)],'measureSample':measures[:2],'readingCount':len(latest),'readingSample':latest[:2]}
def air_rss():
    result={}
    for name,path in [('station','current_site_levels.xml'),('zone','current_region_levels.xml')]:
        try:
            raw=server.fetch('https://uk-air.defra.gov.uk/rss/'+path)
            root=ET.fromstring(raw);entries=server.rss(raw)
            result[name]={'items':len(entries),'root':root.tag,'sample':entries[:2],'channelFields':{x.tag.split('}')[-1]:x.text for x in root.findall('./channel/*') if x.tag.split('}')[-1] in ('lastBuildDate','pubDate','copyright')}}
        except Exception as e:result[name]={'error':str(e)[:150]}
    return result
def wavenet():
    d=server.js('https://data-api.cefas.co.uk/api/holdings/21682/recordsets')
    sample=server.js('https://data-api.cefas.co.uk/api/recordsets/12651/data?page=1&resultsPerPage=2')
    return {'recordsets':[{'id':x.get('id'),'name':x.get('name'),'licence':x.get('licence')} for x in d],'sample':sample}
def run(item):
    k,fn=item
    try:return k,fn()
    except Exception as e:return k,{'error':str(e)[:250]}
if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=4) as p:
        results=dict(p.map(run,[('warnings',warnings),('scottishRoadworks',scotland),('airSOS',air),('coastalInventory',tides),('metNorway',met),('rainMetadata',rain_metadata),('airRSS',air_rss),('cefasWaveNet',wavenet)]))
    print(json.dumps({'checkedAt':server.now(),**results},indent=2,ensure_ascii=False),flush=True)
