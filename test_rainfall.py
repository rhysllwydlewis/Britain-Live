import datetime as dt
import unittest
from rainfall import load
from server import iso,num,txt,point
class RainTests(unittest.TestCase):
 def test_schema_freshness_and_units(self):
    at=dt.datetime(2026,12,14,10,tzinfo=dt.timezone.utc)
    base='https://environment.data.gov.uk/flood-monitoring/id/measures/'
    def station(k,**kw):
        return {'stationReference':k,'label':'Gauge '+k,'lat':52,'long':-1,'measures':[{'@id':base+k,'parameter':'rainfall','period':900,'unitName':'mm','valueType':'total',**kw}]}
    stations=[station('a',valueType=None,qualifier='Tipping Bucket Raingauge'),station('b'),station('c',period=3600),station('d')]
    readings=[{'measure':base+k,'dateTime':t,'value':v} for k,t,v in [('a','2026-12-14T09:45:00Z',0),('b','2026-12-14T05:45:00Z',5),('c','2026-12-14T09:45:00Z',2),('d','2026-12-14T09:45:00Z',-1)]]
    def js(u):return {'items':stations if 'id/stations' in u else readings}
    rows=load(js,iso,num,txt,point,at);self.assertEqual([r['id'] for r in rows],['EA-rain:a']);self.assertEqual(rows[0]['value'],0)
    readings.clear()
    with self.assertRaises(ValueError):load(js,iso,num,txt,point,at)
