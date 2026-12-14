import datetime as dt
import unittest
from ni_grid import parse,local_timestamp
from server import num
UTC=dt.timezone.utc
class NITests(unittest.TestCase):
    def test_actual_ni_only(self):
        now=dt.datetime(2026,12,14,10,15,tzinfo=UTC)
        a={'Region':'NI','FieldName':'SYSTEM DEMAND','EffectiveTime':'14-Dec-2026 10:00:00','value':1400}
        rows=parse({'Rows':[a,{**a,'Region':'ALL','value':9999},{**a,'EffectiveTime':'14-Dec-2026 11:00:00'},{**a,'FieldName':'DEMAND FORECAST'}]},'demand',num,now)
        self.assertEqual(len(rows),1);self.assertEqual(rows[0]['value'],1400)
        self.assertEqual(rows[0]['unit'],'MW')
        with self.assertRaises(ValueError):parse({'Rows':[a,{**a,'value':1500}]},'demand',num,now)
        with self.assertRaises(ValueError):parse({'Rows':[a]},'demand',num,now+dt.timedelta(hours=2))
    def test_current_dashboard_schema(self):
        now=dt.datetime(2026,12,14,13,8,tzinfo=UTC)
        rows=[{'EffectiveTime':'14-Dec-2026 12:45:00','FieldName':'SYSTEM_DEMAND','Region':'NI','Value':1115},{'EffectiveTime':'14-Dec-2026 13:00:00','FieldName':'SYSTEM_DEMAND','Region':'NI','Value':1102},{'EffectiveTime':'14-Dec-2026 23:45:00','FieldName':'SYSTEM_DEMAND','Region':'NI','Value':None}]
        out=parse({'Rows':rows},'demand',num,now);self.assertEqual([r['value'] for r in out],[1115,1102]);self.assertEqual(out[-1]['time'],'2026-12-14T13:00:00+00:00')
        gen=parse({'Rows':[{'EffectiveTime':'14-Dec-2026 13:00:00','FieldName':'GEN_EXP','Region':'NI','Value':1136}]},'generation',num,now)
        self.assertEqual(gen[0]['value'],1136)
        with self.assertRaises(ValueError):parse({'error':'Upstream unavailable'},'wind',num,now)
        with self.assertRaises(ValueError):parse({'Rows':rows},'generation',num,now)
    def test_feed_urls_use_current_dashboard(self):
        from ni_grid import create_feeds
        seen=[]
        feeds=create_feeds(lambda u:seen.append(u) or {'Rows':[]},num)
        self.assertEqual(set(feeds),{'energy_ni_demand','energy_ni_generation','energy_ni_wind'})
        for k in feeds:
            with self.assertRaises(ValueError):feeds[k][0]()
        self.assertTrue(all(u.startswith('https://www.smartgriddashboard.com/api/chart/?region=NI&') for u in seen))
        self.assertTrue(any('areas=generationactual' in u for u in seen))
    def test_midnight_lookback(self):
        import ni_grid
        from unittest import mock
        now=dt.datetime(2026,12,15,0,5,tzinfo=UTC)
        today={'Rows':[{'EffectiveTime':'15-Dec-2026 00:00:00','FieldName':'SYSTEM_DEMAND','Region':'NI','Value':None}]}
        yesterday={'Rows':[{'EffectiveTime':'14-Dec-2026 23:45:00','FieldName':'SYSTEM_DEMAND','Region':'NI','Value':640}]}
        seen=[]
        def js(u):seen.append(u);return today if '15-Dec-2026' in u else yesterday
        class FakeDT(dt.datetime):
            @classmethod
            def now(cls,tz=None):return now
        with mock.patch.object(ni_grid.dt,'datetime',FakeDT):
            rows=ni_grid.create_feeds(js,num)['energy_ni_demand'][0]()
        self.assertEqual(rows[-1]['value'],640);self.assertEqual(len(seen),2);self.assertIn('14-Dec-2026',seen[1])
    def test_wind_and_clock_change(self):
        now=dt.datetime(2026,7,14,10,15,tzinfo=UTC)
        a={'Region':'NI','FieldName':'WIND_ACTUAL','Effective_Date':'14-Jul-2026 11:00','Value':700}
        self.assertEqual(parse({'Rows':[a]},'wind',num,now)[0]['time'],'2026-07-14T10:00:00+00:00')
        self.assertIsNone(local_timestamp('25-Oct-2026 01:30'))
        self.assertIsNone(local_timestamp('29-Mar-2026 01:30'))
