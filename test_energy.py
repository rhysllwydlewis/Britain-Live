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
