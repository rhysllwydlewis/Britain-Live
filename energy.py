"""Official energy feeds. Independent polling and timestamp validation; GB, not UK totals."""
import datetime as dt
import csv, io
from reconciliation import reconcile
from concurrent.futures import ThreadPoolExecutor
import urllib.parse as u

ELEXON='https://data.elexon.co.uk/bmrs/api/v1'
CI='https://api.carbonintensity.org.uk'
UKPN='https://ukpowernetworks.opendatasoft.com/api/explore/v2.1/catalog/datasets/ukpn-national-energy-outage'
NPG='https://northernpowergrid.opendatasoft.com/api/explore/v2.1/catalog/datasets/live-power-cuts-data'
OPERATORS=('UK Power Networks','Northern Powergrid','National Grid Electricity Distribution','SSEN','SP Energy Networks','Electricity North West','NIE Networks')
NGED='https://connecteddata.nationalgrid.co.uk/api/3/action/'
NGED_RESOURCE='292f788f-4339-455b-8cc0-153e14509d4d'
NGED_DETAIL_RESOURCE='a1365982-4e05-463c-8304-8323a2ba0ccd'
NGED_DOWNLOAD='https://connecteddata.nationalgrid.co.uk/dataset/d6672e1e-c684-4cea-bb78-c7e5248b62a2/resource/'
NGED_CSV=NGED_DOWNLOAD+NGED_RESOURCE+'/download/power_outage_ext.csv'
NGED_DETAIL_CSV=NGED_DOWNLOAD+NGED_DETAIL_RESOURCE+'/download/live_detailed_power_cuts.csv'
SSEN='https://external.distribution.prd.ssen.co.uk/opendataportal-prd/v4/api/getallfaults'
OUTAGE_SOURCES=((OPERATORS[0],UKPN),(OPERATORS[1],NPG),(OPERATORS[2],NGED),(OPERATORS[3],SSEN))
FUELS={'BIOMASS','CCGT','COAL','INTELEC','INTEW','INTFR','INTGRNL','INTIFA2','INTIRL','INTNED','INTNEM','INTNSL','INTVKL','NPSHYD','NUCLEAR','OCGT','OIL','OTHER','PS','WIND'}
REGIONS={1:(57.4,-4.5),2:(55.8,-3.7),3:(54.0,-2.7),4:(55.0,-1.7),5:(53.8,-1.1),6:(53.1,-3.4),7:(51.7,-3.6),8:(52.6,-2.0),9:(52.8,-.8),10:(52.4,1.0),11:(50.7,-3.6),12:(51.3,-1.8),13:(51.5,-.13),14:(51.2,.7)}
UTC=dt.timezone.utc

# Source observation ages are independent of the successful HTTP fetch time.
SOURCE_MAX_AGE={'energy_demand':120,'energy_generation':30,'energy_frequency':10,
                'energy_price':180,'energy_carbon':120,'energy_mix':120,'energy_regions':120}
OUTAGE_MAX_AGE=90

def source_fresh(t,minutes,at=None):
    if not t:return False
    try:
        age=((at or dt.datetime.now(UTC))-dt.datetime.fromisoformat(t)).total_seconds()
        return -120<=age<=minutes*60
    except (TypeError,ValueError,OverflowError):return False

def window(minutes):
    end=dt.datetime.now(UTC)
    return {'from':(end-dt.timedelta(minutes=minutes)).isoformat(),'to':end.isoformat()}

