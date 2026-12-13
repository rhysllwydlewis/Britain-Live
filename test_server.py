import unittest,unittest.mock as mock,server,tempfile,os
from pathlib import Path
class Tests(unittest.TestCase):
 def setUp(self):
  server.STATE.clear();server.HISTORY.clear();server.EVENT.clear();server.SEEN.clear()
  patch=mock.patch.object(server,'persist');patch.start();self.addCleanup(patch.stop)
 def test_weather(self):
  raw=[{'current':{'time':server.now(),'temperature_2m':8,'wind_speed_10m':10,'wind_direction_10m':270}} for _ in server.SITES]
  with mock.patch.object(server,'js',return_value=raw):
   rows=server.weather();self.assertEqual(len(rows),24);self.assertEqual(rows[0]['temp'],8)
 def test_hourly_forecast(self):
  import datetime as dt
  now=dt.datetime.now(server.UTC); times=[(now+dt.timedelta(hours=i)).isoformat() for i in range(-1,8)]
  raw=[{'current':{'time':server.now(),'temperature_2m':8},'hourly':{'time':times,'temperature_2m':[9]*9,'precipitation':[.4]*9,'weather_code':[61]*9,'is_day':[0]*9}} for _ in server.SITES]
  with mock.patch.object(server,'js',return_value=raw):
   row=server.weather()[0];self.assertEqual(len(row['forecast']),6);self.assertEqual(row['forecast'][0]['code'],61);self.assertEqual(row['forecast'][0]['isDay'],0);self.assertGreater(dt.datetime.fromisoformat(row['forecast'][0]['time']),now)
 def test_weather_grid(self):
  raw=[{'current':{'time':server.now(),'precipitation':1.2,'wind_speed_10m':18,'wind_direction_10m':240,'cloud_cover':80}} for _ in server.GRID]
  with mock.patch.object(server,'js',return_value=raw):
   rows=server.weather_grid();self.assertEqual(len(rows),99);self.assertEqual(rows[0]['rain'],1.2);self.assertEqual(rows[0]['cloud'],80)
 def test_air(self):
  raw=[{'current':{'time':server.now(),'european_aqi':23,'pm2_5':5}} for _ in server.SITES]
  with mock.patch.object(server,'js',return_value=raw):self.assertEqual(server.air()[0]['index'],23)
 def test_empty_not_missing(self):
  self.assertIsNone(server.snapshot()['feeds']['flood']['count']);server.store('flood',[]);self.assertEqual(server.snapshot()['feeds']['flood']['count'],0)
 def test_events(self):
  r={'id':'one','name':'test','severity':2,'lat':52,'lon':-3,'time':server.now()};server.store('flood',[r]);self.assertFalse(server.EVENT);server.store('flood',[r,{**r,'id':'two'}]);self.assertEqual(len(server.EVENT),1);server.store('flood',[r,{**r,'id':'two'}]);self.assertEqual(len(server.EVENT),1)
 def test_quake(self):
  xml=b'<rss xmlns:georss="http://www.georss.org/georss"><channel><item><title>Magnitude 2.0 test</title><guid>1</guid><georss:point>52 -3</georss:point></item></channel></rss>'
  with mock.patch.object(server,'fetch',return_value=xml):self.assertEqual(server.quakes()[0]['magnitude'],2)
 def test_old_event(self):
  server.store('quake',[]);server.store('quake',[{'id':'old','name':'old','magnitude':2,'lat':52,'lon':-3,'time':'2020-01-01T00:00:00+00:00'}]);self.assertFalse(server.EVENT)
 def test_model_missing_values(self):
  raw=[{'current':{'time':server.now()}} for _ in server.SITES]
  with mock.patch.object(server,'js',return_value=raw),self.assertRaises(ValueError):server.weather()
 def test_unrecognised_quake(self):
  with mock.patch.object(server,'fetch',return_value=b'<rss><channel><item><title>bad</title></item></channel></rss>'),self.assertRaises(ValueError):server.quakes()
 def test_stale(self):
  server.store('flood',[]);server.STATE['flood']['error']='test';self.assertEqual(server.snapshot()['feeds']['flood']['status'],'stale')
 def test_radar_manifest(self):
  import time
  t=int(time.time())-300
  raw={'host':'https://tilecache.rainviewer.com','radar':{'past':[{'time':t,'path':'/v2/radar/a7e66569eefb'},{'time':t,'path':'https://invalid.example'}]}}
  with mock.patch.object(server,'js',return_value=raw):
   self.assertEqual(len(server.radar()),1);self.assertEqual(server.radar()[0]['id'],str(t));self.assertEqual(server.radar()[0]['path'],'/v2/radar/a7e66569eefb')
 def test_radar_stale_or_invalid(self):
  import time
  t=int(time.time())-3600
  with mock.patch.object(server,'js',return_value={'host':'https://tilecache.rainviewer.com','radar':{'past':[{'time':t,'path':f'/v2/radar/{t}'}]}}),self.assertRaises(ValueError):server.radar()
  with mock.patch.object(server,'js',return_value={'host':'https://invalid.example'}),self.assertRaises(ValueError):server.radar()
 def test_overflow_provider_case_and_stale(self):
  import datetime as dt
  fresh=server.now();old=(dt.datetime.now(server.UTC)-dt.timedelta(hours=6)).isoformat()
  response={'features':[{'attributes':{'ObjectId':i,'Id':str(i),'status':1,'lastUpdated':stamp,'statusStart':fresh,'latitude':52,'longitude':-3}} for i,stamp in enumerate([fresh,old]) ]}
  with mock.patch.object(server,'js',return_value=response):
   rows=server.overflow_company('South West Water','https://example.invalid')
  self.assertEqual([r['status'] for r in rows],[1,None]);self.assertEqual(rows[0]['id'],'South West Water:0')
 def test_partial_overflows(self):
  def f(name,url):
   if name=='Wessex Water':raise ValueError('offline')
   return [{'id':name,'status':1,'company':name}]
  with mock.patch.object(server,'overflow_company',side_effect=f):out=server.overflow()
  self.assertEqual(len(out['rows']),len(server.OVERFLOW_PROVIDERS)-1);self.assertIsNone(out['coverage']['Wessex Water']['active']);server.store('sewage',out);self.assertEqual(server.snapshot()['feeds']['sewage']['count'],len(server.OVERFLOW_PROVIDERS)-1)
 def test_coverage_change_resets_history_and_baselines(self):
  r={'id':'a','company':'Thames Water','status':1,'lat':52,'lon':-3,'time':server.now()}
  c={'Thames Water':{'status':'available'},'Wessex Water':{'status':'unavailable'}}
  server.store('sewage',{'rows':[r],'coverage':c})
  new={**r,'id':'b','company':'Wessex Water'};c={**c,'Wessex Water':{'status':'available'}}
  server.store('sewage',{'rows':[r,new],'coverage':c})
  self.assertEqual(len(server.HISTORY['sewage']),1);self.assertFalse(server.EVENT)
 def test_compact_broadcast_preserves_totals_and_source(self):
  rows=[{'id':'a','status':1,'time':server.now()},{'id':'b','status':0},{'id':'c','status':-1},{'id':'d','status':None}]
  raw={'feeds':{'sewage':{'rows':rows}},'events':[]}
  compact=server.broadcast_snapshot(raw)
  self.assertEqual(compact['feeds']['sewage']['monitorTotals'],{'monitors':4,'active':1,'stopped':1,'unknown':2})
  self.assertEqual(compact['feeds']['sewage']['rows'],[rows[0]])
  self.assertEqual(len(raw['feeds']['sewage']['rows']),4)
  self.assertEqual(server.broadcast_snapshot({'feeds':{'sewage':{'rows':None}}})['feeds']['sewage']['rows'],None)
 def test_restore_history_without_current_data(self):
  import json
  with tempfile.TemporaryDirectory() as d, mock.patch.object(server,'CACHE_PATH',Path(d)/'history.json'):
   server.CACHE_PATH.write_text(json.dumps({'version':1,'history':{'weather':[{'time':server.now(),'value':15}]}}));server.restore()
   self.assertEqual(server.HISTORY['weather'][0]['value'],15);self.assertIsNone(server.snapshot()['feeds']['weather']['count'])
if __name__=='__main__':unittest.main()
