import datetime as dt, os, unittest, unittest.mock as mock, tempfile, operations, extensions, server
class OperationsTests(unittest.TestCase):
 def test_token_and_control(self):
  with mock.patch.dict(os.environ,{'OPS_TOKEN':'x'*40}):
   self.assertFalse(operations.authorized('Bearer wrong'));self.assertTrue(operations.authorized('Bearer '+'x'*40))
   with self.assertRaises(ValueError):operations.set_control({'scene':'unknown','seconds':30})
   with self.assertRaises(ValueError):operations.set_control({'scene':'weather','seconds':301})
   self.assertEqual(operations.set_control({'scene':'weather','seconds':30})['scene'],'weather')
   self.assertIsNone(operations.set_control({'scene':None})['scene'])
 def test_rotation_mode(self):
  self.assertEqual(operations.set_control({'mode':'fixed'})['mode'],'fixed')
  self.assertEqual(operations.set_control({'scene':'weather','seconds':30})['mode'],'fixed')
  self.assertEqual(operations.set_control({'scene':None,'mode':'adaptive'})['mode'],'adaptive')
  with self.assertRaises(ValueError):operations.set_control({'mode':'unknown'})
 def test_expiry(self):
  operations.set_control({'scene':'energy','seconds':15})
  with mock.patch.object(operations.time,'time',return_value=operations.CONTROL['until']+1):self.assertIsNone(operations.control()['scene'])
  operations.set_control({'scene':None})
 def test_coast(self):
  raw={'items':[{'stationReference':'a','label':'Gauge','lat':51.5,'long':-3.0,'measures':{'unitName':'mAOD','latestReading':{'dateTime':server.now(),'value':-1.5}}}]}
  fn=extensions.create_feeds(lambda u:raw,lambda u:b'',server.rss,server.iso,server.num,server.txt,server.point)['coastal'][0]
  self.assertEqual(fn()[0]['value'],-1.5)
  raw['items'][0]['measures']['unitName']='m'
  with self.assertRaises(ValueError):fn()
 def test_coast_preserves_verified_inline_on_fallback_error(self):
  stamp=server.now()
  station={'stationReference':'a','label':'Gauge','lat':51.5,'long':-3.0,'measures':{'unitName':'mAOD','latestReading':{'dateTime':stamp,'value':1.25}}}
  def js(url):
   if 'id/stations' in url:return {'items':[station,{}, {},{}]}
   raise TimeoutError('Optional fallback unavailable')
  fn=extensions.create_feeds(js,lambda u:b'',server.rss,server.iso,server.num,server.txt,server.point)['coastal'][0]
  self.assertEqual(fn()[0]['value'],1.25)
 def test_english_levels(self):
  stamp=server.now();old=(dt.datetime.now(server.UTC)-dt.timedelta(hours=3)).isoformat()
  base='https://environment.data.gov.uk/flood-monitoring/id/measures/'
  def station(k,**kw):
   return {'stationReference':k,'label':'Gauge '+k,'lat':52.5,'long':-1.5,'measures':{'@id':base+k,'parameter':'level','qualifier':'Stage','unitName':'mASD'},**kw}
  stations=[station('a'),station('b'),station('c',isTidal=True),station('d',lat=None),station('e')]
  readings=[{'measure':base+k,'dateTime':t,'value':v} for k,t,v in [('a',stamp,-.4),('a',old,9),('b',old,2),('c',stamp,3),('d',stamp,4),('e',stamp,'NaN')]]
  def js(url):return {'items':stations if 'id/stations' in url else readings}
  fn=extensions.create_feeds(js,lambda u:b'',server.rss,server.iso,server.num,server.txt,server.point)['english_levels'][0]
  rows=fn();self.assertEqual([r['id'] for r in rows],['EA:a']);self.assertEqual(rows[0]['value'],-.4);self.assertEqual(rows[0]['unit'],'mASD')
  readings.clear()
  with self.assertRaises(ValueError):fn()
 def test_english_level_snapshot_expiry(self):
  now=dt.datetime.now(server.UTC)
  with mock.patch.object(server,'STATE',{'english_levels':{'rows':[{'id':'EA:old','time':(now-dt.timedelta(hours=3)).isoformat(),'value':1}],'fetchedAt':now.isoformat(),'source':'EA','error':None}}):
   f=server.snapshot()['feeds']['english_levels']
   self.assertEqual(f['status'],'stale');self.assertEqual(f['rows'],[]);self.assertIsNone(f['count'])
 def test_traffic(self):
  raw=b'<rss><channel><item><title>Road closure</title><guid>one</guid><description>Test notice</description></item></channel></rss>'
  fn=extensions.create_feeds(lambda u:{},lambda u:raw,server.rss,server.iso,server.num,server.txt,server.point)['traffic'][0]
  row=fn()[0];self.assertEqual(row['name'],'Road closure');self.assertNotIn('lat',row)
 def test_repd(self):
  raw=b'Ref ID,Site Name,Technology Type,Installed Capacity (MWelec),Development Status (short),X-coordinate,Y-coordinate,Country\n1,Example Wind,Wind Onshore,50,Operational,400000,300000,England\n2,Future Wind,Wind Onshore,60,Under Construction,400000,300000,England\n'
  fn=extensions.create_feeds(lambda u:{},lambda u:raw,server.rss,server.iso,server.num,server.txt,server.point)['energy_sites'][0]
  rows=fn();self.assertEqual(len(rows),1);self.assertAlmostEqual(rows[0]['lon'],-2,places=1);self.assertGreater(rows[0]['lat'],52)
 def test_cap_and_marine(self):
  self.assertLessEqual(len(operations.SCENES),10)
  raw=[{'current':{'time':server.now(),'wave_height':1.5,'wave_period':8,'wave_direction':240}} for _ in extensions.SEA_SITES]
  fn=extensions.create_feeds(lambda u:raw,lambda u:b'',server.rss,server.iso,server.num,server.txt,server.point)['marine'][0]
  self.assertEqual(len(fn()),10)
  raw[0]['current']['wave_height']=-1
  self.assertEqual(len(fn()),9)
 def test_ni_links(self):
  # V3.6: NI notices need a current pubDate (feed retains old/cleared notices).
  from email.utils import format_datetime
  pub=('<pubDate>'+format_datetime(dt.datetime.now(server.UTC))+'</pubDate>').encode()
  raw=b'<rss><channel><item><title>Notice</title>'+pub+b'<guid>one</guid><link>https://trafficwatchni.com/twni/traffic-news</link></item></channel></rss>'
  fn=extensions.create_feeds(lambda u:{},lambda u:raw,server.rss,server.iso,server.num,server.txt,server.point)['traffic_ni'][0]
  self.assertEqual(fn()[0]['nation'],'Northern Ireland')
  self.assertTrue(fn()[0]['url'].startswith('https://trafficwatchni.com/'))
  raw=raw.replace(b'https://trafficwatchni.com/',b'http://trafficwatchni.com/')
  self.assertEqual(fn()[0]['url'],'https://trafficwatchni.com/twni/traffic-news')
  raw=raw.replace(b'http://trafficwatchni.com/',b'http://trafficwatchni.com.evil.example/')
  with self.assertRaises(ValueError):fn()
 def test_ni_guid_permalink(self):
  from email.utils import format_datetime
  pub=('<pubDate>'+format_datetime(dt.datetime.now(server.UTC))+'</pubDate>').encode()
  raw=b'<rss><channel><item><title>Notice</title>'+pub+b'<guid>https://trafficwatchni.com/twni/traffic-news</guid></item></channel></rss>'
  fn=extensions.create_feeds(lambda u:{},lambda u:raw,server.rss,server.iso,server.num,server.txt,server.point)['traffic_ni'][0]
  self.assertEqual(fn()[0]['url'],'https://trafficwatchni.com/twni/traffic-news')
  raw=raw.replace(b'<guid>',b'<guid isPermaLink="false">')
  with self.assertRaises(ValueError):fn()
  raw=raw.replace(b' isPermaLink="false"',b'').replace(b'trafficwatchni.com/',b'trafficwatchni.com.evil.example/')
  with self.assertRaises(ValueError):fn()
 def test_scottish_overflow(self):
  now=dt.datetime.now(server.UTC);stamp=now.isoformat();old=(now-dt.timedelta(hours=4)).isoformat();start=(now-dt.timedelta(minutes=30)).isoformat()
  row={'ASSET_ID':'a','ASSET_NAME':'Example','RECEIVING_WATER':'River','OVERFLOW_STATUS_ID':'13','OVERFLOW_START_DATETIME':start,'OVERFLOW_END_DATETIME':'','LAST_TRANSMITTED_DATETIME':stamp,'DISCHARGE_OVERFLOW_LOCATION_LATITUDE':'55.6','DISCHARGE_OVERFLOW_LOCATION_LONGITUDE':'-4.5'}
  payload={'results':[row,{**row,'ASSET_ID':'b','OVERFLOW_STATUS_ID':'14'},{**row,'ASSET_ID':'c','OVERFLOW_STATUS_ID':'16'},{**row,'ASSET_ID':'d','LAST_TRANSMITTED_DATETIME':old},{**row,'ASSET_ID':'e','OVERFLOW_END_DATETIME':stamp}]}
  rows=server.normalize_scottish_overflow(payload,now);self.assertEqual([r['status'] for r in rows],[1,0,None,None,None]);self.assertEqual(rows[0]['company'],'Scottish Water');self.assertEqual(rows[0]['name'],'River')
  with self.assertRaises(ValueError):server.normalize_scottish_overflow({'results':[{**row,'LAST_TRANSMITTED_DATETIME':old}]},now)
 def test_rate_limit_backoff_and_worker_health(self):
  self.assertEqual(server.rate_limit_delay(900,1),900)
  self.assertEqual(server.rate_limit_delay(900,3),3600)
  self.assertEqual(server.rate_limit_delay(900,1,'7200'),7200)
  with mock.patch.object(operations,'POLL',{}):
   operations.started('slow')
   operations.POLL['slow']['startedAt']-=200
   operations.scheduled('due',-180)
   h=operations.worker_health()
   self.assertIn('slow',h['slow']);self.assertIn('due',h['overdue'])
 def test_telemetry(self):
  with tempfile.TemporaryDirectory() as d,mock.patch.dict(os.environ,{'DATA_DIR':d,'NO_POLL':'0','DISABLE_CACHE':'0'}):
   operations.started('test');operations.finished('test',True,35,1,2)
   self.assertEqual(operations.report({'feeds':{'test':{'status':'available'}}})['last24h']['test']['successful'],1)
