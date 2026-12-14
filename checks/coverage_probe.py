"""Source-qualification probe: records real HTTP evidence for candidate endpoints.
Reads checks/probe_targets.txt lines: name|url|maxchars. Prints bounded evidence only."""
import json, sys, time, urllib.request, urllib.error, gzip, zlib, ssl
from pathlib import Path
UA='BritainLive/3.6 coverage-qualification (+https://github.com/rhysllwydlewis/Britain-Live)'
targets=[l.split('|') for l in Path(__file__).with_name('probe_targets.txt').read_text().splitlines() if l.strip() and not l.startswith('#')]
for t in targets:
    name,url=t[0],t[1]; limit=int(t[2]) if len(t)>2 and t[2] else 1500
    start=time.monotonic(); rec={'name':name,'url':url}
    try:
        req=urllib.request.Request(url,headers={'User-Agent':UA,'Accept':'*/*','Accept-Encoding':'gzip, deflate'})
        with urllib.request.urlopen(req,timeout=30) as r:
            raw=r.read(8_000_000); enc=r.headers.get('Content-Encoding','')
            if enc=='gzip':raw=gzip.decompress(raw)
            elif enc=='deflate':raw=zlib.decompress(raw)
            rec.update(status=r.status,final=r.geturl(),type=r.headers.get('Content-Type'),bytes=len(raw),lastModified=r.headers.get('Last-Modified'))
            body=raw.decode('utf-8','replace')
    except urllib.error.HTTPError as e:
        rec.update(status=e.code,final=e.geturl() if hasattr(e,'geturl') else None);body=e.read(4000).decode('utf-8','replace')
    except Exception as e:
        rec.update(status='error',error=repr(e)[:300]);body=''
    rec['seconds']=round(time.monotonic()-start,1)
    if body.startswith('{"results":['):
        try:
            d=json.loads(body)['results'];keys=sorted({k for r in d for k in r if 'DATETIME' in k})
            body='rows=%d\n'%len(d)+'\n'.join('%s max=%s min=%s'%(k,max((r.get(k) or '') for r in d),min((r.get(k) for r in d if r.get(k)),default=None)) for k in keys)
        except Exception:pass
    if 'sharing/rest/search' in url and body.startswith('{'):
        try:
            d=json.loads(body);body='total=%s\n'%d.get('total')+'\n'.join('%s | %s | %s | %s | %s'%(r.get('title'),r.get('type'),r.get('owner'),r.get('url'),r.get('id')) for r in d.get('results',[]))
        except Exception:pass
    print('=====',json.dumps(rec));print(body[:limit]);print(flush=True)
