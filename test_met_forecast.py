import unittest
import datetime as dt
from met_forecast import parse,fresh
from server import iso,num
class METTests(unittest.TestCase):
 def test_units_age_and_partial(self):
    at=dt.datetime(2026,12,14,11,tzinfo=dt.timezone.utc)
    data={'properties':{'meta':{'updated_at':'2026-12-14T09:00:00Z','units':{'air_temperature':'celsius','wind_speed':'m/s','precipitation_amount':'mm'}},'timeseries':[{'time':'2026-12-14T11:00:00Z','data':{'instant':{'details':{'air_temperature':9,'wind_speed':4}},'next_1_hours':{'details':{'precipitation_amount':0.2}}}}]}}
    row=parse(data,('Cardiff',51.48,-3.18),at,iso,num)
    self.assertEqual(row['wind'],8.9);self.assertEqual(row['rain'],.2)
    self.assertTrue(fresh(row,at));self.assertFalse(fresh(row,at+dt.timedelta(hours=4)))
    with self.assertRaises(ValueError):parse(data,('Cardiff',51.48,-3.18),at+dt.timedelta(days=1),iso,num)
    data['properties']['meta']['units']['wind_speed']='mph'
    with self.assertRaises(ValueError):parse(data,('Cardiff',51.48,-3.18),at,iso,num)
