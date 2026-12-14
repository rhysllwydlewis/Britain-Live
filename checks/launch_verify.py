"""Launch acceptance against an actual running production service. No feed mocking."""
import argparse,json,os,time,urllib.request,urllib.error,gzip,statistics
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_wait import wait_for

parser=argparse.ArgumentParser()
parser.add_argument('--url',default='http://127.0.0.1:8080')
parser.add_argument('--out',default='evidence/live')
parser.add_argument('--seconds',type=int,default=370)
args=parser.parse_args()
origin=args.url.rstrip('/')
out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
report={'url':origin,'mode':'live production server; no fixture data','scenes':[],'errors':[]}
def get(path,encoding='identity'):
    with urllib.request.urlopen(urllib.request.Request(origin+path,headers={'Accept-Encoding':encoding}),timeout=15) as r:
        b=r.read();n=len(b);compressed=r.headers.get('Content-Encoding')=='gzip'
        return json.loads(gzip.decompress(b) if compressed else b),n,compressed
def check():
    deadline=time.monotonic()+150
    energy_keys=('energy_demand','energy_generation','energy_frequency','energy_forecast','energy_price','energy_notices','energy_carbon','energy_mix','energy_regions','powercuts')
    while True:
        try:
            # /health returns the same readiness fields with HTTP 200 even in degraded mode.
            ready,_,_=get('/health')
            report['latest_readiness']=ready
            if ready.get('ready') and all(ready.get('feeds',{}).get(k)=='available' for k in energy_keys) and not ready.get('partialPowercutProviders'):break
        except (OSError,ValueError) as exc:report['readiness_error']=str(exc)[:250]
        if time.monotonic()>deadline:raise RuntimeError('Core and Energy & Power feeds did not all become ready: '+json.dumps(report.get('latest_readiness',{})))
        time.sleep(2)
    live,raw,_=get('/api/live')
    packed,compressed,used=get('/api/live','gzip')
    assert used and compressed<raw, (raw,compressed,used)
    assert set(live['feeds'])==set(packed['feeds'])
    compact,wire,wire_compressed=get('/api/broadcast','gzip')
    totals=compact['feeds']['sewage']['monitorTotals']
    assert totals['monitors']==len(live['feeds']['sewage']['rows'])
    assert totals['active']==len(compact['feeds']['sewage']['rows'])
    assert totals['active']+totals['stopped']+totals['unknown']==totals['monitors']
    assert wire_compressed and wire<compressed,(wire,compressed)
    for key in energy_keys:
        assert key in compact['feeds'],('Energy feed omitted from broadcast payload',key)
        assert compact['feeds'][key]['status']=='available',('Energy feed not ready',key)
        assert compact['feeds'][key]['rows']==live['feeds'][key]['rows'] or compact['feeds'][key]['fetchedAt']!=live['feeds'][key]['fetchedAt'],('Energy payload changed unexpectedly',key)
    if os.getenv('GITHUB_SHA'):assert ready.get('revision')==os.environ['GITHUB_SHA'],('Wrong build revision',ready)
    report['energy_feed_status']={key:compact['feeds'][key]['status'] for key in energy_keys}
    report['powercut_coverage']=compact['feeds']['powercuts'].get('coverage',{})
    assert len(report['powercut_coverage'])==7,report['powercut_coverage']
    assert all(report['powercut_coverage'][n]['status']=='available' for n in ('UK Power Networks','Northern Powergrid')),report['powercut_coverage']
    assert sum(v['customers'] for v in report['powercut_coverage'].values() if v['status']=='available')==sum(x['customers'] for x in compact['feeds']['powercuts']['rows']),report['powercut_coverage']
    report['broadcast_bytes_compressed']=wire
    report['monitor_totals']=totals
    print('Compact OBS payload:',wire,'bytes, exact full-data totals:',totals,flush=True)
    report.update(readiness=ready,bytes_uncompressed=raw,bytes_compressed=compressed,feed_counts={k:len(v.get('rows') or []) for k,v in live['feeds'].items()})
    print('Live feed readiness:',ready,flush=True)
    print('Payload bytes:',raw,'->',compressed,flush=True)
    with sync_playwright() as p:
        exe=os.getenv('CHROMIUM_PATH')
        browser=p.chromium.launch(**({'executable_path':exe} if exe else {}),args=['--no-sandbox','--disable-dev-shm-usage'])
        page=browser.new_page(viewport={'width':1920,'height':1080})
        page.on('pageerror',lambda e:report['errors'].append(str(e)))
        page.goto(origin+'/broadcast',wait_until='load',timeout=60000)
        wait_for(page,'geo.length>0 && darkMap.status==="ready" && active("weather") && active("weather_grid")',timeout=60000)
        wait_for(page,'windTrails.size>20 && cloudHasData',timeout=30000)
        page.wait_for_timeout(1800)
        report['map']=page.evaluate('darkMap.metadata')
        report['radar_loaded']=False
        report['energy_panels']=[]
        deadline=time.monotonic()+min(max(args.seconds,15),600)
        frame_times=[]
        while time.monotonic()<deadline:
            info=page.evaluate("""()=>({scene,energyPanel,changing,focus:!!focus,connectionDown,radar:!!radarFrameLabel,wind:windTrails.size,cloud:cloudHasData,frame:performance.now(),feed:document.getElementById('feedstatus').textContent,overflow:[...document.querySelectorAll('.railpanel,.broadcast-panel')].map(e=>Math.max(0,e.scrollHeight-e.clientHeight,e.scrollWidth-e.clientWidth)),detailFits:document.querySelector('#detail').getBoundingClientRect().bottom<=document.querySelector('#source').getBoundingClientRect().top+2})""")
            if info['radar']:report['radar_loaded']=True
            assert not info['connectionDown'],info
            if not info['changing']:
                assert max(info['overflow'],default=0)<=2,('Broadcast rail clipping',info)
                assert info['detailFits'],('Broadcast detail clipping',info)
            if not info['changing'] and not info['focus'] and info['scene'] not in report['scenes']:
                report['scenes'].append(info['scene'])
                page.screenshot(path=str(out/(info['scene']+'.png')))
                print('Captured natural scene:',info['scene'],flush=True)
            if info['scene']=='energy' and not info['changing'] and not info['focus'] and info['energyPanel'] not in report['energy_panels']:
                report['energy_panels'].append(info['energyPanel'])
                page.screenshot(path=str(out/('energy-'+str(info['energyPanel'])+'.png')))
                print('Captured natural energy panel:',info['energyPanel'],flush=True)
            frame_times.append(info['frame'])
            if len(report['scenes'])==10 and args.seconds<340:break
            page.wait_for_timeout(800)
        # Measure the actual browser animation cadence; no artificial time acceleration.
        fps=page.evaluate("""()=>new Promise(resolve=>{let t=[],start=performance.now();function f(n){t.push(n);if(n-start<3000)requestAnimationFrame(f);else resolve({frames:t.length,elapsed:n-start})}requestAnimationFrame(f)})""")
        report['sample_fps']=round(fps['frames']*1000/fps['elapsed'],1)
        report['final_feed_status']=page.locator('#feedstatus').inner_text()
        report['render_errors']=page.evaluate('renderErrorsTotal')
        assert report['render_errors']==0,report['render_errors']
        browser.close()
        assert not report['errors'],report['errors']
        assert report['sample_fps']>=25,report['sample_fps']
        if args.seconds>=265:
            assert len(report['scenes'])==10,report['scenes']
            assert len(report['energy_panels'])==6,report['energy_panels']
        if ready['feeds'].get('radar')=='available':assert report['radar_loaded'],'No observed radar frame rendered'
    print(json.dumps(report,indent=2),flush=True)

try:check()
finally:(out/'launch-report.json').write_text(json.dumps(report,indent=2)+'\n')
