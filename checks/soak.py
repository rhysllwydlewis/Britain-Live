"""Continuous, commit-bound Chromium acceptance. No fixture data or auto-reload masking."""
import argparse,json,time,urllib.request,statistics
from pathlib import Path
from collections import deque
from playwright.sync_api import sync_playwright
from browser_wait import wait_for

p=argparse.ArgumentParser()
p.add_argument('--url',default='https://britain-live-production.up.railway.app')
p.add_argument('--hours',type=float,default=24)
p.add_argument('--revision',default=None)
p.add_argument('--out',default='soak.jsonl')
a=p.parse_args()
if not .01<=a.hours<=72:raise SystemExit('Hours must be between 0.01 and 72')
path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True)
origin=a.url.rstrip('/')
def health():
 with urllib.request.urlopen(origin+'/health',timeout=15) as resp:return json.load(resp)
if a.revision:
 wait=time.monotonic()+180
 while True:
  try:
   if health().get('revision')==a.revision:break
  except (OSError,ValueError):pass
  if time.monotonic()>=wait:raise SystemExit('Expected revision not deployed')
  time.sleep(5)
revision=health().get('revision')
if a.revision and revision!=a.revision:raise SystemExit('Deployment mismatch')
errors=deque(maxlen=20);error_count=0;crashes=0;loads=0;failures=0;samples=0
scenes=set();panels=set();heaps=[];fps_samples=[];max_gap=0;provider_downtime={};reason_counts={}
with sync_playwright() as pw,pw.chromium.launch(args=['--no-sandbox','--enable-precise-memory-info']) as browser,path.open('w') as out:
 page=browser.new_page(viewport={'width':1920,'height':1080})
 def error(e):
  global error_count
  error_count+=1;errors.append(str(e)[:300])
 def crash():
  global crashes
  crashes+=1;errors.append('Browser page crashed')
 def load():
  global loads
  loads+=1
 page.on('pageerror',error);page.on('crash',crash);page.on('load',load)
 page.goto(origin+'/broadcast',wait_until='load',timeout=60000)
 wait_for(page,'typeof scene!=="undefined" && geo.length>0 && framesRendered>0',timeout=90000)
 # One-second lightweight observations, independent of 15-second HTTP checks.
 page.evaluate("""()=>{window.__soak={seen:{},panels:{},maxGap:0,frames:0,last:performance.now(),clipped:0,errors:0};const s=window.__soak;
 const tick=t=>{s.maxGap=Math.max(s.maxGap,t-s.last);s.last=t;s.frames++;requestAnimationFrame(tick);};requestAnimationFrame(tick);
 setInterval(()=>{if(!changing&&!focus){s.seen[scene]=1;if(scene==='energy')s.panels[energyPanel]=1;}
 const el=document.querySelector('#scene'),detail=document.querySelector('#detail'),source=document.querySelector('#source');
 if(el.scrollHeight>el.clientHeight+2||detail.getBoundingClientRect().bottom>source.getBoundingClientRect().top+2||[...document.querySelectorAll('.railpanel,.broadcast-panel')].some(e=>e.scrollHeight>e.clientHeight+2||e.scrollWidth>e.clientWidth+2))s.clipped++;
 if(renderFailures)s.errors++;},1000);}""")
 begin=time.monotonic();deadline=begin+a.hours*3600;previous=None
 while time.monotonic()<deadline:
  sample={'timestamp':time.time(),'errors':list(errors)};reasons=[]
  try:
   sample.update(page.evaluate("""()=>({scene,phase:weatherPhase,energyPanel,connectionDown,frameAge:performance.now()-lastGoodFrame,framesRendered,renderFailures,renderErrorsTotal,heap:performance.memory?.usedJSHeapSize??null,clipping:document.querySelector('#scene').scrollHeight-document.querySelector('#scene').clientHeight,feeds:Object.fromEntries(Object.entries(data.feeds).map(([k,v])=>[k,v.status])),monitor:window.__soak??null})"""))
   h=health();sample['health']=h
   if h.get('revision')!=revision:reasons.append('deployment_changed')
   if loads>1:reasons.append('unexpected_reload')
   if sample['frameAge']>15000:reasons.append('frame_stall')
   if sample['clipping']>2 or sample['monitor'] and sample['monitor']['clipped']>0:reasons.append('clipping')
   if sample['connectionDown']:reasons.append('connection_lost')
   if sample['renderFailures'] or sample['renderErrorsTotal'] or sample['monitor'] and sample['monitor']['errors']:reasons.append('render_failure')
   if sample['monitor'] is None:reasons.append('monitor_lost')
   else:
    scenes.update(sample['monitor']['seen']);panels.update(sample['monitor']['panels']);max_gap=max(max_gap,sample['monitor']['maxGap'])
   for k,v in sample['feeds'].items():
    if v!='available':provider_downtime[k]=provider_downtime.get(k,0)+1
   if isinstance(sample['heap'],int):heaps.append(sample['heap'])
   if previous and sample['framesRendered']>=previous[0]:
    fps=(sample['framesRendered']-previous[0])/max(.001,time.monotonic()-previous[1])
    fps_samples.append(fps);sample['fps']=round(fps,2)
   previous=(sample['framesRendered'],time.monotonic())
  except Exception as e:sample['error']=str(e)[:300];reasons.append('sample_failed')
  if reasons:
   failures+=1
   for reason in reasons:reason_counts[reason]=reason_counts.get(reason,0)+1
   if failures==1:
    try:page.screenshot(path=str(path.with_suffix('.failure.png')),timeout=10000)
    except Exception:pass
  sample['reasons']=reasons;out.write(json.dumps(sample)+'\n');out.flush();samples+=1
  if crashes:break
  page.wait_for_timeout(max(1,min(15000,int((deadline-time.monotonic())*1000))))
 # Heap medians are diagnostic, not an invented leak threshold. Compare warm-up and tail.
 n=max(1,len(heaps)//5);heap_summary={'firstMedian':statistics.median(heaps[:n]),'lastMedian':statistics.median(heaps[-n:]),'max':max(heaps)} if heaps else None
 summary={'revision':revision,'samples':samples,'failures':failures,'reasons':reason_counts,'browserErrors':error_count,'crashes':crashes,'loads':loads,'scenes':sorted(scenes),'energyPanels':sorted(panels),'hoursRequested':a.hours,'secondsObserved':round(time.monotonic()-begin,1),'maxFrameGapMs':round(max_gap,1),'medianFPS':round(statistics.median(fps_samples),2) if fps_samples else None,'heapBytes':heap_summary,'providerUnavailableSamples':provider_downtime}
 print(json.dumps(summary));out.write(json.dumps({'summary':summary})+'\n')
 if failures or error_count or crashes or loads!=1 or (a.hours>=.2 and (len(scenes)<10 or len(panels)<6)):raise SystemExit(1)
