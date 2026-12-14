import datetime as dt, unittest
import met_warnings as mw
from server import txt, point
UTC=dt.timezone.utc
def ms(d):return int(d.timestamp()*1000)
class WarningTests(unittest.TestCase):
    def setUp(self):
        self.at=dt.datetime(2026,12,14,12,0,tzinfo=UTC)
    def feature(self,**kw):
        a={'GlobalID':'g1','warninglevel':'AMBER','weathertype':'WIND','warningheadline':'Very strong winds','validfromdate':ms(self.at-dt.timedelta(hours=1)),'validtodate':ms(self.at+dt.timedelta(hours=6)),'issuedDate':ms(self.at-dt.timedelta(hours=3)),'affectedAreas':'Northern Ireland: Antrim, Down; Strathclyde: Argyll and Bute'}
        a.update(kw);return {'attributes':a,'centroid':{'x':-6.0,'y':55.0}}
    def test_empty_layer_is_valid_no_warnings(self):
        self.assertEqual(mw.normalize({'features':[]},txt,point,self.at),[])
    def test_service_error_is_failure(self):
        with self.assertRaises(ValueError):mw.normalize({'error':{'code':500}},txt,point,self.at)
        with self.assertRaises(ValueError):mw.normalize({},txt,point,self.at)
    def test_normalizes_unedited_warning(self):
        r=mw.normalize({'features':[self.feature()]},txt,point,self.at)[0]
        self.assertEqual((r['level'],r['hazard'],r['state'],r['headline']),('Amber','Wind','in force','Very strong winds'))
        self.assertEqual(r['nations'],['Scotland','Northern Ireland'])
        self.assertEqual((r['lat'],r['lon']),(55.0,-6.0))
        self.assertTrue(r['issued'].startswith('2026-12-14T09:00'))
    def test_expired_and_upcoming(self):
        rows=mw.normalize({'features':[self.feature(GlobalID='old',validtodate=ms(self.at-dt.timedelta(minutes=1))),self.feature(GlobalID='new',warninglevel='YELLOW',validfromdate=ms(self.at+dt.timedelta(hours=20)),validtodate=ms(self.at+dt.timedelta(hours=30)))]},txt,point,self.at)
        self.assertEqual([r['id'] for r in rows],['NSWWS:new']);self.assertEqual(rows[0]['state'],'upcoming')
        self.assertEqual(mw.current(rows,self.at+dt.timedelta(hours=31)),[])
    def test_unrecognised_records_fail(self):
        with self.assertRaises(ValueError):mw.normalize({'features':[self.feature(warninglevel='PURPLE')]},txt,point,self.at)
        # Mixed expired + uninterpretable must not become an all-clear; mixed valid + uninterpretable must not be partial.
        expired=self.feature(GlobalID='old',validtodate=ms(self.at-dt.timedelta(minutes=1)))
        with self.assertRaises(ValueError):mw.normalize({'features':[expired,self.feature(GlobalID='bad',validtodate=None)]},txt,point,self.at)
        with self.assertRaises(ValueError):mw.normalize({'features':[self.feature(),self.feature(GlobalID='bad',warninglevel='')]},txt,point,self.at)
    def test_londonderry_not_england(self):
        self.assertEqual(mw.nations('Northern Ireland: County Londonderry'),['Northern Ireland'])
        self.assertEqual(mw.nations('London & South East England; Wales'),['England','Wales'])
    def test_licence_cadence(self):
        feeds=mw.create_feed(None,txt,point)
        fn,interval,ttl,source=feeds['weather_warnings']
        self.assertLessEqual(interval,300);self.assertLessEqual(ttl,600)
        self.assertIn('Met Office Weather Warnings',source);self.assertIn('Crown copyright',source)
if __name__=='__main__':unittest.main()
