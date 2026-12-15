"""Chromium fixture test using production HTML/CSS/JS and embedded local assets. Network navigation is not required."""
from pathlib import Path
import json,sys,datetime as dt, threading, math, os, mimetypes, base64
from playwright.sync_api import sync_playwright
from browser_wait import wait_for
sys.path.insert(0,str(Path.cwd()));import server
now=server.now(); data={'feeds':{},'events':[]}
def rain(lat,lon):return max(0,3.7*math.exp(-((lon-(-6+(lat-53)*.75))/1.5)**2)*math.exp(-((lat-54.5)/5)**2)-.12)
weather=[dict(id=n,name=n,lat=lat,lon=lon,time=now,temp=8+i%5,wind=12+i%14,direction=240+i%30,rain=rain(lat,lon)) for i,(n,lat,lon) in enumerate(server.SITES)]
for i,r in enumerate(weather):
 r['forecast']=[dict(time=(dt.datetime.now(dt.timezone.utc).replace(minute=0,second=0,microsecond=0)+dt.timedelta(hours=j+1)).isoformat(),temp=8+i%5+j*.2,rain=.3*j,code=[61,61,3,2,3,61][j],isDay=0 if j>2 else 1) for j in range(6)]
for i,r in enumerate(weather):
 r['daily']=[dict(date=(dt.date.today()+dt.timedelta(days=j)).isoformat(),min=4+i%3,max=10+i%4+j,rain=i%4+j,wind=20+i%8,code=61) for j in range(3)]
grid=[dict(id=n,name=n,lat=lat,lon=lon,time=now,wind=18+lat%5,direction=245+lat%15,rain=rain(lat,lon),cloud=min(100,40+rain(lat,lon)*24)) for n,lat,lon in server.GRID]
rows={'weather':weather,'weather_grid':grid,'air':[dict(x,index=22+i%20,pm25=6+i%8,pm10=12+i%10,no2=18+i%15,ozone=37+i%20) for i,x in enumerate(weather)],'flood':[dict(id=str(i),name=n+' river area',lat=lat,lon=lon,time=now,severity=i%3+1,detail='Flood alert' if i%3==2 else 'Flood warning') for i,(n,lat,lon) in enumerate([site for site in server.SITES if site[0] in {'London','Manchester','Birmingham','Leeds','Newcastle','Bristol','Plymouth'}])],'quake':[dict(id='q',name='Example earthquake',lat=56.7,lon=-4,time=now,magnitude=2.1)],'sewage':[dict(id=str(i),name='Example watercourse '+str(i),lat=51.5+i*.03,lon=-.4,time=now,status=i%2) for i in range(8)]}
rows['sewage']=[dict(id='test-overflow-'+str(i),name='TEST — '+name+' watercourse',lat=51.5+i*.03,lon=-3.2,time=None if name=='Welsh Water' else now,publicationTime=now if name=='Welsh Water' else None,updated=now,status=1,company=name,detail=name) for i,name in enumerate(server.OVERFLOW_PROVIDERS)]
for k,r in rows.items():data['feeds'][k]={'rows':r,'status':'available','count':len(r),'source':server.FEEDS[k][3],'fetchedAt':now,'history':[{'value':(server.history_value(k,r) or 0)+({'weather':2.8,'air':4,'flood':1,'quake':1,'sewage':2}.get(k,1))*((11-i)/11)*math.sin(i*.6+len(k)) if k in ('weather','air') else max(0,round((server.history_value(k,r) or 0)+({'flood':2,'quake':1,'sewage':3}.get(k,1))*((11-i)/11)*math.sin(i*.5+len(k)))),'time':(dt.datetime.now(dt.timezone.utc)-dt.timedelta(minutes=(11-i)*15)).isoformat()} for i in range(12)]}
data['feeds']['sewage']['configuredProviders']=list(server.OVERFLOW_PROVIDERS)
data['feeds']['sewage']['coverage']={n:{'status':'available','monitors':1,'known':1,'active':sum(r['status']==1 and r['company']==n for r in rows['sewage'])} for n in server.OVERFLOW_PROVIDERS}