def create_feeds(js,iso,num,txt,point,fetch=None):
    def request(base,path='',params=None):
        return js(base+path+('?' + u.urlencode(params) if params else ''))
    def records(raw):
        v=raw.get('data') if isinstance(raw,dict) else raw
        if not isinstance(v,list):raise ValueError('Expected data array')
        return v
    def fresh(t,minutes):
        return source_fresh(t,minutes)
    def series(raw,field,stamp='startTime',maxage=120,limit=96,scale=1):
        by={}
        for r in records(raw):
            t=iso(r.get(stamp));v=num(r.get(field))
            if t and v is not None and fresh(t,maxage):by[t]={'id':t,'time':t,'value':v/scale}
        if not by:raise ValueError('No current readings')
        return sorted(by.values(),key=lambda x:x['time'])[-limit:]
    def demand():
        r=records(request(ELEXON,'/demand/outturn',window(1440)))
        by={}
        for x in r:
            t=iso(x.get('startTime')); pub=iso(x.get('publishTime'));v=num(x.get('initialDemandOutturn'))
            if t and pub and v is not None and v>=0 and fresh(t,1500) and (t not in by or pub>by[t]['published']):
                by[t]={'id':t,'time':t,'published':pub,'value':v/1000}
        out=sorted(by.values(),key=lambda x:x['time'])[-48:]
        if not out or not fresh(out[-1]['time'],120):raise ValueError('Demand outturn overdue')
        return out
    def generation():
        w=window(25);r=records(request(ELEXON,'/datasets/FUELINST/stream',{'publishDateTimeFrom':w['from'],'publishDateTimeTo':w['to']}))
        groups={}
        for x in r:
            t=iso(x.get('startTime'));pub=iso(x.get('publishTime'));f=txt(x.get('fuelType'));v=num(x.get('generation'))
            if fresh(t,30) and pub and f and v is not None:groups.setdefault((t,pub),{})[f]=v
        complete=[(k,v) for k,v in groups.items() if FUELS<=set(v)]
        if not complete:raise ValueError('No complete FUELINST interval')
        (t,pub),v=max(complete,key=lambda x:x[0])
        return [{'id':f,'name':f,'time':t,'published':pub,'mw':mw} for f,mw in sorted(v.items())]
    def frequency():
        out=series(request(ELEXON,'/system/frequency',window(35)),'frequency','measurementTime',40,140)
        if not fresh(out[-1]['time'],10):raise ValueError('Frequency measurements overdue')
        return out
    def forecast():
        by={}
        for x in records(request(ELEXON,'/forecast/demand/day-ahead')):
            t=iso(x.get('startTime'));pub=iso(x.get('publishTime'));v=num(x.get('nationalDemand'))
            if x.get('boundary') not in ('N',None) or not t or not fresh(pub,1440) or v is None or v<0:continue
            age=(dt.datetime.fromisoformat(t)-dt.datetime.now(UTC)).total_seconds()
            if 0<=age<=43200 and (t not in by or pub>by[t]['published']):by[t]={'id':t,'time':t,'published':pub,'value':v/1000}
        if not by:raise ValueError('No current demand forecast')
        return sorted(by.values(),key=lambda x:x['time'])
    def price():
        by={}
        for x in records(request(ELEXON,'/balancing/pricing/market-index',window(1500))):
            t=iso(x.get('startTime'));v=num(x.get('price'));vol=num(x.get('volume'))
            if x.get('dataProvider')=='APXMIDP' and fresh(t,1500) and v is not None and vol is not None and vol>0:
                by[t]={'id':t,'time':t,'value':v,'volume':vol,'provider':'APXMIDP'}
        out=sorted(by.values(),key=lambda x:x['time'])[-48:]
        if not out or not fresh(out[-1]['time'],180):raise ValueError('Market index price overdue')
        return out
    def notices():
        out=[]
        for x in records(request(ELEXON,'/system/warnings',window(1440))):
            t=iso(x.get('publishTime'));title=txt(x.get('warningType'));body=txt(x.get('warningText'))
            if fresh(t,1440) and title and body:out.append({'id':t+':'+title,'time':t,'name':title,'detail':body[:450]})
        return sorted(out,key=lambda x:x['time'],reverse=True)[:15]
    def carbon():
        out=[]
        for x in records(request(CI,'/intensity')):
            t=iso(x.get('from'));i=x.get('intensity') or {};actual=num(i.get('actual'));v=actual if actual is not None else num(i.get('forecast'))
            if fresh(t,120) and v is not None and v>=0:out.append({'id':t,'time':t,'value':v,'kind':'actual' if actual is not None else 'forecast','index':txt(i.get('index'))})
        if not out:raise ValueError('Carbon intensity overdue')
        return sorted(out,key=lambda x:x['time'])
    def mix():
        raw=request(CI,'/generation').get('data') or {};t=iso(raw.get('from'));items=raw.get('generationmix')
        if not fresh(t,120) or not isinstance(items,list):raise ValueError('Generation mix unavailable')
        out=[{'id':txt(x.get('fuel')),'name':txt(x.get('fuel')),'time':t,'value':num(x.get('perc'))} for x in items]
        if any(x['value'] is None or x['value']<0 for x in out) or len({x['id'] for x in out})!=len(out) or not {'wind','solar','hydro','biomass','gas','nuclear','imports'}<=set(x['id'] for x in out) or abs(sum(x['value'] for x in out)-100)>2:raise ValueError('Incomplete mix')
        return out
    def regions():
        intervals={}
        for x in records(request(CI,'/regional')):
            t=iso(x.get('from'))
            if not fresh(t,120):continue
            group=intervals.setdefault(t,{})
            for r in x.get('regions',[]):
                i=r.get('regionid');v=num((r.get('intensity') or {}).get('forecast'))
                if i in REGIONS and v is not None and v>=0:group[i]={'id':str(i),'name':txt(r.get('shortname')),'time':t,'value':v,'index':txt(r['intensity'].get('index')),'lat':REGIONS[i][0],'lon':REGIONS[i][1]}
        complete=[(t,g) for t,g in intervals.items() if set(g)==set(REGIONS)]
        if not complete:raise ValueError('Incomplete regional carbon interval')
        return list(max(complete,key=lambda x:x[0])[1].values())
    def ods(base):
        metadata=request(base).get('metas',{}).get('default',{})
        stamp=iso(metadata.get('data_processed') or metadata.get('modified'))
        if not fresh(stamp,OUTAGE_MAX_AGE):raise ValueError('Outage dataset overdue')
        result=[];offset=0;expected=None
        while True:
            raw=request(base,'/records',{'limit':100,'offset':offset});items=raw.get('results');total=raw.get('total_count')
            if not isinstance(items,list) or type(total) is not int or not 0<=total<=5000:raise ValueError('Unexpected outage pagination')
            if expected is None:expected=total
            if total!=expected or len(result)+len(items)>expected:raise ValueError('Outage dataset changed during pagination')
            result.extend(items)
            if len(result)==expected:break
            if not items:raise ValueError('Incomplete outage data')
            offset+=len(items)
        return result,stamp
    def normalize_outages(name,raw,stamp):
        # Resolve the latest state before excluding restored/zero-customer reports.
        # Otherwise an older active row can resurrect a restored incident.
        groups={};recognised=0;now=dt.datetime.now(UTC)
        for x in raw:
            if not isinstance(x,dict):continue
            if name=='UK Power Networks':
                i=txt(x.get('fault_id'));n=num(x.get('confirmed_off'));status=txt(x.get('status')).lower()
                closed=bool(x.get('date_of_restoration')) or status in ('complete','completed','resolved','restored','cancelled')
                t=iso(x.get('outage_start_date'));updated=iso(x.get('as_at_date'));area=txt(x.get('licence_area'));p=x.get('geo_point_2d') or {};etr=iso(x.get('etr'))
                if closed:
                    restored=iso(x.get('date_of_restoration'))
                    updated=max((v for v in (updated,restored) if v),default=stamp)
            else:
                i=txt(x.get('incidentid') or x.get('reference'));n=num(x.get('totalconfirmedpowercut'));status=num(x.get('incidentstatus'))
                if status is None:continue
                closed=not 2<=status<=7
                t=iso(x.get('loggedtime'));updated=stamp;area=txt(x.get('area'));p={'lat':x.get('lat'),'lon':x.get('lng')};etr=iso(x.get('estimatedtimetillresolution'))
            if not i or (name=='UK Power Networks' and not status and n is None):continue
            recognised+=1
            # Zero confirmed customers and explicit restoration supersede active rows.
            # Missing counts do not certify zero customers; retain a known/unknown state.
            off=not closed and n is not None and n>0
            rank=(updated or '',2 if closed or n==0 else 1 if off else 0,n if off else 0)
            old=groups.get(i)
            if old is not None and rank<=old[0]:continue
            item=None;resolution=None
            # Only explicit UKPN restoration timestamps certify restoration.
            if name=='UK Power Networks' and closed and status!='cancelled':
                restored=iso(x.get('date_of_restoration'))
                if t and restored and restored>=t and fresh(restored,120):resolution={'id':name+':'+i,'time':t,'company':name,'resolvedAt':restored,'resolution':'Supply restored'}
            if off:
                if not t or not updated or n!=int(n):raise ValueError('Malformed active outage')
                if dt.datetime.fromisoformat(t)<=now+dt.timedelta(seconds=120):
                    coord=point(p.get('lat'),p.get('lon')) if isinstance(p,dict) else {}
                    item={'id':name+':'+i,'name':area or name,'company':name,'customers':int(n),'time':t,'updated':updated,'etr':etr,'detail':name}
                    if coord:item.update(lat=round(coord['lat'],2),lon=round(coord['lon'],2))
            groups[i]=(rank,item,resolution)
        if raw and not recognised:raise ValueError('Unrecognised outage response schema')
        out=[item for _,item,_ in groups.values() if item is not None]
        resolutions=[record for _,_,record in groups.values() if record is not None]
        if any(not fresh(x['updated'],OUTAGE_MAX_AGE) for x in out):
            raise ValueError('Active outage records overdue')
        return out,resolutions
    def nged_outages():
        # Metadata is useful diagnostics, but must not take both independent
        # CSV downloads offline when the CKAN metadata API fails.
        stamps={}
        try:
            meta=request(NGED,'package_show',{'id':'live-power-cuts'})
            if meta.get('success') is True:
                resources=(meta.get('result') or {}).get('resources') or []
                stamps={x.get('id'):iso(x.get('last_modified')) for x in resources}
        except Exception:pass
        def load_json(resource):
            raw=[];expected=None;offset=0
            while True:
                payload=request(NGED,'datastore_search',{'resource_id':resource,'limit':100,'offset':offset})
                if payload.get('success') is not True:raise ValueError('NGED datastore unavailable')
                page=payload.get('result') or {};items=page.get('records');total=page.get('total')
                if not isinstance(items,list) or type(total) is not int or not 0<=total<=5000 or page.get('total_was_estimated') is True:raise ValueError('NGED invalid pagination')
                if expected is None:expected=total
                if total!=expected or len(raw)+len(items)>expected:raise ValueError('NGED changed during pagination')
                raw.extend(items)
                if len(raw)==expected:break
                if not items:raise ValueError('NGED incomplete data')
                offset+=len(items)
            return raw
        def load_csv(url,detailed):
            raw=fetch(url)
            if not isinstance(raw,bytes):raise ValueError('Expected CSV bytes')
            reader=csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
            needed=({'upload_date','fault_id','confirmed_off','status','date_of_reported_fault','licence_area','planned'} if detailed else {'Upload Date','Incident ID','Confirmed Off','Status','Start Time','Region','Planned'})
            if not needed.issubset(reader.fieldnames or []):raise ValueError('NGED unexpected CSV schema')
            rows=list(reader)
            if len(rows)>5000 or any(None in x or any(v is None for v in x.values()) for x in rows):raise ValueError('NGED invalid CSV record')
            return rows
        def normalize(raw,detailed,stamp):
            # Upload date is the snapshot observation timestamp, not the fault's start.
            # No published row timestamp means no evidence that an empty datastore is current.
            if not raw:raise ValueError('Empty NGED snapshot has no content timestamp')
            out={};at=dt.datetime.now(UTC)
            for x in raw:
                if not isinstance(x,dict):raise ValueError('NGED malformed row')
                i=txt(x.get('fault_id' if detailed else 'Incident ID'))
                t=iso(x.get('date_of_reported_fault' if detailed else 'Start Time'))
                updated=iso(x.get('upload_date' if detailed else 'Upload Date'))
                n=num(x.get('confirmed_off' if detailed else 'Confirmed Off'))
                status=txt(x.get('status' if detailed else 'Status')).lower()
                planned=txt(x.get('planned' if detailed else 'Planned')).lower()
                if not i or not t or not fresh(updated,OUTAGE_MAX_AGE) or n is None or n<0 or n!=int(n) or status not in ('in progress','awaiting','emergency','complete','completed','restored','closed','cancelled') or planned not in ('','true','false'):raise ValueError('NGED invalid or overdue incident')
                if i in out:raise ValueError('NGED duplicate incident identity')
                is_planned=planned=='true'
                state='inactive' if status in ('complete','completed','restored','closed','cancelled') else 'active' if n>0 else 'no_confirmed'
                if dt.datetime.fromisoformat(t)>at+dt.timedelta(seconds=120):state='inactive'
                if is_planned and detailed:
                    a=iso(x.get('planned_outage_start_date'));b=iso(x.get('planned_outage_end_date'))
                    if not a or not b or not a<=at.isoformat()<=b:state='inactive'
                coord=point(x.get('location_latitude' if detailed else 'Location Latitude'),x.get('location_longitude' if detailed else 'Location Longitude'))
                row={'id':'NGED:'+i,'name':txt(x.get('licence_area' if detailed else 'Region')) or OPERATORS[2],'company':OPERATORS[2],'customers':int(n),'time':t,'updated':updated,'etr':iso(x.get('etr' if detailed else 'ETR')),'detail':'NGED planned outage' if is_planned else 'NGED confirmed off supply','countBasis':'confirmed','state':state,'planned':is_planned}
                if coord:row.update(lat=round(coord['lat'],2),lon=round(coord['lon'],2))
                out[i]=row
            return list(out.values())
        def source(label,resource,detailed,url=None):
            try:
                stamp=stamps.get(resource)
                if not url and not fresh(stamp,OUTAGE_MAX_AGE):raise ValueError('NGED JSON dataset metadata overdue')
                raw=load_csv(url,detailed) if url else load_json(resource)
                rows=normalize(raw,detailed,stamp)
                return label,rows,{'status':'available','records':len(rows),'updated':max(r['updated'] for r in rows),'metadataUpdated':stamp}
            except Exception as exc:
                return label,None,{'status':'unavailable','reason':str(exc)[:120]}
        specs=[('standard JSON',NGED_RESOURCE,False,None),('detailed JSON',NGED_DETAIL_RESOURCE,True,None)]
        if fetch is not None:specs.extend([('standard CSV',NGED_RESOURCE,False,NGED_CSV),('detailed CSV',NGED_DETAIL_RESOURCE,True,NGED_DETAIL_CSV)])
        available={};evidence={}
        with ThreadPoolExecutor(max_workers=len(specs)) as pool:
            for label,rows,info in pool.map(lambda args:source(*args),specs):
                evidence[label]=info
                if rows is not None:available[label]=rows
        if not available:raise ValueError('No current NGED source snapshots: '+str(evidence)[:300])
        merged,withheld=reconcile(available)
        # Keep source-level conflicts visible. Never sum customer counts across sources.
        active=[r for r in merged if r['state']=='active']
        stamp=max(r['updated'] for r in evidence.values() if r['status']=='available')
        stats={'sources':evidence,'availableSources':len(available),'matched':sum(r['sourceEvidence']['status']=='matched' for r in active),'singleSource':sum(r['sourceEvidence']['status']=='single_source' for r in active),'conflicting':sum(r['sourceEvidence']['status']=='conflicting' for r in active),'withheld':len(withheld),'withheldRecords':withheld,'planned':sum(r['planned'] for r in active),'publisher':'NGED','independentPublishers':1}
        return active,[],stamp,stats
    def ssen_outages():
        payload=request(SSEN)
        stamp=iso(payload.get('timestampUtc'));items=payload.get('faults')
        if not fresh(stamp,OUTAGE_MAX_AGE) or not isinstance(items,list) or len(items)>5000:raise ValueError('SSEN fault feed overdue or invalid')
        out={}; withheld=[]; seen=set()
        for x in items:
            i=txt(x.get('reference'));kind=txt(x.get('type'));status=txt(x.get('jobStatus'));n=num(x.get('customerCount'))
            if not i or not kind or n is None or n<0 or n!=int(n):raise ValueError('SSEN invalid fault record')
            if i in seen:raise ValueError('SSEN duplicate fault identity')
            seen.add(i)
            # The published API includes future planned entries. Only report
            # positive-count HV/LV faults with observed active job states.
            if kind=='PSI' or n==0:continue
            # IN was observed on a current positive-count LV record in the live PowerTrack response (14 Dec 2026). Counts remain provider-reported, not confirmed off supply.
            if kind not in ('HV','LV') or status not in ('A','I','IN','OR'):
                # Unknown/possibly restored states cannot be assumed active, but
                # must not take the whole reporting network offline.
                withheld.append({'id':'SSEN:'+i,'state':status,'type':kind,'reportedCustomers':int(n)})
                continue
            t=iso(x.get('loggedAtUtc'));loc=x.get('location') or {}
            if not t:raise ValueError('SSEN fault timestamp missing')
            if dt.datetime.fromisoformat(t)>dt.datetime.now(UTC)+dt.timedelta(seconds=120):continue
            coord=point(loc.get('latitude'),loc.get('longitude'))
            row={'id':'SSEN:'+i,'name':txt(x.get('title')) or 'SSEN area','company':'SSEN','customers':int(n),'time':t,'updated':stamp,'etr':iso(x.get('estimatedRestorationTimeUtc')),'detail':'SSEN reported affected customers · HV/LV faults','countBasis':'reported'}
            if coord:row.update(lat=round(coord['lat'],2),lon=round(coord['lon'],2))
            if i in out:raise ValueError('SSEN duplicate fault identity')
            out[i]=row
        if withheld and not out:raise ValueError('SSEN no interpretable positive-count fault states')
        return list(out.values()),[],stamp,{'withheld':len(withheld),'withheldRecords':withheld}
    def outages():
        def provider(name,base):
            try:
                reconciliation=None; quality=None
                if name==OPERATORS[2]:rr,resolutions,stamp,reconciliation=nged_outages()
                elif name=='SSEN':rr,resolutions,stamp,quality=ssen_outages()
                else:raw,stamp=ods(base);rr,resolutions=normalize_outages(name,raw,stamp)
                return name,rr,resolutions,{'status':'available','customers':sum(x['customers'] for x in rr),'incidents':len(rr),'updated':stamp,'countBasis':'reported' if name=='SSEN' else 'confirmed',**({'reconciliation':reconciliation} if reconciliation is not None else {}),**({'quality':quality,'partial':bool(quality['withheld'])} if quality is not None else {})}
            except Exception as exc:
                print(name,'power-cut feed:',str(exc)[:160],flush=True)
                return name,[],[],{'status':'unavailable','customers':None,'incidents':None}
        out=[];coverage={name:{'status':'not_configured','customers':None,'incidents':None} for name in OPERATORS};resolutions=[]
        with ThreadPoolExecutor(max_workers=len(OUTAGE_SOURCES)) as pool:
            results=pool.map(provider,*zip(*OUTAGE_SOURCES))
            for name,rr,closed,info in results:out.extend(rr);resolutions.extend(closed);coverage[name]=info
        if not any(x['status']=='available' for x in coverage.values()):raise ValueError('No outage operators reporting')
        return {'rows':sorted(out,key=lambda x:(-x['customers'],x['id'])),'coverage':coverage,'resolutions':resolutions}
    elex='Contains BMRS data © Elexon Limited copyright and database right '+str(dt.datetime.now(UTC).year)
    ci='Carbon Intensity API (NESO and partners) · CC BY 4.0'
    return {'energy_demand':(demand,300,1200,elex),'energy_generation':(generation,300,900,elex),'energy_frequency':(frequency,60,300,elex),'energy_forecast':(forecast,900,3600,elex),'energy_price':(price,600,1800,elex),'energy_notices':(notices,300,900,elex),'energy_carbon':(carbon,600,1800,ci),'energy_mix':(mix,600,1800,ci),'energy_regions':(regions,600,1800,ci),'powercuts':(outages,300,900,'UK Power Networks · CC BY 4.0; Northern Powergrid · Open Data Licence v1.0; SSEN Distribution · CC BY 4.0; National Grid Electricity Distribution · Connected Data Portal')}
