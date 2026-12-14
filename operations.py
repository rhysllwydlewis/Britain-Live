"""Private operator controls and bounded SQLite telemetry (stdlib only)."""
import os, time, sqlite3, threading, hmac, math
from pathlib import Path
SCENES=('overview','weather','flood','quake','air','sewage','energy','outlook','coastal','traffic')
MAX_CATEGORIES=10
assert len(SCENES)<=MAX_CATEGORIES
LOCK=threading.RLock()
START=time.time()
POLL={}
CONTROL={'scene':None,'until':0,'revision':0,'mode':'adaptive'}
STORAGE_ERROR=False
JOURNAL_LOCK=threading.Lock()
LAST_PRUNE={}

def authorized(header):
    token=os.getenv('OPS_TOKEN','')
    return len(token)>=32 and isinstance(header,str) and hmac.compare_digest(header.encode(),('Bearer '+token).encode())

def control():
    with LOCK:
        return {**CONTROL,'scene':CONTROL['scene'] if CONTROL['until']>time.time() else None}

def set_control(payload):
    if not isinstance(payload,dict):raise ValueError('Expected object')
    scene=payload.get('scene')
    seconds=payload.get('seconds',0)
    if scene is not None and (scene not in SCENES or type(seconds) is not int or not 15<=seconds<=300):raise ValueError('Choose a scene for 15–300 seconds')
    mode=payload.get('mode')
    if mode is not None and mode not in ('adaptive','fixed'):raise ValueError('Invalid rotation mode')
    if 'scene' not in payload and mode is None:raise ValueError('No control change requested')
    with LOCK:
        if 'scene' in payload:CONTROL.update(scene=scene,until=time.time()+seconds if scene else 0)
        if mode is not None:CONTROL['mode']=mode
        CONTROL['revision']+=1
        return control()

def db():
    root=Path(os.getenv('DATA_DIR',os.getenv('RAILWAY_VOLUME_MOUNT_PATH','/tmp/britain-live')))
    root.mkdir(parents=True,exist_ok=True)
    con=sqlite3.connect(root/'operations.sqlite3',timeout=3)
    con.execute('PRAGMA journal_mode=WAL')
    con.execute('PRAGMA synchronous=NORMAL')
    con.execute('CREATE TABLE IF NOT EXISTS polls (ts REAL NOT NULL, feed TEXT NOT NULL, ok INTEGER NOT NULL, ms INTEGER NOT NULL, rows INTEGER, value REAL, partial INTEGER NOT NULL DEFAULT 0)')
    con.execute('CREATE INDEX IF NOT EXISTS polls_ts ON polls(ts)')
    return con

def started(key):
    with LOCK:POLL.setdefault(key,{}).update(inFlight=True,startedAt=time.time())

def scheduled(key,delay):
    with LOCK:POLL.setdefault(key,{}).update(nextAttemptAt=time.time()+delay)

def worker_health():
    with LOCK:
        at=time.time()
        return {'tracked':len(POLL),'slow':[k for k,v in POLL.items() if v.get('inFlight') and at-v.get('startedAt',at)>180],'overdue':[k for k,v in POLL.items() if not v.get('inFlight') and v.get('nextAttemptAt') is not None and at-v['nextAttemptAt']>120]}

def finished(key,ok,ms,rows=None,value=None,partial=False):
    global STORAGE_ERROR
    at=time.time()
    value=value if isinstance(value,(float,int)) and math.isfinite(value) else None
    with LOCK:
        previous=POLL.get(key,{})
        POLL[key]={**previous,'inFlight':False,'lastAttempt':at,'lastSuccess':at if ok else previous.get('lastSuccess'),'elapsedMs':ms,'failures':0 if ok else previous.get('failures',0)+1}
    if os.getenv('NO_POLL')=='1' or os.getenv('DISABLE_CACHE')=='1':return
    with JOURNAL_LOCK:
        try:
            con=db()
            try:
                with con:
                    con.execute('INSERT INTO polls VALUES (?,?,?,?,?,?,?)',(at,key,int(ok),ms,rows,value,int(partial)))
                    root=str(Path(os.getenv('DATA_DIR',os.getenv('RAILWAY_VOLUME_MOUNT_PATH','/tmp/britain-live'))).resolve())
                    if at-LAST_PRUNE.get(root,0)>3600:
                        con.execute('DELETE FROM polls WHERE ts<?',(at-30*86400,))
                        LAST_PRUNE.clear();LAST_PRUNE[root]=at
            finally:con.close()
            STORAGE_ERROR=False
        except (OSError,sqlite3.Error):STORAGE_ERROR=True

def report(snapshot):
    with LOCK:
        now=time.time()
        feeds={k:{'status':v['status'],'count':v.get('count'),'fetchedAt':v.get('fetchedAt'),'coverage':v.get('coverage'),**POLL.get(k,{})} for k,v in snapshot['feeds'].items()}
        history={};journal_ok=not STORAGE_ERROR
        try:
            if os.getenv('NO_POLL')!='1' and os.getenv('DISABLE_CACHE')!='1':
                con=db()
                try:
                    for k,total,success,avg_ms,partial in con.execute('SELECT feed,COUNT(*),SUM(ok),AVG(ms),SUM(partial) FROM polls WHERE ts>? GROUP BY feed',(now-86400,)):
                        history[k]={'attempts':total,'successful':success,'avgMs':round(avg_ms),'partial':partial}
                finally:con.close()
        except (OSError,sqlite3.Error):journal_ok=False
        return {'uptimeSeconds':round(now-START),'revision':os.getenv('RAILWAY_GIT_COMMIT_SHA') or os.getenv('BRITAIN_LIVE_REVISION'),'feeds':feeds,'last24h':history,'workers':worker_health(),'storage':{'path':os.getenv('DATA_DIR',os.getenv('RAILWAY_VOLUME_MOUNT_PATH','/tmp/britain-live')),'persistentMount':bool(os.getenv('RAILWAY_VOLUME_MOUNT_PATH')),'error':not journal_ok,'retentionDays':30},'control':control(),'recentEvents':[{k:e.get(k) for k in ('topic','name','detectedAt','incidentKind','resolvedAt','resolution')} for e in snapshot.get('events',[])][-15:]}
