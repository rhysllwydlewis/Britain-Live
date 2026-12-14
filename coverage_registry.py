"""Explicit jurisdiction and provider coverage. No geographic inference from incident counts."""
NATIONS=('England','Wales','Scotland','Northern Ireland')
NI_MODEL_SITES=frozenset(('Belfast','Derry','Armagh','Omagh','Enniskillen','Newry','Ballymena','Coleraine'))
EN_WATER=('Thames Water','Southern Water','Wessex Water','Northumbrian Water','South West Water','United Utilities','Anglian Water','Severn Trent Water','Yorkshire Water')
# UK national tide gauge network (EA flood-monitoring TideGauge inventory, probe 14 Dec 2026).
# Jersey and Port Erin (Isle of Man) are Crown Dependencies and are excluded from UK denominators.
TIDE_GAUGES={'England':('St Marys','Newlyn','Plymouth','Weymouth','Bournemouth','Newhaven','Portsmouth','Dover','Hinkley Point','Ilfracombe','Sheerness','Avonmouth Portbury','Harwich','Lowestoft','Washpile','Cromer','Liverpool','Immingham','Heysham','Whitby','Workington','North Shields'),
 'Wales':('Newport','Mumbles','Milford Haven','Fishguard','Barmouth','Holyhead','Llandudno'),
 'Scotland':('Portpatrick','Millport','Leith','Tobermory','Aberdeen','Ullapool','Stornoway','Wick','Kinlochbervie','Lerwick'),
 'Northern Ireland':('Bangor','Portrush')}
