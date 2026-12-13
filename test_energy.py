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
  self.assertEqual(out['rows'],[]);self.assertTrue(all(x['status']=='available' for x in out['coverage'].values()))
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
