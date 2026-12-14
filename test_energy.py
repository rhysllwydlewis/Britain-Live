import unittest, server, energy
class EnergyTests(unittest.TestCase):
 def test_outage_dedup_and_partial(self):
  stamp=server.now()
  uk={'fault_id':'a','confirmed_off':120,'status':'Ongoing','outage_start_date':stamp,'as_at_date':stamp,'licence_area':'London','geo_point_2d':{'lat':51.5,'lon':-.1}}
  np={'incidentid':'b','totalconfirmedpowercut':25,'incidentstatus':5,'loggedtime':stamp,'area':'Yorkshire','lat':53.8,'lng':-1.1}
  def js(url):
   if '/records' in url:
    return {'total_count':3 if 'ukpower' in url else 2,'results':[uk,uk,{**uk,'fault_id':'closed','status':'Complete'}] if 'ukpower' in url else [np,np]}
   return {'metas':{'default':{'data_processed':stamp}}}
  out=energy.create_feeds(js,server.iso,server.num,server.txt,server.point)['powercuts'][0]()
  self.assertEqual(len(out['rows']),2);self.assertEqual(sum(r['customers'] for r in out['rows']),145)
 def test_zero_confirmed_is_not_missing(self):
  def js(url):return {'total_count':0,'results':[]} if '/records' in url else {'metas':{'default':{'data_processed':server.now()}}}
  out=energy.create_feeds(js,server.iso,server.num,server.txt,server.point)['powercuts'][0]()
  self.assertEqual(out['rows'],[]);self.assertTrue(all(out['coverage'][n]['status']=='available' for n in energy.OPERATORS[:2]))
 def test_generation_complete_interval(self):
  stamp=server.now()
  raw=[{'startTime':stamp,'publishTime':stamp,'fuelType':f,'generation':-100 if f=='INTFR' else 200} for f in energy.FUELS]
  fn=energy.create_feeds(lambda _:raw,server.iso,server.num,server.txt,server.point)['energy_generation'][0]
  self.assertEqual(next(x for x in fn() if x['id']=='INTFR')['mw'],-100)
  raw.pop()
  with self.assertRaises(ValueError):fn()
 def test_price_ignores_zero_volume(self):
  stamp=server.now()
  raw={'data':[{'startTime':stamp,'dataProvider':'N2EXMIDP','price':0,'volume':0},{'startTime':stamp,'dataProvider':'APXMIDP','price':-5,'volume':1}]}
  fn=energy.create_feeds(lambda _:raw,server.iso,server.num,server.txt,server.point)['energy_price'][0]
  self.assertEqual(fn()[0]['value'],-5)
 def test_carbon_forecast_not_actual(self):
  raw={'data':[{'from':server.now(),'intensity':{'actual':None,'forecast':164,'index':'moderate'}}]}
  fn=energy.create_feeds(lambda _:raw,server.iso,server.num,server.txt,server.point)['energy_carbon'][0]
  self.assertEqual(fn()[0]['kind'],'forecast')
 def test_powercut_event(self):
  self.assertEqual(server.event_candidates('powercuts',[{'customers':99},{'customers':100}]),[{'customers':100}])

 def test_negative_carbon_is_invalid(self):
  raw={'data':[{'from':server.now(),'intensity':{'actual':-5,'forecast':164}}]}
  fn=energy.create_feeds(lambda _:raw,server.iso,server.num,server.txt,server.point)['energy_carbon'][0]
  with self.assertRaises(ValueError):fn()

 def test_frequency_rejects_old_measurement(self):
  import datetime as dt
  raw={'data':[{'measurementTime':(dt.datetime.now(server.UTC)-dt.timedelta(minutes=20)).isoformat(),'frequency':50}]}
  fn=energy.create_feeds(lambda _:raw,server.iso,server.num,server.txt,server.point)['energy_frequency'][0]
  with self.assertRaises(ValueError):fn()

 def test_retry_delay_is_bounded(self):
  self.assertEqual([server.retry_delay(900,n) for n in range(1,7)],[60,120,240,480,900,900])
  self.assertEqual(server.retry_delay(60,10),60)

 def test_regions_are_one_complete_interval(self):
  import datetime as dt
  older=(dt.datetime.now(server.UTC)-dt.timedelta(minutes=30)).isoformat()
  current=server.now()
  def interval(t,v,ids):
   return {'from':t,'regions':[{'regionid':i,'shortname':str(i),'intensity':{'forecast':v}} for i in ids]}
  raw={'data':[interval(current,200,energy.REGIONS),interval(older,100,energy.REGIONS)]}
  fn=energy.create_feeds(lambda _:raw,server.iso,server.num,server.txt,server.point)['energy_regions'][0]
  self.assertEqual(len(fn()),14);self.assertTrue(all(r['time']==current and r['value']==200 for r in fn()))
  raw['data']=[interval(current,200,range(1,8)),interval(older,100,range(8,15))]
  with self.assertRaises(ValueError):fn()

 def test_newer_outage_customer_count_wins(self):
  import datetime as dt
  stamp=server.now()
  old=(dt.datetime.now(server.UTC)-dt.timedelta(minutes=15)).isoformat()
  uk={'fault_id':'a','confirmed_off':120,'status':'Ongoing','outage_start_date':old,'as_at_date':old,'licence_area':'London'}
  def js(url):
   if '/records' in url:
    return {'total_count':2,'results':[uk,{**uk,'as_at_date':stamp,'confirmed_off':20}]} if 'ukpower' in url else {'total_count':0,'results':[]}
   return {'metas':{'default':{'data_processed':stamp}}}
  out=energy.create_feeds(js,server.iso,server.num,server.txt,server.point)['powercuts'][0]()
  self.assertEqual(out['rows'][0]['customers'],20)

 def test_snapshot_frequency_expires_by_source_time(self):
  import datetime as dt
  from unittest.mock import patch
  old=(dt.datetime.now(server.UTC)-dt.timedelta(minutes=11)).isoformat()
  state={'energy_frequency':{'rows':[{'time':old,'value':50}],'fetchedAt':server.now(),'source':'test'}}
  with patch.object(server,'STATE',state):
   self.assertEqual(server.snapshot()['feeds']['energy_frequency']['status'],'stale')

 def test_mix_does_not_accept_duplicate_categories(self):
  fuels=['wind','solar','hydro','biomass','gas','nuclear','imports','wind']
  raw={'data':{'from':server.now(),'generationmix':[{'fuel':f,'perc':12.5} for f in fuels]}}
  fn=energy.create_feeds(lambda _:raw,server.iso,server.num,server.txt,server.point)['energy_mix'][0]
  with self.assertRaises(ValueError):fn()

 def test_restored_and_zero_updates_do_not_resurrect_cuts(self):
  import datetime as dt
  stamp=server.now()
  old=(dt.datetime.now(server.UTC)-dt.timedelta(minutes=10)).isoformat()
  active={'fault_id':'a','confirmed_off':120,'status':'Ongoing','outage_start_date':old,'as_at_date':old,'licence_area':'London'}
  restored={**active,'status':'Complete','date_of_restoration':stamp,'as_at_date':stamp}
  zero={**active,'confirmed_off':0,'as_at_date':stamp}
  for newer in (restored,zero):
   for records in ([active,newer],[newer,active]):
    def js(url):
     if '/records' in url:return {'total_count':len(records),'results':records} if 'ukpower' in url else {'total_count':0,'results':[]}
     return {'metas':{'default':{'data_processed':stamp}}}
    out=energy.create_feeds(js,server.iso,server.num,server.txt,server.point)['powercuts'][0]()
    self.assertEqual(out['rows'],[])
    self.assertEqual(out['coverage']['UK Power Networks']['customers'],0)

 def test_future_outage_not_current_and_unknown_schema_not_zero(self):
  import datetime as dt
  stamp=server.now()
  future=(dt.datetime.now(server.UTC)+dt.timedelta(hours=1)).isoformat()
  planned={'fault_id':'future','confirmed_off':120,'status':'Ongoing','outage_start_date':future,'as_at_date':stamp}
  for records,expected in (([planned],'available'),([{'changed_schema':'unexpected'}],'unavailable')):
   def js(url):
    if '/records' in url:return {'total_count':len(records),'results':records} if 'ukpower' in url else {'total_count':0,'results':[]}
    return {'metas':{'default':{'data_processed':stamp}}}
   out=energy.create_feeds(js,server.iso,server.num,server.txt,server.point)['powercuts'][0]()
   self.assertEqual(out['rows'],[])
   self.assertEqual(out['coverage']['UK Power Networks']['status'],expected)

 def test_inconsistent_outage_pagination_fails_provider(self):
  stamp=server.now()
  def js(url):
   if '/records' in url:
    if 'ukpower' not in url:return {'total_count':0,'results':[]}
    return {'total_count':1,'results':[{},{}]}
   return {'metas':{'default':{'data_processed':stamp}}}
  out=energy.create_feeds(js,server.iso,server.num,server.txt,server.point)['powercuts'][0]()
  self.assertEqual(out['coverage']['UK Power Networks']['status'],'unavailable')
  self.assertEqual(out['coverage']['Northern Powergrid']['status'],'available')

 def test_snapshot_expires_one_powercut_provider_without_reusing_rows(self):
  import datetime as dt
  from unittest.mock import patch
  fresh=server.now();old=(dt.datetime.now(server.UTC)-dt.timedelta(minutes=91)).isoformat()
  def row(name,t,n):return {'id':name,'company':name,'customers':n,'updated':t,'time':t}
  uk,npg=energy.OPERATORS[:2]
  state={'powercuts':{'rows':[row(uk,old,100),row(npg,fresh,25)],'fetchedAt':fresh,'source':'test',
   'coverage':{uk:{'status':'available','customers':100,'incidents':1,'updated':old},npg:{'status':'available','customers':25,'incidents':1,'updated':fresh}}}}
  with patch.object(server,'STATE',state):
   f=server.snapshot()['feeds']['powercuts']
   self.assertEqual(f['status'],'available')
   self.assertEqual(f['coverage'][uk]['status'],'stale')
   self.assertEqual(f['count'],25);self.assertEqual(len(f['rows']),1)
   self.assertEqual(len(state['powercuts']['rows']),2)
   state['powercuts']['error']='network down'
   f=server.snapshot()['feeds']['powercuts']
   self.assertEqual(f['status'],'stale');self.assertIsNone(f['count'])
   self.assertEqual(f['rows'],[])

 def test_snapshot_expires_generation_and_forecast(self):
  import datetime as dt
  from unittest.mock import patch
  now=dt.datetime.now(server.UTC)
  stamp=now.isoformat();old=(now-dt.timedelta(minutes=31)).isoformat()
  state={'energy_generation':{'rows':[{'time':old,'mw':50}],'fetchedAt':stamp,'source':'test'},
         'energy_forecast':{'rows':[{'time':old,'published':stamp,'value':32}],'fetchedAt':stamp,'source':'test'}}
  with patch.object(server,'STATE',state):
   f=server.snapshot()['feeds']
   self.assertEqual(f['energy_generation']['status'],'stale')
   self.assertEqual(f['energy_forecast']['status'],'stale')

 def test_new_open_outage_sources_and_stale_nged(self):
  import datetime as dt
  stamp=server.now();old=(dt.datetime.now(server.UTC)-dt.timedelta(hours=2)).isoformat()
  def run(nged_stamp):
   def js(url):
    if url.startswith(energy.SSEN):
     return {'timestampUtc':stamp,'faults':[{'reference':'x','title':'DD4 Area','type':'LV','jobStatus':'IN','loggedAtUtc':stamp,'customerCount':130,'location':{'latitude':56.47,'longitude':-2.9}},{'reference':'planned','type':'PSI','jobStatus':'','customerCount':100}]}
    if 'package_show' in url:return {'success':True,'result':{'resources':[{'id':energy.NGED_RESOURCE,'last_modified':nged_stamp}]}}
    if 'datastore_search' in url:return {'success':True,'result':{'total':1,'records':[{'Incident ID':'g','Start Time':stamp,'Upload Date':nged_stamp,'Region':'South Wales','Confirmed Off':220,'Status':'In Progress','Location Latitude':51.5,'Location Longitude':-3.1}]}}
    if '/records' in url:return {'total_count':0,'results':[]}
    return {'metas':{'default':{'data_processed':stamp}}}
   return energy.create_feeds(js,server.iso,server.num,server.txt,server.point)['powercuts'][0]()
  a=run(stamp);self.assertEqual(len(a['coverage']),7)
  self.assertEqual(a['coverage']['SSEN']['customers'],130)
  self.assertEqual(a['coverage'][energy.OPERATORS[2]]['customers'],220)
  self.assertEqual(sum(x['customers'] for x in a['rows']),350)
  self.assertEqual(next(x for x in a['rows'] if x['company']=='SSEN')['countBasis'],'reported')
  b=run(old);self.assertEqual(b['coverage'][energy.OPERATORS[2]]['status'],'unavailable')
  self.assertEqual(sum(x['customers'] for x in b['rows']),130)


 def test_multi_source_nged_reconciliation(self):
  import datetime as dt
  import csv,io
  stamp=server.now();older=(dt.datetime.now(server.UTC)-dt.timedelta(minutes=5)).isoformat();stale=(dt.datetime.now(server.UTC)-dt.timedelta(days=2)).isoformat()
  def standard(i,n,updated=stamp,status='In Progress'):
   return {'Incident ID':i,'Start Time':older,'Upload Date':updated,'Region':'South Wales','Confirmed Off':n,'Status':status,'Planned':'false','Location Latitude':51.5,'Location Longitude':-3.1}
  def detailed(i,n,updated=stamp,status='In Progress',planned='false'):
   return {'fault_id':i,'date_of_reported_fault':older,'upload_date':updated,'licence_area':'South Wales','confirmed_off':n,'status':status,'planned':planned,'planned_outage_start_date':older,'planned_outage_end_date':(dt.datetime.now(server.UTC)+dt.timedelta(hours=2)).isoformat(),'location_latitude':51.5,'location_longitude':-3.1}
  def csv_bytes(rows):
   b=io.StringIO();w=csv.DictWriter(b,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows);return b.getvalue().encode()
  def js(url):
   if 'package_show' in url:return {'success':True,'result':{'resources':[{'id':i,'last_modified':stamp} for i in (energy.NGED_RESOURCE,energy.NGED_DETAIL_RESOURCE)]}}
   if 'datastore_search' in url:
    records=[detailed('a',10,stale)] if energy.NGED_DETAIL_RESOURCE in url else [standard('a',10,older),standard('b',15,older),standard('closed',200,older),standard('tie',12)]
    return {'success':True,'result':{'total':len(records),'records':records}}
   if '/records' in url:return {'total_count':0,'results':[]}
   return {'metas':{'default':{'data_processed':stamp}}}
  def fetch(url):
   if url==energy.NGED_CSV:return csv_bytes([standard('a',10),standard('b',25),standard('tie',22)])
   if url==energy.NGED_DETAIL_CSV:return csv_bytes([detailed('a',10),detailed('c',30),detailed('closed',0,status='Complete'),detailed('planned',5,planned='true')])
   raise ValueError('unexpected URL')
  a=energy.create_feeds(js,server.iso,server.num,server.txt,server.point,fetch=fetch)['powercuts'][0]()
  self.assertEqual({r['id']:r['customers'] for r in a['rows']},{'NGED:a':10,'NGED:b':25,'NGED:c':30,'NGED:planned':5})
  self.assertEqual(a['coverage'][energy.OPERATORS[2]]['customers'],70)
  ev=a['coverage'][energy.OPERATORS[2]]['reconciliation']
  self.assertEqual(ev['availableSources'],3);self.assertEqual(ev['matched'],1);self.assertEqual(ev['singleSource'],2);self.assertEqual(ev['conflicting'],1);self.assertEqual(ev['withheld'],1);self.assertEqual(ev['planned'],1)
  self.assertEqual(ev['sources']['detailed JSON']['status'],'unavailable')
  self.assertEqual(next(r for r in a['rows'] if r['id']=='NGED:b')['sourceEvidence']['selectedSource'],'standard CSV')
  self.assertEqual(server.event_candidates('powercuts',[{'customers':100,'planned':True}]),[])

 def test_reconciliation_requires_explicit_identity_and_never_adds_counts(self):
  from reconciliation import reconcile
  a={'id':'provider:1','updated':'2026-12-14T10:00:00+00:00','state':'active','customers':100,'planned':False}
  b={**a,'id':'provider:2','customers':80}
  rows,withheld=reconcile({'A':[a,b],'B':[a]})
  self.assertEqual(sum(x['customers'] for x in rows),180);self.assertFalse(withheld)
  self.assertEqual(rows[0]['sourceEvidence']['status'],'matched');self.assertEqual(rows[1]['sourceEvidence']['status'],'single_source')
  with self.assertRaises(ValueError):reconcile({'A':[a,a]})


 def test_nged_csv_survives_metadata_outage(self):
  import csv,io
  stamp=server.now()
  row={'Incident ID':'fallback','Start Time':stamp,'Upload Date':stamp,'Region':'South Wales','Confirmed Off':17,'Status':'Emergency','Planned':'false','Location Latitude':51.5,'Location Longitude':-3.1}
  b=io.StringIO();w=csv.DictWriter(b,fieldnames=list(row));w.writeheader();w.writerow(row)
  def js(url):
   if 'package_show' in url:raise OSError('metadata unavailable')
   if '/records' in url:return {'total_count':0,'results':[]}
   return {'metas':{'default':{'data_processed':stamp}}}
  def fetch(url):
   if url==energy.NGED_CSV:return b.getvalue().encode()
   raise OSError('alternate unavailable')
  a=energy.create_feeds(js,server.iso,server.num,server.txt,server.point,fetch=fetch)['powercuts'][0]()
  self.assertEqual(a['coverage'][energy.OPERATORS[2]]['customers'],17)
  self.assertEqual(a['coverage'][energy.OPERATORS[2]]['reconciliation']['availableSources'],1)
  self.assertEqual(a['rows'][0]['sourceEvidence']['status'],'single_source')


 def test_reconciliation_equal_instant_and_coordinate_integrity(self):
  from reconciliation import reconcile
  a={'id':'x','updated':'2026-12-14T10:00:00+00:00','state':'active','customers':10,'planned':False,'lat':51.5,'etr':None}
  b={**a,'updated':'2026-12-14T11:00:00+01:00','customers':11,'lon':-3.2}
  rows,withheld=reconcile({'A':[a],'B':[b]})
  self.assertFalse(rows);self.assertEqual(len(withheld),1)
  self.assertEqual([x['customers'] for x in withheld[0]['observations']],[10,11])
  b.update(customers=10,updated='2026-12-14T09:59:00Z',lat=None,etr='2026-12-14T12:00:00Z')
  rows,withheld=reconcile({'A':[a],'B':[b]})
  self.assertNotIn('lat',rows[0]);self.assertNotIn('lon',rows[0]);self.assertIsNone(rows[0]['etr'])
  with self.assertRaises(ValueError):reconcile({'A':[{**a,'updated':'2026-12-14T10:00:00'}]})

 def test_reconciliation_recovered_source_is_not_a_new_incident(self):
  company=energy.OPERATORS[2];stamp=server.now()
  def provider(labels,withheld=()):
   return {'status':'available','updated':stamp,'reconciliation':{'sources':{s:{'status':'available','updated':stamp} for s in labels},'withheldRecords':list(withheld)}}
  old={'coverage':{company:provider(['A'])}}
  row={'id':'NGED:test','company':company,'sourceEvidence':{'agreeingSources':['B']}}
  self.assertFalse(server.reconciliation_alert_baseline(row,old))
  row['sourceEvidence']['agreeingSources']=['A','B']
  self.assertTrue(server.reconciliation_alert_baseline(row,old))
  old={'coverage':{company:provider(['A'],[{'id':'NGED:test'}])}}
  self.assertFalse(server.reconciliation_alert_baseline(row,old))
  self.assertNotEqual(server.reconciled_source_set(old['coverage']),server.reconciled_source_set({company:provider(['A','B'])}))
