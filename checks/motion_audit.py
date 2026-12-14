"""Inspect the deployed broadcast throughout a natural rotation.
Geometry is sampled on every rendered animation frame; screenshots are sampled
at 1.5-second intervals. No feed, animation-clock or scene-order overrides.
"""
import argparse, json, math, os, time, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
from browser_wait import wait_for

p=argparse.ArgumentParser()
p.add_argument('--url',required=True)
p.add_argument('--out',default='evidence/motion')
p.add_argument('--seconds',type=int,default=370)
p.add_argument('--revision',default=None)
p.add_argument('--allow-degraded',action='store_true',help='Verify presentation during provider failure; NOT data readiness acceptance')
args=p.parse_args()
out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
frames=out/'frames';frames.mkdir(exist_ok=True)
report={'url':args.url,'mode':'deployed real-data broadcast; natural rotation','captures':[],'browser_errors':[],'failed_assets':[]}
def deployed_revision():
    with urllib.request.urlopen(args.url.rstrip('/')+'/health',timeout=10) as response:
        return json.load(response).get('revision')

def await_revision():
    if not args.revision:return
    deadline=time.monotonic()+150
    actual=None
    while time.monotonic()<deadline:
        try:actual=deployed_revision()
        except (OSError,ValueError):pass
        if actual==args.revision:return
        time.sleep(3)
    raise RuntimeError(f'Expected deployment {args.revision}, observed {actual}')