# Labelled energy fixtures use the same normalized schema as production.
def er(k,rr):data['feeds'][k]={'rows':rr,'status':'available','source':server.FEEDS[k][3],'fetchedAt':now,'history':[]}
series=[{'id':str(i),'time':(dt.datetime.now(dt.timezone.utc)-dt.timedelta(minutes=(7-i)*30)).isoformat(),'value':30+i/2} for i in range(8)]
er('weather_warnings',[{'id':'NSWWS:test','name':'Amber warning · Wind','level':'Amber','rank':2,'hazard':'Wind','headline':'TEST — fixture warning, not live','areas':'Northern Ireland; Strathclyde','nations':['Scotland','Northern Ireland'],'validFrom':now,'validTo':(dt.datetime.now(dt.timezone.utc)+dt.timedelta(hours=9)).isoformat(),'issued':now,'time':now,'state':'in force','lat':55.0,'lon':-6.0}])
er('rainfall_ea',[{'id':'EA-rain:test','name':'TEST — Rain gauge','time':now,'lat':52.1,'lon':-1.4,'value':1.2,'period':900,'unit':'mm'}])
er('quake_induced',[{'id':'induced-test','name':'TEST — induced seismicity','time':now,'lat':56.7,'lon':-4,'magnitude':2.1}]);er('quake_emsc',[{'id':'EMSC:test','name':'TEST — supplementary catalogue','time':now,'lat':56.7,'lon':-4,'magnitude':2.1,'authority':'BGS'}])
er('coastal',[{'id':str(i),'name':n,'lat':lat,'lon':lon,'time':now,'value':v,'unit':'mAOD'} for i,(n,lat,lon,v) in enumerate([('Avonmouth',51.5,-2.7,2.4),('Plymouth',50.4,-4.1,-.6),('Liverpool',53.4,-3,1.9),('Dover',51.1,1.3,.8),('Aberdeen',57.1,-2.1,1.5),('Lerwick',60.1,-1.1,-.1),('Milford Haven',51.7,-5,1.4)])])
er('marine',[{'id':'wave-'+str(i),'name':n,'lat':lat,'lon':lon,'time':now,'value':v,'period':8.5} for i,(n,lat,lon,v) in enumerate([('Irish Sea',53.7,-5.1,2.1),('Celtic Sea',50.7,-8.2,4.2),('North Channel',55.1,-5.7,1.2)])])
er('scottish_levels',[{'id':'SEPA:1','name':'TEST — Scottish gauge','time':now,'value':.83,'quality':254,'unit':'m','lat':56.2,'lon':-4.2}])
er('traffic_london',[{'id':'London:test','name':'TEST — London road disruption','time':now,'detail':'Fixture only','url':'https://tfl.gov.uk/traffic/status/','nation':'England (London)','lat':51.5,'lon':-0.12}])
er('traffic_ni',[{'id':'ni','name':'TEST — road notice','time':now,'detail':'Fixture, not live','url':'https://trafficwatchni.com/twni/traffic-news','nation':'Northern Ireland'}])
er('traffic_ni_works',[{'id':'NI-works:test','name':'TEST — B0043, POMEROY ROAD, DONAGHMORE','impact':'Lane closure','time':now,'start':now,'end':(dt.datetime.now(dt.timezone.utc)+dt.timedelta(hours=4)).isoformat(),'detail':'Fixture only','nation':'Northern Ireland','url':'https://www.trafficwatchni.com/','urlScope':'feed','status':'Within published dates'}])
er('traffic',[{'id':str(i),'name':'TEST — trunk road notice '+str(i),'time':now,'detail':'Example published incident — test data only',**({'lat':51.5+i*.05,'lon':-3.2} if i<2 else {})} for i in range(6)])
er('energy_sites',[{'id':'site','name':'TEST — renewable project','time':now,'lat':54.0,'lon':-2.0,'value':600,'technology':'Wind Onshore'}])
er('energy_ni_demand',[{'id':'NI:demand:test','time':now,'value':1400,'unit':'MW','region':'NI'}]);er('energy_ni_generation',[{'id':'NI:generation:test','time':now,'value':1136,'unit':'MW','region':'NI'}]);er('energy_ni_wind',[{'id':'NI:wind:test','time':now,'value':700,'unit':'MW','region':'NI'}])
er('energy_demand',series);er('energy_frequency',[{**x,'value':49.95+i*.012} for i,x in enumerate(series)])
er('energy_forecast',[{**x,'time':(dt.datetime.now(dt.timezone.utc)+dt.timedelta(minutes=i*30)).isoformat()} for i,x in enumerate(series)])
er('energy_price',[{**x,'value':85+i*7} for i,x in enumerate(series)])
er('energy_carbon',[{'id':'c','time':now,'value':164,'kind':'forecast'}])
er('energy_generation',[{'id':n,'time':now,'mw':v} for n,v in [('WIND',14000),('CCGT',11000),('NUCLEAR',3700),('BIOMASS',2200),('NPSHYD',500),('INTFR',400),('INTNED',-200),('INTNSL',100)]])
er('energy_mix',[{'id':n,'time':now,'value':v} for n,v in [('wind',42),('solar',4),('gas',31),('nuclear',11),('biomass',6),('hydro',2),('imports',4)]])
er('energy_regions',[{'id':str(i),'name':n,'time':now,'value':v,'lat':lat,'lon':lon} for i,(n,lat,lon,v) in enumerate([('South Wales',51.7,-3.6,270),('North Scotland',57.4,-4.5,20),('London',51.5,-.13,181),('Yorkshire',53.8,-1.1,130),('South East England',51.2,.7,200)])])
er('energy_notices',[{'id':'testnotice','name':'TEST NOTICE','time':now,'detail':'Test notice only — not live.'}])
er('powercuts',[{'id':'testcut','name':'Yorkshire','company':'Northern Powergrid','time':now,'customers':123,'lat':53.8,'lon':-1.1,'detail':'Test power cut'}])
data['feeds']['powercuts']['coverage']={'UK Power Networks':{'status':'available','customers':0,'incidents':0},'Northern Powergrid':{'status':'available','customers':123,'incidents':1}}

out=Path(sys.argv[1]) if len(sys.argv)>1 else Path('preview');out.mkdir(parents=True,exist_ok=True)
base=Path('public'); script=(base/'app.js').read_text(); dark=(base/'assets/dark-map.js').read_text()
# Production smoke tests read the committed ONS snapshot. A small explicit fixture is
# permitted only for offline development when the full geographic asset is inaccessible.
boundary_file=Path(os.environ.get('BOUNDARY_FIXTURE', str(base/'assets/uk-boundaries-2022.json')))
boundary=json.loads(boundary_file.read_text())
# Exercise the production HTTP handler, not a synthetic set_content page.
# The only simulated inputs are provider data and radar tiles.
import urllib.request, hashlib
server.snapshot=lambda: data
os.environ['DISABLE_CACHE']='1'
httpd=server.BoundedHTTPServer(('127.0.0.1',0),server.Handler)
threading.Thread(target=httpd.serve_forever,daemon=True).start()
origin='http://127.0.0.1:'+str(httpd.server_address[1])
for path,kind in [('/broadcast','text/html'),('/ops','text/html'),('/assets/extras.js','javascript'),('/assets/broadcast-policy.js','javascript'),('/assets/ops.js','javascript'),('/health','application/json'),('/ready','application/json'),('/api/live','application/json'),('/api/broadcast','application/json'),('/assets/atmosphere.js','javascript'),('/assets/energy.js','javascript'),('/assets/energy-network-areas.js','javascript'),('/assets/uk-boundaries-2022.json','application/json'),('/assets/meteocons/rain.svg','image/svg+xml')]:
 if path.endswith('uk-boundaries-2022.json') and os.environ.get('BOUNDARY_FIXTURE'):continue
 with urllib.request.urlopen(origin+path,timeout=10) as response:
  assert response.status==200 and kind in response.headers.get('Content-Type',''), (path,response.headers)
  assert response.read(), path
with urllib.request.urlopen(urllib.request.Request(origin+'/api/live',headers={'Accept-Encoding':'gzip'}),timeout=10) as response:
 import gzip
 assert response.headers.get('Content-Encoding')=='gzip'
 assert json.loads(gzip.decompress(response.read()))['feeds']['weather']['status']=='available'
with urllib.request.urlopen(origin+'/api/broadcast',timeout=10) as response:
 compact=json.loads(response.read())['feeds']['sewage']
 assert compact['monitorTotals']['monitors']==len(rows['sewage'])
 assert len(compact['rows'])==compact['monitorTotals']['active']
 assert compact['monitorTotals']['active']+compact['monitorTotals']['stopped']+compact['monitorTotals']['unknown']==len(rows['sewage'])
with urllib.request.urlopen(urllib.request.Request(origin+'/health',method='HEAD'),timeout=10) as response:
 assert response.status==200 and response.read()==b''
with urllib.request.urlopen(origin+'/app.js',timeout=10) as response:
 assert response.headers['Cache-Control']=='no-cache' and response.headers['X-Content-Type-Options']=='nosniff'
 assert "script-src 'self'" in response.headers['Content-Security-Policy']
try:
 urllib.request.urlopen(origin+'/assets/',timeout=10)
 raise AssertionError('Directory listing is exposed')
except urllib.error.HTTPError as e:
 assert e.code==404
