"""One upstream polling cycle using the production parsers. No credentials or deployment."""
import concurrent.futures as cf
import datetime as dt
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server

def probe(key,fn):
    start=time.monotonic()
    result={"provider":key,"checkedAt":server.now()}
    try:
        response=fn()
        rows=response["rows"] if isinstance(response,dict) else response
        result.update(status="available",rows=len(rows),mapped=sum("lat" in r and "lon" in r for r in rows))
        if key in ("english_levels","scottish_levels","coastal","marine","rainfall_ea"):
            times=sorted(r["time"] for r in rows if r.get("time"))
            result["oldestObservation"]=times[0] if times else None
            result["latestObservation"]=times[-1] if times else None
            result["areaCounts"]={a:sum(r.get("area")==a for r in rows) for a in sorted({r.get("area") for r in rows if r.get("area")})}
        if key=="sewage":
            result["monitorFreshness"]={}
            for name in server.OVERFLOW_PROVIDERS:
                rr=[r for r in rows if r.get("company")==name]
                times=sorted(r["updated"] for r in rr if r.get("updated"))
                result["monitorFreshness"][name]={"rows":len(rr),"known":sum(r.get("status") in (0,1) for r in rr),"newest":times[-1] if times else None}
        if isinstance(response,dict):
            result["coverage"]=response.get("coverage")
            if key in ("sewage","powercuts") and any(x["status"]!="available" for x in result["coverage"].values()):
                result["status"]="partial"
        if key in ("quake_emsc","quake_induced"):
            times=sorted(r["time"] for r in rows if r.get("time"))
            result["latestEvent"]=times[-1] if times else None
            result["authorities"]={a:sum(r.get("authority")==a for r in rows) for a in sorted({r.get("authority") for r in rows if r.get("authority")})}
        if key=="weather":
            result["hourlyForecastRows"]=sum(bool(r.get("forecast")) for r in rows)
            result["dayNightValues"]=sum(x.get("isDay") in (0,1) for r in rows for x in r.get("forecast",[]))
            if not result["dayNightValues"]: result["status"]="partial"
        if key=="weather_grid":
            result["cloudValues"]=sum(r.get("cloud") is not None for r in rows)
            result["windVectors"]=sum(r.get("wind") is not None and r.get("direction") is not None for r in rows)
            if not result["cloudValues"] or not result["windVectors"]:result["status"]="partial"
        if key=="radar":
            frame=rows[-1]
            result["latestFrame"]=frame["time"]
            tile=server.fetch("https://tilecache.rainviewer.com"+frame["path"]+"/512/5/15/10/2/0_0.png")
            result["sampleTilePng"]=tile.startswith(b"\x89PNG\r\n\x1a\n")
            result["sampleTileBytes"]=len(tile)
            if not result["sampleTilePng"]:result["status"]="partial"
    except Exception as e:
        result.update(status="unavailable",error=str(e)[:220])
    result["elapsedSeconds"]=round(time.monotonic()-start,2)
    return result

with cf.ThreadPoolExecutor(max_workers=7) as pool:
    futures=[pool.submit(probe,k,v[0]) for k,v in server.FEEDS.items()]
    results=[f.result() for f in cf.as_completed(futures)]
results.sort(key=lambda x:x["provider"])
report={"checkedAt":server.now(),"mode":"real upstream requests, one production polling cycle; no deployment","results":results}
out=Path(sys.argv[1] if len(sys.argv)>1 else "live-providers.json")
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
print(json.dumps(report,indent=2,ensure_ascii=False),flush=True)
if any(r["status"]!="available" for r in results):sys.exit(1)
