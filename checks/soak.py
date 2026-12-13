"""Long continuous OBS-like Chromium soak. Run on target host; no synthetic data."""
import argparse,json,time,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('--url',default='https://britain-live-production.up.railway.app');p.add_argument('--hours',type=float,default=24);p.add_argument('--out',default='soak.jsonl');a=p.parse_args()
if not .01<=a.hours<=72:raise SystemExit('Hours must be between 0.01 and 72')
path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True)
deadline=time.monotonic()+a.hours*3600;errors=[];samples=0;failures=0;scenes=set()
with sync_playwright() as pw,pw.chromium.launch(args=['--no-sandbox','--enable-precise-memory-info']) as browser,path.open('w') as out:
 page=browser.new_page(viewport={'width':1920,'height':1080});page.on('pageerror',lambda e:errors.append(str(e)[:300]))
 page.goto(a.url.rstrip('/')+'/broadcast',wait_until='load',timeout=60000)
 page.wait_for_function('typeof scene!=="undefined" && geo.length>0',timeout=90000)
 previous=None
 while time.monotonic()<deadline:
  sample={'timestamp':time.time(),'errors':errors[-10:]}
  try:
   sample.update(page.evaluate("""()=>({scene,phase:weatherPhase,energyPanel,connectionDown,frameAge:performance.now()-last,heap:performance.memory?.usedJSHeapSize??null,clipping:document.querySelector('#scene').scrollHeight-document.querySelector('#scene').clientHeight,feeds:Object.fromEntries(Object.entries(data.feeds).map(([k,v])=>[k,v.status]))})"""))
   with urllib.request.urlopen(a.url.rstrip('/')+'/health',timeout=15) as resp:sample['health']=json.load(resp)
   scenes.add(sample['scene'])
   if sample['frameAge']>15000 or sample['clipping']>2 or sample['connectionDown']:failures+=1
  except Exception as e:sample['error']=str(e)[:300];failures+=1
  out.write(json.dumps(sample)+'\n');out.flush();samples+=1;page.wait_for_timeout(15000)
 summary={'samples':samples,'failures':failures,'browserErrors':len(errors),'scenes':sorted(scenes),'hours':a.hours}
 print(json.dumps(summary));out.write(json.dumps({'summary':summary})+'\n')
 if failures or errors or (a.hours>=.2 and len(scenes)<10):raise SystemExit(1)
