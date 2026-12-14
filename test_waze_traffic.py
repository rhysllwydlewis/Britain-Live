import datetime as dt
import unittest
from unittest.mock import patch
import server
import waze_traffic as w

class WazeTrafficTests(unittest.TestCase):
    def setUp(self):
        self.now=dt.datetime.now(dt.timezone.utc)
        self.env={'WAZE_PUBLIC_BROADCAST_APPROVED':'1','WAZE_PARTNER_FEED_URL':'https://www.waze.com/partnerhub-api/partners/123/waze-feeds/test-token?format=2'}
        self.alert={'uuid':'one','type':'ACCIDENT','country':'UK','location':{'x':-3.2,'y':51.5},'pubMillis':int(self.now.timestamp()*1000),'street':'A470','city':'Cardiff','reliability':8,'confidence':3,'reportDescription':'private free text','reportBy':'private name'}
    def parse(self,payload):
        return w.parse_alerts(payload,server.iso,server.num,server.txt,server.point,self.now)
    def test_permission_and_url(self):
        self.assertIsNone(w.configured_url({}))
        self.assertIsNone(w.configured_url({'WAZE_PARTNER_FEED_URL':self.env['WAZE_PARTNER_FEED_URL']}))
        self.assertIsNone(w.configured_url({**self.env,'WAZE_PARTNER_FEED_URL':'https://www.waze.com.evil.example/partnerhub-api/partners/123/waze-feeds/test-token'}))
        self.assertIn('fa=false',w.configured_url(self.env))
        self.assertEqual(w.create_feed(None,None,None,None,None,{}),{})
    def test_data_and_privacy(self):
        rows=self.parse({'alerts':[self.alert,self.alert,{**self.alert,'uuid':'outside','country':'IE'},{**self.alert,'uuid':'partner','reportByMunicipalityUser':True}]})
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]['lat'],51.5)
        self.assertIn('A470',rows[0]['name'])
        self.assertIn('not independently confirmed',rows[0]['detail'])
        self.assertNotIn('private',str(rows))
        self.assertEqual(self.parse({'alerts':[]}),[])
    def test_expiry_and_schema(self):
        self.assertEqual(self.parse({'alerts':[{**self.alert,'pubMillis':int((self.now-dt.timedelta(hours=3)).timestamp()*1000)}]}),[])
        for payload in ({'error':'no'}, {'alerts':[{'uuid':'bad'}]}, {'alerts':[{**self.alert,'location':None}]}):
            with self.assertRaises(ValueError):self.parse(payload)
    def test_secret_not_in_error(self):
        def fail(url):raise RuntimeError(url)
        fn=w.create_feed(fail,server.iso,server.num,server.txt,server.point,self.env)['traffic_waze'][0]
        with self.assertRaises(w.PartnerFetchError) as ctx:fn()
        self.assertNotIn('test-token',str(ctx.exception))
if __name__=='__main__':unittest.main()