POWER=(('UK Power Networks','Northern Powergrid','National Grid Electricity Distribution','SSEN','SP Energy Networks','Electricity North West'),('National Grid Electricity Distribution','SP Energy Networks'),('SSEN','SP Energy Networks'),('NIE Networks',))
def build(feeds):
    def cell(keys=(),scope='partial',note='',providers=(),group=None):
        if not keys:return {'state':'not_configured','note':note,'sources':[]}
        known=[k for k in keys if k in feeds]
        if not known:return {'state':'not_configured','note':note,'sources':list(keys)}
        online=[k for k in known if feeds[k].get('status')=='available']
        if group:
            reported=feeds.get(group,{}).get('coverage') or {}
            current=[p for p in providers if group in online and reported.get(p,{}).get('status')=='available']
            configured=[p for p in providers if reported.get(p,{}).get('status') not in (None,'not_configured')]
            if not current:state='unavailable' if configured else 'not_configured'
            else:state='partial'
            return {'state':state,'note':note,'sources':list(keys),'reportingProviders':current,'expectedProviders':list(providers)}
        return {'state':('unavailable' if not online else scope if len(online)==len(keys) else 'partial'),'note':note,'sources':list(keys)}
    def same(key,scope,note):return [cell((key,),scope,note) for _ in NATIONS]
    gap=lambda note:cell(note=note)
    result=[]
    def add(id,label,cells):result.append({'id':id,'label':label,'cells':dict(zip(NATIONS,cells))})
    def ni_model(key, fallback=None):
        feed=feeds.get(key,{})
        expected=sorted(NI_MODEL_SITES)
        reporting=sorted({r.get('name') for r in (feed.get('rows') or []) if r.get('name') in NI_MODEL_SITES}) if feed.get('status')=='available' else []
        source=key
        note='NI sampled model locations; not observed stations'
        if not reporting and fallback:
            f=feeds.get(fallback,{})
            reporting=sorted({r.get('name') for r in (f.get('rows') or []) if r.get('name') in NI_MODEL_SITES}) if f.get('status')=='available' else []
            if reporting:source=fallback;note='Limited independent NI model fallback; not observed'
        v=cell((source,),'partial',note)
        if not reporting and v['state']=='partial':v['state']='unavailable'
        v.update(expectedSites=expected,reportingSites=reporting,note=note+' · '+str(len(reporting))+' / '+str(len(expected))+' reporting')
        return v
    add('weather','Weather model',same('weather','partial','Sampled model locations; not observations') if feeds.get('weather',{}).get('status')=='available' else [cell(('weather_met',),'partial','MET Norway capital-city model sample only; primary unavailable') if any(r.get('name')==capital for r in (feeds.get('weather_met',{}).get('rows') or [])) and feeds.get('weather_met',{}).get('status')=='available' else cell(('weather',),'partial','Primary model unavailable') for capital in ('London','Cardiff','Edinburgh','Belfast')])
    result[-1]['cells']['Northern Ireland']=ni_model('weather','weather_met')
    add('warnings','Weather warnings',same('weather_warnings','reporting','Met Office NSWWS; empty layer means no warnings in force') if 'weather_warnings' in feeds else [gap('Official NSWWS not configured') for _ in NATIONS])
    add('flood','Flood warnings',[cell(('flood',),'reporting','EA warning service; not every watercourse'),cell(('flood_nrw',),'reporting','NRW published Welsh warnings; separate from EA'),gap('SEPA Floodline API: provider approval required (owner action)'),{'state':'not_applicable','note':'No public flood-warning service in Northern Ireland (DfI Flood Incident Line); Met Office weather warnings apply','sources':[]}])
    add('gauges','River levels',[cell(('english_levels',),'partial','EA inland stage gauges; not flood warnings'),cell(('observations_nrw',),'partial','NRW observed station data; not flood warnings'),cell(('scottish_levels',),'partial','SEPA stage observations; not flood warnings'),gap('DfI gauges not configured')])
    add('quake','Earthquakes',same('quake','reporting','BGS reporting area; detection limits apply'))
    add('air','Air quality',same('air','partial','Modelled European AQI; no measured network'))
    result[-1]['cells']['Northern Ireland']=ni_model('air')
    add('sewage','Storm overflows',[cell(('sewage',),note='English sewerage groups; service boundaries cross borders',providers=EN_WATER,group='sewage'),cell(('sewage',),note='Dwr Cymru; Hafren Dyfrdwy missing',providers=('Welsh Water',),group='sewage'),cell(('sewage',),note='Scottish Water monitored assets',providers=('Scottish Water',),group='sewage'),gap('NI Water live feed not configured')])
    add('grid','Grid data',[cell(('energy_demand','energy_generation','energy_frequency','energy_carbon'),'reporting','GB system, not local generation') for _ in range(3)]+[cell(('energy_ni_demand','energy_ni_generation','energy_ni_wind'),'partial','SONI NI demand, generation and wind; not GB totals; NI frequency/carbon not published as NI-only series')])
    add('powercuts','Power cuts',[cell(('powercuts',),note='Operator coverage; not all customers or incidents',providers=p,group='powercuts') for p in POWER])
    add('outlook','Daily outlook',same('weather','partial','Modelled selected sites'))
    result[-1]['cells']['Northern Ireland']=ni_model('weather')
    def coast(nation):
        expected=sorted(TIDE_GAUGES[nation]);f=feeds.get('coastal',{})
        reporting=sorted({r.get('name') for r in (f.get('rows') or []) if r.get('name') in TIDE_GAUGES[nation]}) if f.get('status')=='available' else []
        v=cell(('coastal','marine'),'partial','UK national tide gauge network (measured) plus offshore wave model')
        if 'coastal' not in feeds:return cell(('marine',),'partial','Offshore wave model samples; tide gauges not configured')
        if not reporting and feeds.get('marine',{}).get('status')!='available':v['state']='unavailable'
        v.update(expectedSites=expected,reportingSites=reporting,note=v['note']+' · '+str(len(reporting))+' / '+str(len(expected))+' gauges reporting'+(' · no network gauge in Orkney' if nation=='Scotland' else ''))
        return v
    add('coast','Coastal/marine',[coast(n) for n in NATIONS])
    add('traffic','Road traffic',[cell(('traffic_london',),'partial','London only; no England-wide official source'),cell(('traffic',),'partial','Wales strategic roads only'),cell(('traffic_scotland_works',),'partial','Daily registered road activities; no live incident feed') if 'traffic_scotland_works' in feeds else gap('No Scottish official live source'),cell(('traffic_ni','traffic_ni_works') if 'traffic_ni_works' in feeds else ('traffic_ni',),'partial','TrafficWatchNI published incidents and registered roadworks; no congestion feed')])
    return {'nations':list(NATIONS),'subjects':result,'definition':'Reporting means a configured service responded, not comprehensive coverage. Partial includes sampled/modelled data and restricted service areas. No feed is not zero incidents. No service = the nation has no equivalent official service.'}
