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
    def test_wind_and_clock_change(self):
        now=dt.datetime(2026,7,14,10,15,tzinfo=UTC)
        a={'Region':'NI','FieldName':'WIND_ACTUAL','Effective_Date':'14-Jul-2026 11:00','Value':700}
        self.assertEqual(parse({'Rows':[a]},'wind',num,now)[0]['time'],'2026-07-14T10:00:00+00:00')
        self.assertIsNone(local_timestamp('25-Oct-2026 01:30'))
        self.assertIsNone(local_timestamp('29-Mar-2026 01:30'))
