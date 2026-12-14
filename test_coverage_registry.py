import unittest
from coverage_registry import build
class CoverageTests(unittest.TestCase):
    def test_scope_not_incident_count(self):
        data=build({'flood':{'status':'available','rows':[]},'weather':{'status':'available','rows':[{'name':'Belfast'}]},'traffic_ni':{'status':'unavailable'},'powercuts':{'status':'available','coverage':{'National Grid Electricity Distribution':{'status':'available'},'SP Energy Networks':{'status':'not_configured'}}}})
        subjects={r['id']:r['cells'] for r in data['subjects']}
        self.assertEqual(subjects['flood']['England']['state'],'reporting')
        self.assertEqual(subjects['flood']['Wales']['state'],'not_configured')
        self.assertEqual(subjects['weather']['Northern Ireland']['state'],'partial')
        self.assertEqual(subjects['traffic']['Northern Ireland']['state'],'unavailable')
        self.assertEqual(subjects['powercuts']['Wales']['state'],'partial')
        self.assertEqual(subjects['powercuts']['Northern Ireland']['state'],'not_configured')
    def test_stale_group_and_unverified_scope(self):
        data=build({'sewage':{'status':'stale','coverage':{'Welsh Water':{'status':'available'}}},'coastal':{'status':'available'},'traffic_waze':{'status':'available'}})
        subjects={r['id']:r['cells'] for r in data['subjects']}
        self.assertEqual(subjects['sewage']['Wales']['state'],'unavailable')
        self.assertEqual(subjects['traffic']['Scotland']['state'],'not_configured')
        self.assertEqual(subjects['coast']['Scotland']['state'],'not_configured')

    def test_ni_missing_model_samples(self):
        data=build({'weather':{'status':'available','rows':[{'name':'London'}]},'weather_met':{'status':'available','rows':[{'name':'Belfast'}]},'air':{'status':'available','rows':[{'name':'London'}]}})
        rows={r['id']:r['cells']['Northern Ireland'] for r in data['subjects']}
        self.assertEqual(rows['weather']['reportingSites'],['Belfast'])
        self.assertEqual(len(rows['weather']['expectedSites']),8)
        self.assertEqual(rows['air']['state'],'unavailable')
        self.assertEqual(rows['outlook']['state'],'unavailable')