# Real private HTTP endpoints: anonymous access fails, authorised control is bounded.
os.environ['OPS_TOKEN']='fixture-token-'+'x'*40
try:
 urllib.request.urlopen(origin+'/api/ops',timeout=10)
 raise AssertionError('Anonymous access to operations')
except urllib.error.HTTPError as e:assert e.code==401
headers={'Authorization':'Bearer '+os.environ['OPS_TOKEN'],'Content-Type':'application/json'}
with urllib.request.urlopen(urllib.request.Request(origin+'/api/ops',headers=headers),timeout=10) as response:assert 'feeds' in json.loads(response.read())
for command in ({'scene':'weather','seconds':30},{'scene':None}):
 with urllib.request.urlopen(urllib.request.Request(origin+'/api/ops/control',headers=headers,data=json.dumps(command).encode()),timeout=10) as response:assert json.loads(response.read())['scene']==command['scene']
print('Production HTTP routes, auth, control, MIME types, gzip, compact totals, cache policy and local assets passed',flush=True)
with sync_playwright() as p:
 executable=os.environ.get('CHROMIUM_PATH')
 if not executable and Path('/usr/lib/chromium/chromium').exists():executable='/usr/lib/chromium/chromium'
 b=p.chromium.launch(**({'executable_path':executable} if executable else {}),args=['--no-sandbox','--disable-dev-shm-usage'])
 page=b.new_page(viewport={'width':1920,'height':1080});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.route('https://gibs.earthdata.nasa.gov/**',lambda route:route.abort())
 if os.environ.get('BOUNDARY_FIXTURE'):page.route('**/assets/uk-boundaries-2022.json',lambda route:route.fulfill(status=200,content_type='application/json',body=json.dumps(boundary)))
 page.goto(origin+'/broadcast',wait_until='load');page.wait_for_timeout(1100)
 page.evaluate("document.querySelector('.brand small').textContent='TEST DATA — NOT LIVE'" if not os.environ.get('BOUNDARY_FIXTURE') else "document.querySelector('.brand small').textContent='TEST DATA / PARTIAL BOUNDARY FIXTURE'")
 wait_for(page,'darkMap.status==="ready"');assert page.evaluate('darkMap.metadata.countyArcs>0 && darkMap.metadata.nationArcs>0');assert 'ONS' in page.locator('footer .mapcredit').inner_text();assert page.locator('.map .mapcredit').count()==0;assert page.locator('.map-legend #radarcaption').count()==1
 if not os.environ.get('BOUNDARY_FIXTURE'): assert page.evaluate('JSON.stringify(darkMap.metadata.counts)===JSON.stringify({E:152,N:11,S:32,W:22}) || ["E","N","S","W"].every((k,i)=>darkMap.metadata.counts[k]===[152,11,32,22][i])');
 assert page.evaluate('geo.length>0');wait_for(page,'windTrails.size>20');assert page.evaluate('windTrails.sampleCount>0');assert page.locator(".forecast-strip>div").count()==6;assert page.locator('symbol#bl-weather').count()==1;assert page.locator('.forecast-strip img.forecast-icon').count()==6;wait_for(page,"[...document.querySelectorAll('.forecast-strip img')].every(im=>im.complete&&im.naturalWidth>0)");assert page.evaluate("BritainAtmosphere.weatherIconName(0,0)==='clear-night' && BritainAtmosphere.weatherIconName(2,0)==='partly-cloudy-night'");assert page.evaluate('cloudHasData');wait_for(page,'markerCache.size>0 && [...markerCache.values()].every(im=>im.complete&&im.naturalWidth>0)');assert page.locator('#legend .legend-symbol').count()==5;assert page.locator('.railcount use[href=\"#bl-warning\"]').count()==3;
 # Check actual pixels of the animated weather strip, not merely loaded image URLs.
 icon=page.locator('.forecast-strip img').first
 assert icon.get_attribute('src').endswith('/rain.svg')
 frames=[]
 for i in range(5):
  frames.append(hashlib.sha256(icon.screenshot(animations='allow')).hexdigest())
  page.wait_for_timeout(190)
 assert len(set(frames))>1, 'Forecast SVG did not animate'
 print('Meteocons animation verified from changing browser pixels',flush=True)
 print('Full map metadata:',page.evaluate('darkMap.metadata'),flush=True)
 for k in ['overview','weather','flood','quake','air','sewage']:
  if k!='overview':page.evaluate(f'setScene("{k}")');page.wait_for_timeout(1600)
  fits=page.evaluate('document.querySelector("#detail").getBoundingClientRect().bottom <= document.querySelector("#source").getBoundingClientRect().top');print(page.evaluate("[...document.querySelectorAll('#detail,#source,.scene,.overview-grid,.overview-card,.citystrip')].map(e=>[e.className,e.id,e.getBoundingClientRect().top,e.getBoundingClientRect().bottom])"));print(k,page.locator('#title').inner_text(),fits);assert fits,k;print('rail sizes',page.evaluate("[...document.querySelectorAll('.railpanel,.broadcast-panel')].map(e=>[e.querySelector('h2').textContent,e.scrollHeight,e.clientHeight,e.getBoundingClientRect().bottom])"));assert page.evaluate("[...document.querySelectorAll('.railpanel,.broadcast-panel')].every(e=>e.scrollHeight<=e.clientHeight+2 && e.getBoundingClientRect().bottom<=document.querySelector('main').getBoundingClientRect().bottom)"), 'left rail clipping';page.screenshot(path=str(out/(k+'.png')))
 page.evaluate('setScene("quake")');wait_for(page,'!changing&&scene==="quake"')
 assert 'Catalogue cross-check' in page.locator('#detail').inner_text()
 assert 'EMSC' in page.locator('#source').inner_text()
 assert page.evaluate('Object.keys(data.seismicEvidence.emscMatches).length===1 && rows("quake").length===1')
 assert page.evaluate('document.querySelector("#detail").getBoundingClientRect().bottom<=document.querySelector("#source").getBoundingClientRect().top+2')
 page.screenshot(path=str(out/'quake-cross-check.png'))
 page.evaluate('setScene("weather")');wait_for(page,'!changing&&scene==="weather"')
 assert 'EA observed rain' in page.locator('#detail').inner_text()
 assert 'Met Office weather warnings' in page.locator('#detail').inner_text() and 'Crown copyright' in page.locator('#detail').inner_text(), 'official warnings card missing'
 assert page.evaluate('[...document.querySelectorAll("#detail .scene-support")].some(e=>e.textContent.includes("Met Office weather warnings")&&getComputedStyle(e).display!=="none")'), 'warnings card hidden by fit'
 assert 'Environment Agency rainfall data' in page.locator('#source').inner_text()
 assert page.evaluate('document.querySelector("#detail").getBoundingClientRect().bottom<=document.querySelector("#source").getBoundingClientRect().top+2')
 page.screenshot(path=str(out/'weather-observed-rain.png'))
 page.evaluate("""()=>{data.feeds.weather.status='stale';data.feeds.weather_met={status:'available',source:'MET Norway',rows:[{id:'MET:Cardiff',name:'Cardiff',temp:9,wind:12,time:new Date().toISOString(),lat:51.48,lon:-3.18}]};render()}""")
 assert 'limited coverage' in page.locator('#title').inner_text()
 assert 'MET Norway' in page.locator('#source').inner_text()
 assert 'No substituted UK grid' in page.locator('#detail').inner_text()
 assert 'Met Office weather warnings' in page.locator('#detail').inner_text(), 'warnings must not depend on the model feed'
 page.screenshot(path=str(out/'weather-met-fallback.png'))
 page.evaluate("data.feeds.weather.status='available';delete data.feeds.weather_met;render()")

 # Overview coverage phase uses actual API registry and must fit the broadcast.
 page.evaluate('setScene("overview")');wait_for(page,'!changing&&scene==="overview"')
 page.evaluate('started=performance.now()-19000');wait_for(page,'weatherPhase===1 && !!document.querySelector(".coverage-matrix")')
 assert page.locator('.coverage-matrix tbody tr').count()==12
 assert page.locator('.coverage-matrix tbody tr').first.locator('td').count()==4
 assert page.evaluate('document.querySelector(".coverage-panel").scrollHeight<=document.querySelector(".coverage-panel").clientHeight+2')
 page.screenshot(path=str(out/'overview-coverage.png'))
 # Real animation clock drives the underline; only one normal tab has a fill.
 page.evaluate('setScene("weather")');wait_for(page,'!changing&&scene==="weather"')
 page.evaluate('started=performance.now()-duration*.25;updateCategoryProgress()')
 first=page.evaluate('parseFloat(getComputedStyle(document.querySelector("#screen")).getPropertyValue("--view-progress"))')
 page.wait_for_timeout(500)
 second=page.evaluate('parseFloat(getComputedStyle(document.querySelector("#screen")).getPropertyValue("--view-progress"))')
 assert .24<=first<=.28 and second>first, (first,second)
 assert page.evaluate('[...document.querySelectorAll(".header-topics>[data-topic]")].filter(e=>getComputedStyle(e,"::after").display!=="none"&&getComputedStyle(e,"::after").content!=="none").length===1')
 page.evaluate('started=performance.now()-duration*.5;updateCategoryProgress()')
 assert page.evaluate('Math.abs(new DOMMatrix(getComputedStyle(document.querySelector(".header-topics .current"),"::after").transform).a-.5)<.02')
 page.screenshot(path=str(out/'category-progress.png'))
 assert page.evaluate('topics.length<=10 && new Set(topics).size===topics.length')
 assert page.evaluate('document.querySelectorAll(".header-topics [data-topic]").length===10 && !document.querySelector(".header-centre strong")')
 assert page.evaluate('new Set([...document.querySelectorAll(".header-topics [data-topic]")].map(e=>getComputedStyle(e).getPropertyValue("--topic-tone"))).size===10')
 page.evaluate('setScene("energy")');wait_for(page,'!changing && scene==="energy"')
 for panel in range(6):
  page.evaluate(f'energyPanel={panel};started=performance.now()-{panel*12000};render()')
  if panel==0:
   assert 'Northern Ireland' in page.locator('#detail').inner_text()
   assert 'Supported by EirGrid Group Data' in page.locator('#source').inner_text()
  page.wait_for_timeout(300)
  assert page.evaluate('document.querySelector("#detail").getBoundingClientRect().bottom<=document.querySelector("#source").getBoundingClientRect().top'),('energy detail',panel)
  assert page.evaluate("[...document.querySelectorAll('.railpanel')].every(e=>e.scrollHeight<=e.clientHeight+2 && e.scrollWidth<=e.clientWidth+2)"),('energy rail',panel)
  assert page.evaluate('typeof EnergyNetworkAreas!=="undefined" && EnergyNetworkAreas.length===7'), 'missing network coverage geometry'
  assert page.evaluate('document.querySelector("#legend .energy-outage-key")?.textContent.includes("1 report ·")'), ('outage legend missing',panel)
  # Inspect the actual animation path; not a manual invocation of Energy.map.
  assert page.evaluate('typeof Energy.outages==="function" && markerRects.some(r=>r.w>=35)'), ('mapped outage layer missing',panel)
  page.screenshot(path=str(out/f'energy-{panel}.png'))
 assert page.evaluate('Energy.cov()===2 && Energy.renew()===54')
 # Hold the 15 s background poll while fixture data is mutated in place; a poll landing mid-check
 # replaced the injected outages on loaded CI runners. Acquired atomically when no poll is in flight.
 wait_for(page,'!polling && (polling=true)')
 # Stress the real layout with five large outages, including an unmapped report.
 page.evaluate("""() => {
  const f=data.feeds.powercuts;
  f.rows=[...Array(5)].map((_,i)=>({id:'crowd-'+i,name:'Long regional power cut '+i,company:'Northern Powergrid',customers:1500-i*200,lat:53.8+i*.05,lon:-1.1,time:new Date().toISOString()}));
  delete f.rows[4].lat;delete f.rows[4].lon;energyPanel=2;started=performance.now()-24000;render();
 }""")
 # Wait for the rendered legend instead of a fixed 200 ms sleep (slow CI runners missed it).
 wait_for(page,"(document.querySelector('#legend .energy-outage-key')?.innerText||'').includes('1 unmapped')")
 assert page.evaluate('document.querySelector("#scene").scrollHeight<=document.querySelector("#scene").clientHeight+2')
 assert page.locator('.energy-coverage-note').is_visible()
 page.screenshot(path=str(out/'energy-outages-crowded.png'))
 # Exercise the actual evidence display, not just the previous single-source fixture.
 detail_text=page.evaluate("""() => {
  const f=data.feeds.powercuts;
  f.coverage['National Grid Electricity Distribution']={status:'available',customers:1500,incidents:1,reconciliation:{availableSources:2,matched:1,singleSource:0,conflicting:0,withheld:1,planned:1}};
  f.rows[0].company='National Grid Electricity Distribution';f.rows[0].planned=true;
  render();
  // Read the synchronous render result here: a background poll can replace the injected fixture afterwards.
  return document.querySelector('#detail').innerText;
 }""")
 assert '2 feeds' in detail_text and '1 withheld' in detail_text and '(planned)' in detail_text, detail_text[:400]
 assert page.evaluate('document.querySelector("#scene").scrollHeight<=document.querySelector("#scene").clientHeight+2')
 assert 'partial data' in page.locator('#feedstatus').inner_text()
 page.screenshot(path=str(out/'energy-reconciliation.png'))
 page.evaluate("""() => {
  data.feeds.powercuts.coverage['National Grid Electricity Distribution'].status='stale';render();
 }""")
 assert '2 feeds' not in page.locator('#detail').inner_text()
 page.evaluate("""() => {
  delete data.feeds.powercuts.coverage['National Grid Electricity Distribution'];
  data.feeds.powercuts.rows[0].company='Northern Powergrid';delete data.feeds.powercuts.rows[0].planned;render();
 }""")
 # Stale rows can remain in an API response for diagnostics, but never on the map.
 page.evaluate('data.feeds.powercuts.status="stale";render()')
 assert 'Data unavailable' in page.locator('#legend .energy-outage-key').inner_text()
 assert page.evaluate('Energy.outages(performance.now(),true)===0')
 page.screenshot(path=str(out/'energy-outages-stale.png'))
 page.evaluate('data.feeds.powercuts.status="available";render()')
 page.evaluate('polling=false')
 print('All six energy sub-scenes and actual fixture totals passed',flush=True)
 for extra in ('outlook','coastal','traffic'):
  page.evaluate('k=>setScene(k)',extra);wait_for(page,'k=>!changing&&scene===k',arg=extra)
  assert page.evaluate('document.querySelector("#detail").getBoundingClientRect().bottom<=document.querySelector("#source").getBoundingClientRect().top+2'),extra
  assert page.evaluate('document.querySelectorAll(".context-rail").length===3 && [...document.querySelectorAll(".context-rail")].every(e=>e.scrollHeight<=e.clientHeight+2 && e.scrollWidth<=e.clientWidth+2)'),('extended rail',extra)
  assert page.evaluate('k=>document.querySelector(".header-topics .current").dataset.topic===k',extra)
  assert page.evaluate('[...document.querySelectorAll(".header-topics span")].every(e=>e.scrollWidth<=e.clientWidth+2&&e.getBoundingClientRect().right<=document.querySelector(".clock").getBoundingClientRect().left)'),('category strip',extra)
  if extra=='outlook':assert 'Met Office warnings' in page.locator('#detail').inner_text(),'outlook warnings panel missing'
  page.screenshot(path=str(out/(extra+'.png')))
  page.evaluate('k=>started=performance.now()-(k==="traffic"?duration/Extras.trafficPhaseCount()*1.5:15000)',extra);wait_for(page,'weatherPhase===1')
  assert page.evaluate('document.querySelector("#scene").scrollHeight<=document.querySelector("#scene").clientHeight+2'),extra
  assert page.evaluate('[...document.querySelectorAll(".context-rail")].every(e=>e.scrollHeight<=e.clientHeight+2 && e.scrollWidth<=e.clientWidth+2)'),('extended rail second phase',extra)
  if extra=='traffic':
   page.evaluate('started=performance.now()-duration/Extras.trafficPhaseCount()*2.5');wait_for(page,'weatherPhase===2');assert 'London' in page.locator('#title').inner_text();assert 'TfL' in page.locator('#source').inner_text();assert page.evaluate('document.querySelector("#scene").scrollHeight<=document.querySelector("#scene").clientHeight+2')
  page.screenshot(path=str(out/(extra+'-second.png')))
 # Freeze snapshot replacement while testing the additional in-page roadworks fixture.
 # The independent polling and recovery checks below still exercise the real HTTP route.
 wait_for(page,'!polling && (polling=true)')
 page.evaluate("""()=>{data.feeds.traffic_scotland_works={status:'available',source:'Scottish Road Works Register · OGL v3.0',rows:[{id:'SRWR:test:1',name:'TEST — Scottish works',time:new Date().toISOString(),archiveAt:new Date().toISOString(),lat:56.1,lon:-4.2,impact:'High',status:'Commenced'}]};weatherPhase=3;started=performance.now()-duration*3.05/Extras.trafficPhaseCount();render()}""")
 assert 'Scottish registered roadworks' in page.locator('#title').inner_text()
 assert 'not live traffic incidents' in page.locator('#mapnote').inner_text()
 assert 'Scottish Road Works Register' in page.locator('#source').inner_text()
 page.screenshot(path=str(out/'traffic-scottish-registered.png'))
 phases=page.evaluate("() => ({count:Extras.trafficPhaseCount(),feeds:Extras.trafficKeys().map(k=>[k,active(k)])})")
 assert phases['count']==5, phases
 page.evaluate('started=performance.now()-duration*4.05/Extras.trafficPhaseCount()');wait_for(page,'weatherPhase===4')
 assert 'Northern Ireland registered roadworks' in page.locator('#title').inner_text() and 'DfI Traffic Information and Control Centre' in page.locator('#source').inner_text()
 assert page.evaluate('document.querySelector("#scene").scrollHeight<=document.querySelector("#scene").clientHeight+2') and page.evaluate('[...document.querySelectorAll(".context-rail")].every(e=>e.scrollHeight<=e.clientHeight+2)')
 page.screenshot(path=str(out/'traffic-ni-roadworks.png'))
 page.evaluate('delete data.feeds.traffic_scotland_works;polling=false;render()')
 ops=b.new_page(viewport={'width':1440,'height':1000});ops.goto(origin+'/ops');ops.locator('#token').fill(os.environ['OPS_TOKEN']);ops.locator('#auth button').click();wait_for(ops,'!document.querySelector("#dashboard").hidden');assert ops.locator('#feeds tr').count()>=10;ops.screenshot(path=str(out/'operations.png'));ops.close()
 page.evaluate('setScene("flood")');wait_for(page,'!changing && scene==="flood"');page.evaluate('started=performance.now()-12000');wait_for(page,'weatherPhase===1 && target.z===2');assert page.locator('#mapnote').inner_text().startswith('Existing warning area');page.evaluate('started=performance.now()-25000');wait_for(page,'weatherPhase===2 && target.z<1');assert 'Scottish water levels' in page.locator('#title').inner_text();assert 'SEPA' in page.locator('#source').inner_text();print('existing-event map tour and Scottish gauge phase passed')
 page.evaluate("""()=>{data.feeds.english_levels={status:'available',source:'This uses Environment Agency flood and river level data from the real-time data API (Beta)',rows:[{id:'EA:1',name:'TEST — EA gauge',time:new Date().toISOString(),lat:52.5,lon:-1.5,value:-.4,unit:'mASD'}]};render()}""")
 assert page.locator('#title').inner_text()=='Inland water levels'
 assert 'EA · TEST' in page.locator('#detail').inner_text() and 'mASD' in page.locator('#detail').inner_text()
 assert 'SEPA' in page.locator('#source').inner_text() and 'Environment Agency' in page.locator('#source').inner_text()
 assert page.evaluate('document.querySelector("#scene").scrollHeight<=document.querySelector("#scene").clientHeight+2')
 page.screenshot(path=str(out/'flood-inland-gauges.png'))
 page.evaluate('delete data.feeds.english_levels;render()')

 page.evaluate('setScene("quake",{...rows("quake")[0],topic:"quake",detectedAt:new Date().toISOString()})');wait_for(page,'!changing&&focus?.topic==="quake"');assert page.locator('#title').inner_text()=='Example earthquake';assert page.evaluate('document.querySelector("#detail").getBoundingClientRect().bottom <= document.querySelector("#source").getBoundingClientRect().top');page.screenshot(path=str(out/'incident.png'));page.evaluate('started=performance.now()-duration-100');page.wait_for_timeout(850);assert page.locator('#title').inner_text()!='Example earthquake';print('automatic rotation resumed');
 page.evaluate('''async()=>{window.fetch=async()=>({ok:true,json:async()=>({...data,feeds:{...data.feeds,weather:{...data.feeds.weather,status:"stale"},weather_grid:{...data.feeds.weather_grid,status:"stale"}}})});while(polling||changing)await new Promise(r=>setTimeout(r,25));await poll();setScene("weather");}''');wait_for(page,'!changing&&!polling&&scene==="weather"&&!active("weather")');assert '—' in page.locator('#summary').inner_text();print('stale data is not displayed as zero');print('errors',errors);assert not errors
 # Exercise the actual tile loader using an intercepted PNG, never a live-data claim.
 import struct,zlib
 def chunk(k,d):return struct.pack('>I',len(d))+k+d+struct.pack('>I',zlib.crc32(k+d)&0xffffffff)
 png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b'\x00\x00\x66\xff\x80'))+chunk(b'IEND',b'')
 page.route('https://tilecache.rainviewer.com/**',lambda route:route.fulfill(status=200,content_type='image/png',body=png))
 page.evaluate("data.feeds.weather.status='available';data.feeds.weather_grid.status='available';data.feeds.radar={status:'available',rows:[{id:'1',time:new Date(Date.now()-600000).toISOString(),path:'/v2/radar/a7e66569eefb'},{id:'2',time:new Date(Date.now()-300000).toISOString(),path:'/v2/radar/319bd4ad46ff'}]};updateRadar();render();")
 wait_for(page,'radarReady.length===2 && radarReady.every(f=>f.tiles.every(q=>q.im.complete&&q.im.naturalWidth))');wait_for(page,'document.querySelector("#radarcaption").textContent.includes("RainViewer")');assert page.evaluate('drawRadar(0) && radarFrameLabel===when(radarReady[0].time) && drawRadar(950) && radarFrameLabel===when(radarReady[1].time)');print('radar tile loading, attribution and frame switching passed')
 page.evaluate('data.feeds.radar.status="stale";updateRadar()');wait_for(page,'!document.querySelector("#radarcaption").textContent && !document.querySelector("#legend").classList.contains("radar-on")');print('radar fallback passed');assert not errors;assert page.evaluate('darkMap.status==="ready"');print('Vector basemap and boundary layer remain active; no raster map required')
 # A fresh page exercises real HTTP failure/recovery, rather than replacing window.fetch.
 recovery=b.new_page(viewport={'width':1920,'height':1080})
 errors2=[];recovery.on('pageerror',lambda e:errors2.append(str(e)))
 attempts={'coast':0,'boundary':0}
 def flaky_map(route,key):
  attempts[key]+=1
  if attempts[key]==1:route.fulfill(status=503,body='Temporary failure')
  elif key=='boundary' and os.environ.get('BOUNDARY_FIXTURE'):route.fulfill(status=200,content_type='application/json',body=json.dumps(boundary))
  else:route.continue_()
 recovery.route('**/map.json',lambda route:flaky_map(route,'coast'))
 recovery.route('**/assets/uk-boundaries-2022.json',lambda route:flaky_map(route,'boundary'))
 recovery.goto(origin+'/broadcast',wait_until='load')
 wait_for(recovery,'geo.length>0 && darkMap.status==="ready" && active("weather")',timeout=45000)
 assert attempts['coast']>=2 and attempts['boundary']>=2,attempts
 print('Startup map assets recover automatically after HTTP 503',attempts,flush=True)
 # Rotation deliberately continues during a map outage, so explicitly return to
 # the overview before checking its provider breakdown.
 wait_for(recovery,'!changing')
 recovery.evaluate('idx=0;setScene("overview")')
 wait_for(recovery,'!changing && scene==="overview"')
 recovery.evaluate("data.feeds.sewage.history=[];render()")
 assert recovery.locator('.provider-row').count()==len(server.OVERFLOW_PROVIDERS)
 recovery.evaluate("data.feeds.sewage.status='stale';render()")
 assert recovery.evaluate("[...document.querySelectorAll('.provider-row b')].every(e=>e.textContent==='—')")
 print('Startup provider breakdown and stale provider values passed',flush=True)
 recovery.evaluate("data.feeds.flood.history=[];data.feeds.weather.history=[];render()")
 assert recovery.locator('.flood-rail .railchart').count()==0
 assert recovery.evaluate("spark('weather','#fff')===''")
 assert recovery.locator('#tickerlabel').inner_text()==''
 print('Empty history graphs and routine ticker label suppressed',flush=True)
 recovery.route('**/api/broadcast',lambda route:route.fulfill(status=503,body='Temporary failure'))
 recovery.evaluate('poll()')
 wait_for(recovery,'connectionDown && !active("weather")')
 assert 'Connection lost' in recovery.locator('#feedstatus').inner_text()
 recovery.evaluate('render()')
 assert 'connection interrupted' in recovery.locator('#ticker').inner_text()
 recovery.unroute('**/api/broadcast')
 recovery.evaluate('poll()')
 wait_for(recovery,'!connectionDown && active("weather")')
 assert not errors2,errors2
 print('HTTP connection loss, stale data, persistent warning and recovery passed',flush=True)
 # Test the real event queue and polling path. Inject only provider fixtures.
 recovery.evaluate('idx=1;setScene("weather")')
 wait_for(recovery,'!changing && scene==="weather"')
 recovery.evaluate('started=performance.now()-12000')
 wait_for(recovery,'weatherPhase===1 && target.z>1.25')
 tour=recovery.evaluate('()=>({scene,idx,phase:weatherPhase,target:{...target},name:regionalName})')
 # A fresh report arrives via the actual compact HTTP route while zooming.
 import copy
 fresh=copy.deepcopy(server.broadcast_snapshot(data))
 stamp=server.now()
 ev=dict(id='new-motion-q',name='TEST — new seismic report',lat=56.3,lon=-4.2,time=stamp,magnitude=2.4,topic='quake',eventId='quake:new-motion-q:'+stamp,detectedAt=stamp)
 fresh['feeds']['quake']['rows'].append({k:v for k,v in ev.items() if k not in ('topic','eventId','detectedAt')})
 fresh['feeds']['quake']['fetchedAt']=stamp
 fresh['events']=[ev]
 recovery.route('**/api/broadcast',lambda route:route.fulfill(status=200,content_type='application/json',body=json.dumps(fresh)))
 recovery.evaluate('poll()')
 wait_for(recovery,'!changing && focus?.eventId==="quake:new-motion-q:"+focus.time',timeout=3500)
 assert recovery.evaluate('suspendedTour.phase===1 && suspendedTour.scene==="weather"')
 assert recovery.evaluate('target.z===2.7')
 assert recovery.locator('#breakingOverlay').is_visible()
 assert not recovery.locator('.header-topics').is_visible()
 assert recovery.locator('#breakingCategory').inner_text()=='Earthquakes'
 assert recovery.locator('.breaking-tag').inner_text()=='NEW INCIDENT'
 assert recovery.locator('#breakingTitle').inner_text()=='Magnitude 2.4 earthquake — '+ev['name']
 saved_fraction=recovery.evaluate('suspendedTour.elapsed/suspendedTour.duration')
 recovery.evaluate('started=performance.now()-duration*.5;updateCategoryProgress()')
 assert recovery.evaluate('Math.abs(new DOMMatrix(getComputedStyle(document.querySelector("#breakingOverlay"),"::after").transform).a-.5)<.02')
 recovery.screenshot(path=str(out/'regional-interruption.png'))
 recovery.evaluate('started=performance.now()-duration-10')
 wait_for(recovery,'!changing && !focus && scene==="weather"')
 resumed=recovery.evaluate('()=>({scene,idx,phase:weatherPhase,target:{...target},name:regionalName})')
 assert resumed==tour,(tour,resumed)
 assert abs(recovery.evaluate('parseFloat(document.querySelector("#screen").style.getPropertyValue("--view-progress"))')-saved_fraction)<.04
 assert not recovery.locator('#breakingOverlay').is_visible()
 assert recovery.locator('.header-topics').is_visible()
 recovery.screenshot(path=str(out/'regional-resumed.png'))
 # No repeat interruption from a duplicate snapshot.
 recovery.evaluate('poll()')
 recovery.wait_for_timeout(350)
 assert recovery.evaluate('!focus && queue.length===0')
 # Verify immediate interruption even in the first seven seconds of a scene.
 recovery.evaluate('idx=0;setScene("overview")')
 wait_for(recovery,'!changing && scene==="overview"')
 stamp2=server.now()
 ev2={**ev,'id':'new-motion-q-2','name':'TEST — second seismic report','time':stamp2,'eventId':'quake:new-motion-q-2:'+stamp2,'detectedAt':stamp2}
 fresh['feeds']['quake']['rows'].append({k:v for k,v in ev2.items() if k not in ('topic','eventId','detectedAt')})
 fresh['feeds']['quake']['fetchedAt']=stamp2
 fresh['events']=[ev,ev2]
 recovery.evaluate('poll()')
 assert recovery.evaluate('!focus&&performance.now()<incidentCooldownUntil')
 recovery.wait_for_timeout(1000)
 assert recovery.evaluate('!focus&&queue.some(e=>e.id==="new-motion-q-2")')
 wait_for(recovery,'!changing && focus?.id==="new-motion-q-2"',timeout=8000)
 assert recovery.evaluate('started-lastIncidentEndedAt>=5000')
 assert recovery.evaluate('suspendedTour.elapsed<10000')
 assert not errors2,errors2
 print('Verified new HTTP report interrupts regional zoom immediately, resumes exact tour, suppresses duplicate and interrupts early scene',flush=True)
 recovery.evaluate('started=performance.now()-duration-10')
 wait_for(recovery,'!changing && !focus && scene==="overview"')
 stamp3=server.now()
 cut=dict(id='new-powercut',name='TEST — Cardiff',company='Northern Powergrid',customers=250,lat=53.8,lon=-1.1,time=stamp3,topic='powercuts',eventId='powercuts:new-powercut:'+stamp3,detectedAt=stamp3)
 fresh['feeds']['powercuts']['rows'].append({k:v for k,v in cut.items() if k not in ('topic','eventId','detectedAt')})
 fresh['feeds']['powercuts']['fetchedAt']=stamp3
 fresh['events']=[cut]
 recovery.evaluate('poll()')
 wait_for(recovery,'!changing && focus?.id==="new-powercut" && scene==="energy"',timeout=8500)
 assert recovery.evaluate('started-lastIncidentEndedAt>=5000')
 assert recovery.locator('#breakingTitle').inner_text()=='Power cut in TEST — Cardiff'
 assert recovery.locator('#breakingCategory').inner_text()=='Energy & Power'
 assert '250' in recovery.locator('#summary').inner_text()
 assert '250 customers off supply' in recovery.locator('#breakingMeta').inner_text()
 assert 'Source: Northern Powergrid' in recovery.locator('#breakingSource').inner_text()
 recovery.screenshot(path=str(out/'powercut-interruption.png'))
 recovery.evaluate('started=performance.now()-duration-10')
 wait_for(recovery,'!changing && !focus && scene==="overview"')
 print('New confirmed power cut interrupts normal rotation and resumes exact previous scene',flush=True)
 # Check current severity (not the stale event envelope), priority and manual holds through the real scheduler.
 recovery.evaluate('idx=0;setScene("overview")');wait_for(recovery,'!changing&&scene==="overview"')
 stamp4=server.now()
 urgent={**cut,'id':'urgent-cut','name':'TEST — major power cut','time':stamp4,'eventId':'powercuts:urgent-cut:'+stamp4,'detectedAt':stamp4,'customers':120}
 routine={**ev,'id':'routine-q','time':stamp4,'eventId':'quake:routine-q:'+stamp4,'detectedAt':stamp4}
 fresh['feeds']['powercuts']['rows'].append({**urgent,'customers':6000})
 fresh['feeds']['quake']['rows'].append(routine)
 fresh['feeds']['powercuts']['fetchedAt']=stamp4;fresh['feeds']['quake']['fetchedAt']=stamp4
 fresh['control']={'scene':'overview','until':dt.datetime.now(dt.timezone.utc).timestamp()+180,'revision':99,'mode':'adaptive'}
 fresh['events']=[routine]
 recovery.evaluate('poll()');wait_for(recovery,'manualControl?.revision===99&&!polling')
 assert recovery.evaluate('!focus && queue.some(e=>e.id==="routine-q")')
 fresh['events']=[routine,urgent];recovery.evaluate('poll()')
 wait_for(recovery,'!changing&&focus?.id==="urgent-cut"',timeout=8500)
 assert recovery.evaluate('started-lastIncidentEndedAt>=5000')
 assert recovery.locator('#breakingOverlay').is_visible()
 assert recovery.locator('#breakingCategory').inner_text()=='Energy & Power'
 assert 'MAJOR INCIDENT' in recovery.locator('#eyebrow').inner_text()
 assert recovery.locator('.breaking-tag').inner_text()=='MAJOR INCIDENT'
 assert '6,000' in recovery.locator('#summary').inner_text()
 recovery.screenshot(path=str(out/'major-report.png'))
 recovery.evaluate('started=performance.now()-duration-10')
 wait_for(recovery,'!changing&&!focus&&scene==="overview"')
 assert recovery.evaluate('queue.some(e=>e.id==="routine-q")')
 fresh['control']={'scene':None,'until':0,'revision':100,'mode':'fixed'}
 recovery.evaluate('poll()');wait_for(recovery,'!changing&&focus?.id==="routine-q"',timeout=8500)
 assert recovery.evaluate('started-lastIncidentEndedAt>=5000')
 print('Major report uses current provider severity, interrupts operator hold and retains routine report until release',flush=True)
 recovery.evaluate('started=performance.now()-duration-10');wait_for(recovery,'!changing&&!focus')
 stamp5=server.now()
 resolved={**cut,'incidentKind':'resolved','resolution':'Supply restored','resolvedAt':stamp5,'detectedAt':stamp5,'eventId':'resolved-test'}
 fresh['feeds']['powercuts']['rows']=[r for r in fresh['feeds']['powercuts']['rows'] if r['id']!=cut['id']]
 fresh['feeds']['powercuts']['resolutions']=[resolved];fresh['events']=[resolved]
 recovery.evaluate('poll()');wait_for(recovery,'!changing&&focus?.incidentKind==="resolved"',timeout=8500)
 assert recovery.locator('.breaking-tag').inner_text()=='INCIDENT RESOLVED'
 assert 'Restored' in recovery.locator('#summary').inner_text()
 assert 'previously off supply' in recovery.locator('#breakingMeta').inner_text()
 recovery.screenshot(path=str(out/'resolved-incident.png'))
 recovery.evaluate('started=performance.now()-duration-10');wait_for(recovery,'!changing&&!focus')
 assert not errors2,errors2
 # Deliberate single-frame failure must recover without page reload.
 before=recovery.evaluate('framesRendered')
 recovery.evaluate("""()=>{const original=darkMap.draw;darkMap.draw=(...args)=>{darkMap.draw=original;throw Error('Injected one-frame failure');};}""")
 wait_for(recovery,'renderFailures===1')
 wait_for(recovery,'n=>renderFailures===0&&framesRendered>n',arg=before,timeout=8000)
 assert recovery.evaluate('performance.now()-lastGoodFrame<2000')
 print('Completed-frame watchdog and bounded render retry recover without reloading',flush=True)
 # A thrown render inside the asynchronous scene transition must not leave
 # the rotation permanently locked or its opacity faded.
 before=recovery.evaluate('renderErrorsTotal')
 recovery.evaluate("""()=>{const original=render;render=()=>{render=original;throw Error('Injected transition failure');};setScene('coastal');}""")
 wait_for(recovery,'n=>renderErrorsTotal>n&&!changing&&!pendingRender&&scene==="coastal"',arg=before,timeout=8000)
 assert recovery.evaluate('!document.querySelector("#scene").classList.contains("fade")')
 recovery.evaluate('setScene("traffic")')
 wait_for(recovery,'!changing&&scene==="traffic"')
 print('Asynchronous scene transition failure recovers and rotation continues',flush=True)
 before=recovery.evaluate('renderErrorsTotal')
 recovery.evaluate("""()=>{const original=render;render=()=>{render=original;throw Error('Injected snapshot presentation failure');};poll();}""")
 wait_for(recovery,'n=>renderErrorsTotal>n&&!polling&&!pendingRender',arg=before,timeout=8000)
 assert recovery.evaluate('!connectionDown&&active("weather")'), 'UI exception incorrectly made providers stale'
 print('Snapshot presentation error is isolated from upstream feed status',flush=True)
 # Simultaneous upstream failure is not a browser disconnect. Preserve the
 # map, the ten categories and the unavailable state instead of inventing zeroes.
 recovery.evaluate("""()=>{window.fetch=async()=>({ok:true,json:async()=>({...data,events:[],control:null})});for(const f of Object.values(data.feeds))f.status='unavailable';data.events=[];queue=[];manualControl=null;focus=null;updateRadar();render();}""")
 for k in ('overview','weather','flood','quake','air','sewage','energy','outlook','coastal','traffic'):
  recovery.evaluate('k=>setScene(k)',k)
  wait_for(recovery,'k=>!changing&&scene===k',arg=k)
  assert recovery.evaluate('!connectionDown && topics.length===10 && !Object.keys(data.feeds).some(active)'),k
  assert recovery.evaluate('document.querySelector("#detail").getBoundingClientRect().bottom<=document.querySelector("#source").getBoundingClientRect().top+2'),('degraded detail',k)
  assert recovery.evaluate('[...document.querySelectorAll(".railpanel,.broadcast-panel")].every(e=>e.scrollHeight<=e.clientHeight+2&&e.scrollWidth<=e.clientWidth+2)'),('degraded rail',k)
  if k=='energy':
   assert recovery.evaluate('Energy.outages(performance.now(),true)===0')
   for pidx in range(6):
    recovery.evaluate('i=>{energyPanel=i;started=performance.now()-i*12000;render()}',pidx)
    assert recovery.evaluate('document.querySelector("#scene").scrollHeight<=document.querySelector("#scene").clientHeight+2'),('degraded energy',pidx)
    recovery.screenshot(path=str(out/('degraded-energy-'+str(pidx)+'.png')))
  else:recovery.screenshot(path=str(out/('degraded-'+k+'.png')))
 print('All ten categories and six energy panels survive complete upstream data failure without false live markers or clipping',flush=True)
 assert not errors2,errors2
 # Refresh must not return an existing browser source to Overview.
 continuity=b.new_page(viewport={'width':1920,'height':1080})
 continuity.goto(origin+'/broadcast',wait_until='load')
 wait_for(continuity,'active("weather")&&!changing')
 continuity.evaluate('idx=topics.indexOf("energy");setScene("energy")')
 wait_for(continuity,'!changing&&scene==="energy"')
 continuity.evaluate('started=performance.now()-27000;energyPanel=2;saveContinuity()')
 continuity.reload(wait_until='load')
 wait_for(continuity,'continuityRestored&&scene==="energy"&&energyPanel===2&&active("powercuts")')
 assert continuity.evaluate('performance.now()-started>=27000 && performance.now()-started<36000')
 continuity.screenshot(path=str(out/'refresh-continuity.png'))
 continuity.close()
 print('Actual Chromium reload preserves rotation and energy sub-panel',flush=True)
 b.close()
httpd.shutdown();httpd.server_close()