monitor="""() => {
 const audit={frames:0,violations:{},scenes:{},energyPanels:{},maxGapMs:0,last:0,transitions:0,previous:'',zoomFrames:0,radarFrames:0,minOpacity:1};
 const rect=e=>e.getBoundingClientRect(), outside=(r,b,t=2)=>r.left<b.left-t||r.top<b.top-t||r.right>b.right+t||r.bottom>b.bottom+t;
 const intersect=(a,b)=>a.left<b.right-1&&a.right>b.left+1&&a.top<b.bottom-1&&a.bottom>b.top+1;
 function flag(key,t,details){const x=audit.violations[key]||(audit.violations[key]={count:0,first:{time:t,scene,phase:weatherPhase,zoom:cam.z,details}});x.count++;}
 function step(t){
  audit.frames++;if(audit.last)audit.maxGapMs=Math.max(audit.maxGapMs,t-audit.last);audit.last=t;
  const key=scene+(focus?':incident':'');audit.scenes[key]=(audit.scenes[key]||0)+1;
  if(scene==='energy'&&!focus&&!changing)audit.energyPanels[energyPanel]=(audit.energyPanels[energyPanel]||0)+1;
  if(key!==audit.previous){audit.transitions++;audit.previous=key;}
  if(cam.z>1.25)audit.zoomFrames++;
  if(radarFrameLabel)audit.radarFrames++;
  const map=document.querySelector('.map'), footer=document.querySelector('footer'), m=rect(map),f=rect(footer),head=rect(document.querySelector('.mapheading')),legend=rect(document.querySelector('.map-legend'));
  const credit=rect(document.querySelector('.mapcredit')),ticker=rect(document.getElementById('ticker')),right=rect(document.querySelector('.right')),detail=rect(document.getElementById('detail')),source=rect(document.getElementById('source'));
  const sceneEl=document.getElementById('scene'),sceneRect=rect(sceneEl);
  audit.minOpacity=Math.min(audit.minOpacity,Number(getComputedStyle(sceneEl).opacity));
  if(outside(credit,f)||intersect(credit,ticker))flag('footer_credit_collision',t,{credit:credit.toJSON(),footer:f.toJSON()});
  if(outside(head,m)||outside(legend,m)||intersect(head,legend))flag('map_overlay_collision',t,{heading:head.toJSON(),legend:legend.toJSON()});
  if(!changing&&detail.bottom>source.top+2)flag('detail_clips_source',t,{bottom:detail.bottom,source:source.top});
  if(!changing&&sceneEl.scrollHeight>sceneEl.clientHeight+2)flag('detail_scroll_clip',t,{height:sceneEl.clientHeight,scroll:sceneEl.scrollHeight});
  for(const el of document.querySelectorAll('.railpanel,.broadcast-panel')){
   if(el.scrollHeight>el.clientHeight+2||el.scrollWidth>el.clientWidth+2)flag('panel_clipping',t,{title:el.querySelector('h2')?.innerText,height:el.clientHeight,scroll:el.scrollHeight});
  }
  if(typeof frameLabelRects!=='undefined'){
   const blocked=[...reservedLabels,...furnitureReservations(),...markerRects];
   for(let i=0;i<frameLabelRects.length;i++){const q=frameLabelRects[i];if(blocked.some(b=>overlaps(q,b))||frameLabelRects.slice(0,i).some(b=>overlaps(q,b)))flag('map_label_collision',t,{name:q.name});}
  }
  if(Number(getComputedStyle(sceneEl).opacity)<.4)flag('blank_transition',t,{opacity:getComputedStyle(sceneEl).opacity});
  requestAnimationFrame(step);
 }
 window.motionAudit=audit;requestAnimationFrame(step);
}"""
def contact_sheets(captures):
    for i in range(0,len(captures),12):
        chunk=captures[i:i+12]
        sheet=Image.new('RGB',(1440,4*294),(7,17,29));draw=ImageDraw.Draw(sheet)
        for j,c in enumerate(chunk):
            im=Image.open(out/c['path']).convert('RGB');im.thumbnail((480,270))
            x=(j%3)*480;y=(j//3)*294;sheet.paste(im,(x,y))
            draw.text((x+5,y+273),f"{c['seconds']:.1f}s  {c['scene']}  phase {c['phase']}  zoom {c['zoom']:.2f}",fill=(224,235,248))
        sheet.save(out/f'contact-{i//12+1:02d}.jpg',quality=88)

try:
 await_revision()
 report['deployed_revision']=deployed_revision() if args.revision else None
 with sync_playwright() as pw:
    browser=pw.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1920,'height':1080},device_scale_factor=1)
    page.on('pageerror',lambda e:report['browser_errors'].append(str(e)))
    page.on('response',lambda r:report['failed_assets'].append({'url':r.url,'status':r.status}) if r.status>=400 and args.url.rstrip('/') in r.url and '/assets/' in r.url else None)
    page.goto(args.url.rstrip('/')+'/broadcast',wait_until='load',timeout=60000)
    wait_for(page,'typeof darkMap!=="undefined" && darkMap.status==="ready" && geo.length>0 && framesRendered>0'+('' if args.allow_degraded else ' && active("weather")'),timeout=60000)
    report['degraded_mode']=args.allow_degraded
    report['initial_feeds']=page.evaluate('Object.fromEntries(Object.entries(data.feeds).map(([k,v])=>[k,v.status]))')
    report['release']=page.locator('meta[name="britain-live-release"]').get_attribute('content')
    assert report['release']=='2.5-category-themes',report['release']
    # Start as close to the beginning of the natural overview as possible.
    page.evaluate(monitor)
    start=time.monotonic()
    while time.monotonic()-start<args.seconds:
        info=page.evaluate('()=>({scene,phase:weatherPhase,zoom:cam.z,changing,focus:!!focus,radar:!!radarFrameLabel})')
        name=f"frames/{len(report['captures']):03d}-{info['scene']}.jpg"
        page.screenshot(path=str(out/name),type='jpeg',quality=78,timeout=15000)
        report['captures'].append(dict(info,path=name,seconds=round(time.monotonic()-start,2)))
        if len(report['captures'])%10==0:print('Captured',len(report['captures']),info,flush=True)
        page.wait_for_timeout(1250)
    report['audit']=page.evaluate('window.motionAudit')
    report['final_status']=page.locator('#feedstatus').inner_text()
    report['render_errors']=page.evaluate('renderErrorsTotal')
    report['final_feeds']=page.evaluate('Object.fromEntries(Object.entries(data.feeds).map(([k,v])=>[k,v.status]))')
    report['connection_down']=page.evaluate('connectionDown')
    browser.close()
    if args.revision:assert deployed_revision()==args.revision,'Deployment changed during motion audit'
    assert len([k for k in report['audit']['scenes'] if ':' not in k])==10,report['audit']['scenes']
    assert len(report['audit']['energyPanels'])==6,report['audit']['energyPanels']
    if not args.allow_degraded:assert report['audit']['zoomFrames']>0
    assert report['render_errors']==0,report['render_errors']
    assert not report['connection_down']
    assert not report['browser_errors'],report['browser_errors']
    assert not report['failed_assets'],report['failed_assets']
    assert not report['audit']['violations'],report['audit']['violations']
finally:
 contact_sheets(report['captures'])
 (out/'motion-report.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k!='captures'},indent=2),flush=True)
