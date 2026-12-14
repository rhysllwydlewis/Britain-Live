import datetime as dt
import json
import unittest
import server
from seismic import match, evidence, parse_emsc
class SeismicTests(unittest.TestCase):
 def setUp(self):
    self.at=dt.datetime(2026,12,14,10,tzinfo=dt.timezone.utc)
    self.a={'id':'a','time':'2026-12-14T09:00:00+00:00','lat':51.5,'lon':-3.2,'magnitude':2.1}
    self.b={**self.a,'id':'b','time':'2026-12-14T09:00:20+00:00','lat':51.6,'magnitude':2.2,'authority':'BGS'}
 def test_reciprocal_and_ambiguity(self):
    self.assertEqual(match([self.a],[self.b])['a']['id'],'b')
    self.assertEqual(match([self.a,{**self.a,'id':'c'}],[self.b]),{})
    self.assertEqual(match([self.a],[self.b,{**self.b,'id':'c'}]),{})
    self.assertEqual(match([self.a],[{**self.b,'magnitude':4}]),{})
    self.assertEqual(match([self.a],[{**self.b,'lat':55}]),{})
 def test_independent_status(self):
    f={'quake':{'status':'available','rows':[self.a]},'quake_induced':{'status':'available','rows':[self.b]},'quake_emsc':{'status':'stale','rows':[self.b]}}
    e=evidence(f);self.assertEqual(len(e['inducedMatches']),1);self.assertIsNone(e['emscMatches']);self.assertEqual(len(f['quake']['rows']),1)
 def test_catalogue_schema(self):
    f={'type':'Feature','id':'e','geometry':{'type':'Point','coordinates':[-3.2,51.5,5]},'properties':{'time':self.a['time'],'mag':2.1,'magtype':'ml','auth':'BGS','flynn_region':'Wales'}}
    def parse(p):return parse_emsc(json.dumps(p).encode(),server.iso,server.num,server.txt,server.point,self.at)
    self.assertEqual(parse({'type':'FeatureCollection','features':[f]})[0]['id'],'EMSC:e')
    self.assertEqual(parse({'type':'FeatureCollection','features':[]}),[])
    with self.assertRaises(ValueError):parse({'error':'down'})
    with self.assertRaises(ValueError):parse({'type':'FeatureCollection','features':[{'id':'bad'}]})
