import unittest,unittest.mock as mock,server,tempfile,os
from pathlib import Path
class Tests(unittest.TestCase):
 def setUp(self):
  server.STATE.clear();server.HISTORY.clear();server.EVENT.clear();server.SEEN.clear()
  patch=mock.patch.object(server,'persist');patch.start();self.addCleanup(patch.stop)
 def test_weather(self):
  raw=[{'current':{'time':server.now(),'temperature_2m':8,'wind_speed_10m':10,'wind_direction_10m':270}} for _ in server.SITES]
  with mock.patch.object(server,'js',return_value=raw):
   rows=server.weather();self.assertEqual(len(rows),37);self.assertEqual(rows[0]['temp'],8);self.assertTrue({'Belfast','Derry','Armagh','Omagh','Enniskillen','Newry','Ballymena','Coleraine'}.issubset({r['name'] for r in rows}))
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
 def test_quake_display_name(self):
  self.assertEqual(server.quake_name('UK Earthquake alert : M 1.6 :GYRN GOCH,GWYNEDD, Thu 10 Dec'), 'GYRN GOCH, GWYNEDD')
  self.assertEqual(server.quake_name('Example earthquake'), 'Example earthquake')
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
   return [{'id':name,'status':1,'company':name,'updated':server.now()}]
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
 def test_model_source_age_and_numeric_bounds(self):
  import datetime as dt
  at=dt.datetime.now(server.UTC);past=(at-dt.timedelta(hours=2)).isoformat();fresh=at.isoformat()
  raw=[{'current':{'time':fresh,'temperature_2m':8,'precipitation':-5,'wind_speed_10m':True,'wind_direction_10m':400}} for _ in server.SITES]
  raw[0]['current']['time']=past
  with mock.patch.object(server,'js',return_value=raw):
   r=server.weather();self.assertEqual(len(r),len(server.SITES)-1);self.assertIsNone(r[0]['rain']);self.assertIsNone(r[0]['wind']);self.assertIsNone(r[0]['direction'])
  self.assertIsNone(server.num(True));self.assertIsNone(server.iso(True))
 def test_model_snapshot_does_not_keep_expired_sites(self):
  import datetime as dt
  old=(dt.datetime.now(server.UTC)-dt.timedelta(minutes=91)).isoformat()
  server.store('weather',[{'id':'old','time':old,'temp':20},{'id':'fresh','time':server.now(),'temp':8}])
  f=server.snapshot()['feeds']['weather'];self.assertEqual([r['id'] for r in f['rows']],['fresh']);self.assertEqual(f['count'],1)
  server.STATE['weather']['rows']=server.STATE['weather']['rows'][:1]
  f=server.snapshot()['feeds']['weather'];self.assertEqual(f['status'],'stale');self.assertIsNone(f['count'])
 def test_flood_invalid_schema_and_duplicate_ids(self):
  with mock.patch.object(server,'js',return_value={'items':[{'broken':'shape'}]}),self.assertRaises(ValueError):server.floods()
  row={'id':'a','description':'River','severityLevel':2,'timeRaised':server.now()}
  with mock.patch.object(server,'js',return_value={'items':[row,row]}):self.assertEqual(len(server.floods()),1)
  with mock.patch.object(server,'js',return_value={'items':[row,{**row,'severityLevel':4}]}):self.assertEqual(server.floods(),[])
 def test_overflow_duplicate_page_rejected(self):
  stamp=server.now()
  raw={'features':[{'attributes':{'OBJECTID':1,'Id':'a','Status':1,'LastUpdated':stamp}}],'exceededTransferLimit':True}
  with mock.patch.object(server,'js',return_value=raw),self.assertRaisesRegex(ValueError,'Duplicate'):server.overflow_company('Thames Water','https://example.invalid')
 def test_overflow_snapshot_reclassifies_expired_monitor(self):
  import datetime as dt
  old=(dt.datetime.now(server.UTC)-dt.timedelta(hours=4)).isoformat()
  fresh=server.now();name='Thames Water'
  rows=[{'id':'old','company':name,'status':1,'updated':old},{'id':'new','company':name,'status':1,'updated':fresh}]
  server.store('sewage',{'rows':rows,'coverage':{name:{'status':'available','monitors':2,'active':2}}})
  f=server.snapshot()['feeds']['sewage'];self.assertEqual(f['count'],1);self.assertEqual(f['coverage'][name]['active'],1)
  self.assertEqual(server.broadcast_snapshot({'feeds':{'sewage':f}})['feeds']['sewage']['monitorTotals'],{'monitors':2,'active':1,'stopped':0,'unknown':1})
 def test_event_recovery_is_baseline_not_new_alert(self):
  r={'id':'one','severity':2,'lat':52,'lon':-3,'time':server.now()}
  server.store('flood',[r]);server.STATE['flood']['error']='offline'
  server.store('flood',[r,{**r,'id':'two'}]);self.assertFalse(server.EVENT)

 def test_major_escalation_once(self):
  r={'id':'flood-major-test','time':server.now(),'lat':52.1,'lon':-1.2,'severity':2,'name':'Test flood'}
  server.store('flood',[r])
  self.assertFalse(server.EVENT)
  server.store('flood',[{**r,'severity':1}])
  self.assertEqual(len(server.EVENT),1)
  self.assertTrue(server.EVENT[0]['escalated'])
  server.store('flood',[r])
  server.store('flood',[{**r,'severity':1}])
  self.assertEqual(len(server.EVENT),1)
 def test_old_alert_can_escalate_to_major(self):
  import datetime as dt
  r={'id':'old-flood','time':(dt.datetime.now(server.UTC)-dt.timedelta(days=1)).isoformat(),'lat':52.1,'lon':-1.2,'severity':3}
  server.store('flood',[r]);server.store('flood',[{**r,'severity':1}])
  self.assertEqual(len(server.EVENT),1);self.assertTrue(server.EVENT[0]['escalated'])

 def test_rss_atom_and_missing_channel(self):
  xml=b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Notice</title><id>abc</id><link rel="self" href="https://example.invalid/self"/><link href="https://example.invalid/item"/></entry></feed>'
  self.assertEqual(server.rss(xml)[0]['link'],'https://example.invalid/item')
  self.assertEqual(server.rss(xml)[0]['guid'],'abc')
  with self.assertRaises(ValueError):server.rss(b'<rss/>')
 def test_restored_coverage_is_not_live(self):
  stamp=server.now()
  server.STATE['sewage']={'rows':None,'fetchedAt':None,'coverage':{'Thames Water':{'status':'available','active':7,'monitors':10,'updated':stamp}}}
  server.STATE['powercuts']={'rows':None,'fetchedAt':None,'coverage':{'UK Power Networks':{'status':'available','customers':10,'incidents':1,'updated':stamp}}}
  f=server.snapshot()['feeds']
  self.assertIsNone(f['sewage']['rows']);self.assertIsNone(f['sewage']['count'])
  self.assertEqual(f['sewage']['coverage']['Thames Water']['status'],'pending')
  self.assertIsNone(f['sewage']['coverage']['Thames Water']['active'])
  self.assertEqual(f['powercuts']['coverage']['UK Power Networks']['status'],'pending')
  self.assertIsNone(f['powercuts']['coverage']['UK Power Networks']['customers'])
 def test_stale_count_never_current(self):
  server.store('flood',[]);server.STATE['flood']['error']='offline'
  self.assertIsNone(server.snapshot()['feeds']['flood']['count'])

 def test_explicit_withdrawal_only(self):
  import datetime as dt
  start=(dt.datetime.now(server.UTC)-dt.timedelta(minutes=10)).isoformat()
  r={'id':'warn','severity':2,'name':'River','lat':52,'lon':-3,'time':start}
  server.store('flood',[r]);server.store('flood',[])
  self.assertFalse(server.EVENT)
  server.store('flood',[r]);stamp=server.now()
  closed={'rows':[],'resolutions':[{'id':'warn','resolvedAt':stamp,'resolution':'Warning withdrawn'}]}
  server.store('flood',closed)
  self.assertEqual(server.EVENT[-1]['incidentKind'],'resolved')
  server.store('flood',closed);self.assertEqual(len(server.EVENT),1)
  self.assertEqual(len(server.snapshot()['feeds']['flood']['resolutions']),1)
  server.STATE['flood']['error']='offline'
  self.assertEqual(server.snapshot()['feeds']['flood']['resolutions'],[])
 def test_significant_power_update(self):
  name='UK Power Networks';stamp=server.now()
  r={'id':'cut','company':name,'name':'Example','customers':200,'time':stamp,'updated':stamp,'lat':52,'lon':-1}
  cov={name:{'status':'available','updated':stamp,'customers':200,'incidents':1}}
  server.store('powercuts',{'rows':[r],'coverage':cov})
  server.store('powercuts',{'rows':[{**r,'customers':210}],'coverage':cov})
  self.assertFalse(server.EVENT)
  server.store('powercuts',{'rows':[{**r,'customers':410}],'coverage':cov})
  self.assertEqual(server.EVENT[-1]['incidentKind'],'update')
  server.store('powercuts',{'rows':[],'coverage':cov})
  self.assertEqual(len(server.EVENT),1)
 def test_explicit_monitor_stop_not_unknown(self):
  import datetime as dt
  start=(dt.datetime.now(server.UTC)-dt.timedelta(minutes=10)).isoformat();stamp=server.now();name='Thames Water'
  r={'id':'monitor','company':name,'name':'River','status':1,'time':start,'updated':stamp,'lat':52,'lon':-1}
  cov={name:{'status':'available','updated':stamp,'monitors':1,'active':1}}
  server.store('sewage',{'rows':[r],'coverage':cov})
  server.store('sewage',{'rows':[{**r,'status':None}],'coverage':cov});self.assertFalse(server.EVENT)
  server.store('sewage',{'rows':[r],'coverage':cov})
  server.store('sewage',{'rows':[{**r,'status':0,'time':stamp}],'coverage':cov})
  self.assertEqual(server.EVENT[-1]['incidentKind'],'resolved')

 def test_tfl_active_road_disruptions(self):
  from extensions import create_feeds
  import datetime as dt
  at=dt.datetime.now(server.UTC)
  stamp=lambda hours:(at+dt.timedelta(hours=hours)).isoformat()
  row={'id':'TIMS-1','location':'A1 test','startDateTime':stamp(-1),'endDateTime':stamp(1),'lastModifiedTime':stamp(-0.1),'geography':{'type':'Point','coordinates':[-.12,51.5]},'severity':'Serious','category':'Works','currentUpdate':'Test','isProvisional':False}
  raw=[row,{**row,'id':'future','startDateTime':stamp(1),'endDateTime':stamp(2)},{**row,'id':'ended','startDateTime':stamp(-2),'endDateTime':stamp(-1)},{**row,'id':'scheduled','recurringSchedules':[{'startTime':stamp(.5),'endTime':stamp(1)}]},{**row,'id':'provisional','isProvisional':True},{**row,'id':'unmapped','geography':None}]
  def run(payload):
   return create_feeds(lambda url:payload,server.fetch,server.rss,server.iso,server.num,server.txt,server.point)['traffic_london'][0]()
  rows=run(raw);self.assertEqual({r['id'] for r in rows},{'London:TIMS-1','London:unmapped'})
  self.assertEqual(rows[0]['lat'],51.5);self.assertEqual(rows[0]['lon'],-.12);self.assertNotIn('lat',rows[1]);self.assertEqual(run([]),[])
  with self.assertRaises(ValueError):run({'message':'API failure'})
  with self.assertRaises(ValueError):run([{'id':'broken'}])

 def test_scottish_level_freshness_quality_and_datum(self):
  from extensions import create_feeds
  import datetime as dt
  at=dt.datetime.now(server.UTC)
  row={'type':'Feature','geometry':{'type':'Point','coordinates':[-4.2,56.3]},'properties':{'station_no':'123','station_name':'Example gauge','stationparameter_name':'Level','ts_unitsymbol':'m','ts_value':0.83,'q_code':254,'timestamp':at.isoformat()}}
  def run(features):
   return create_feeds(lambda url:{'type':'FeatureCollection','features':features},server.fetch,server.rss,server.iso,server.num,server.txt,server.point)['scottish_levels'][0]()
  other=lambda **kw:{**row,'properties':{**row['properties'],**kw}}
  result=run([row,other(station_no='stale',timestamp=(at-dt.timedelta(hours=3)).isoformat()),other(station_no='tidal',stationparameter_name='TidalLevel'),other(station_no='suspect',q_code=150)])
  self.assertEqual(len(result),1);self.assertEqual(result[0]['value'],.83);self.assertEqual(result[0]['quality'],254);self.assertNotIn('severity',result[0])
  with self.assertRaises(ValueError):run([other(q_code=150)])


 def test_scottish_levels_expire_without_refetch_and_never_trigger_incidents(self):
  import datetime as dt
  at=dt.datetime.now(server.UTC)
  current={'id':'SEPA:current','name':'Gauge','time':at.isoformat(),'value':.8,'quality':254,'unit':'m','lat':56.2,'lon':-4.2}
  stale={**current,'id':'SEPA:stale','time':(at-dt.timedelta(hours=3)).isoformat()}
  server.store('scottish_levels',[current,stale])
  feed=server.snapshot()['feeds']['scottish_levels']
  self.assertEqual(feed['status'],'available')
  self.assertEqual([r['id'] for r in feed['rows']],['SEPA:current'])
  server.store('scottish_levels',[stale])
  feed=server.snapshot()['feeds']['scottish_levels']
  self.assertEqual(feed['status'],'stale')
  self.assertIsNone(feed['count'])
  self.assertFalse(server.EVENT)

 def test_welsh_water_public_map_status_freshness_and_pagination(self):
  import datetime as dt
  at=dt.datetime.now(server.UTC)
  stamp=lambda hours:int((at+dt.timedelta(hours=hours)).timestamp()*1000)
  def feature(i,status,edit):
   return {'attributes':{'objectid':i,'asset_name':'Asset '+str(i),'asset_location':'SN'+str(i),'status':status,'EditDate':edit,'start_date_time_discharge':'2026-12-14T07:30:00'},'geometry':{'x':-3.2,'y':51.5}}
  a=feature(1,'Overflow Operating',stamp(-.1));b=feature(2,'Under Investigation',stamp(-.1));c=feature(3,'Overflow Not Operating (Has in the last 24 hours)',stamp(-.1));d=feature(4,'Overflow Operating',stamp(-4))
  page=lambda rows,more:{'spatialReference':{'wkid':4326},'features':rows,'exceededTransferLimit':more}
  with mock.patch.object(server,'js',side_effect=[{'count':4},page([a,b],True),page([c,d],False)]):
   result=server.overflow_company('Welsh Water','https://example.invalid')
  self.assertEqual([x['status'] for x in result],[1,None,0,None])
  self.assertEqual(result[0]['lat'],51.5);self.assertEqual(result[0]['lon'],-3.2)
  self.assertIsNone(result[0]['time']);self.assertEqual(result[0]['publicationTime'],result[0]['updated'])
  self.assertEqual(result[0]['id'],'Welsh Water:SN1:Asset 1')
  with mock.patch.object(server,'js',side_effect=[{'count':2},page([a],False)]),self.assertRaises(ValueError):
   server.overflow_company('Welsh Water','https://example.invalid')
  with mock.patch.object(server,'js',side_effect=[{'count':1},page([d],False)]),self.assertRaises(ValueError):
   server.overflow_company('Welsh Water','https://example.invalid')
  with mock.patch.object(server,'js',side_effect=[{'count':1},page([feature(1,'Unknown status',stamp(0))],False)]),self.assertRaises(ValueError):
   server.overflow_company('Welsh Water','https://example.invalid')


 def test_partial_power_coverage_and_welsh_known_counts(self):
  import datetime as dt
  at=dt.datetime.now(server.UTC);stamp=at.isoformat();old=(at-dt.timedelta(hours=4)).isoformat()
  self.assertFalse(server.provider_incomplete({'status':'available'}))
  self.assertTrue(server.provider_incomplete({'status':'available','partial':True}))
  self.assertTrue(server.provider_incomplete({'status':'available','reconciliation':{'withheld':2}}))
  self.assertTrue(server.provider_incomplete({'status':'unavailable'}))
  row={'id':'Welsh Water:test','name':'Gauge','company':'Welsh Water','status':1,'time':None,'updated':stamp}
  rows=[row,{**row,'id':'old','updated':old},{**row,'id':'unknown','status':None}]
  server.store('sewage',{'rows':rows,'coverage':{'Welsh Water':{'status':'available','updated':stamp,'monitors':3,'active':2}}})
  f=server.snapshot()['feeds']['sewage']
  self.assertEqual(f['coverage']['Welsh Water']['monitors'],3)
  self.assertEqual(f['coverage']['Welsh Water']['known'],1)
  self.assertEqual(f['coverage']['Welsh Water']['active'],1)
  self.assertEqual(server.broadcast_snapshot({'feeds':{'sewage':f}})['feeds']['sewage']['monitorTotals'],{'monitors':3,'active':1,'stopped':0,'unknown':2})

if __name__=='__main__':unittest.main()
