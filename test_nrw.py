import datetime as dt
import unittest
from unittest.mock import patch
import nrw
from server import iso, num, txt, point, timestamp_current

AT = dt.datetime(2026, 12, 14, 18, tzinfo=dt.timezone.utc)

class NRWTests(unittest.TestCase):
    def test_empty_warning_is_success_but_bad_payload_is_not(self):
        self.assertEqual(nrw.warnings({'type': 'FeatureCollection', 'features': []}, iso, num, txt, point), [])
        with self.assertRaises(ValueError):
            nrw.warnings({'features': []}, iso, num, txt, point)

    def test_warning_identifiers_severity_and_coordinates(self):
        def feature(code, severity):
            return {'geometry': {'type': 'Point', 'coordinates': [-3, 52]},
                    'properties': {'FWACODE': code, 'SEVERITYVALUE': severity, 'DESCRIPTION': 'Upper river'}}
        body = {'type': 'FeatureCollection', 'features': [feature('A', 3), feature('A', 2), feature('B', 4)]}
        [row] = nrw.warnings(body, iso, num, txt, point)
        self.assertEqual((row['id'], row['severity'], row['lat'], row['lon']), ('NRW:A', 2, 52, -3))

    def test_station_requires_fresh_observation_preserves_zero(self):
        fresh = {'parameter': 1, 'paramNameEN': 'Rainfall', 'units': 'mm', 'latestValue': 0, 'latestTime': '2026-12-14T17:45:00Z'}
        row = {'stationId': 1000, 'nameEN': 'Ruthin', 'latitude': 53.11, 'longitude': -3.29,
               'statusEN': 'Online', 'parameters': [fresh, {**fresh, 'parameter': 2, 'latestTime': '2026-12-14T12:00:00Z'}]}
        [result] = nrw.observations([row], iso, num, txt, point, timestamp_current, AT)
        self.assertEqual((result['value'], result['parameter'], result['stationId']), (0, 'Rainfall', '1000'))
        with self.assertRaises(ValueError):
            nrw.observations([row], iso, num, txt, point, timestamp_current, AT + dt.timedelta(hours=3))

    def test_forecast_issue_time_and_no_image_republication(self):
        body = {'IssueDate': '12/14/2026 10:30:00 AM', 'Summary_en': 'Very low flood risk.', 'DayOneImage': 'asset'}
        [result] = nrw.outlook(body, txt, timestamp_current, AT)
        self.assertEqual(result['time'], '2026-12-14T10:30:00+00:00')
        self.assertNotIn('DayOneImage', result)
        with self.assertRaises(ValueError):
            nrw.outlook(body, txt, timestamp_current, AT + dt.timedelta(days=3))

    def test_separate_secrets_and_no_unconfigured_pollers(self):
        with patch.dict('os.environ', {'NRW_WARNINGS_KEY': 'fixture'}, clear=True):
            feeds = nrw.create_feeds(iso, num, txt, point, timestamp_current)
            self.assertEqual(list(feeds), ['flood_nrw'])
            with patch('nrw.keyed_json', return_value={'type': 'FeatureCollection', 'features': []}) as get:
                self.assertEqual(feeds['flood_nrw'][0](), [])
                get.assert_called_once_with('/floodwarnings/v3/all', 'fixture')
