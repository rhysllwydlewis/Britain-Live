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
        # V3.6: tide gauges now counted per nation; a configured gauge feed with no rows is Offline, not Missing.
        self.assertEqual(subjects['coast']['Scotland']['state'],'unavailable')

    def test_ni_missing_model_samples(self):
        data=build({'weather':{'status':'available','rows':[{'name':'London'}]},'weather_met':{'status':'available','rows':[{'name':'Belfast'}]},'air':{'status':'available','rows':[{'name':'London'}]}})
        rows={r['id']:r['cells']['Northern Ireland'] for r in data['subjects']}
        self.assertEqual(rows['weather']['reportingSites'],['Belfast'])
        self.assertEqual(len(rows['weather']['expectedSites']),8)
        self.assertEqual(rows['air']['state'],'unavailable')
        self.assertEqual(rows['outlook']['state'],'unavailable')

    def test_weather_warnings_scope(self):
        rows={r['id']:r['cells'] for r in build({'weather_warnings':{'status':'available','rows':[]}})['subjects']}
        self.assertEqual({rows['warnings'][n]['state'] for n in rows['warnings']},{'reporting'})
        rows={r['id']:r['cells'] for r in build({'weather_warnings':{'status':'stale','rows':None}})['subjects']}
        self.assertEqual(rows['warnings']['Northern Ireland']['state'],'unavailable')
        rows={r['id']:r['cells'] for r in build({})['subjects']}
        self.assertEqual(rows['warnings']['Wales']['state'],'not_configured')

    def test_ni_flood_warning_not_applicable(self):
        rows={r['id']:r['cells'] for r in build({'flood':{'status':'available','rows':[]}})['subjects']}
        self.assertEqual(rows['flood']['Northern Ireland']['state'],'not_applicable')
        self.assertEqual(rows['gauges']['Northern Ireland']['state'],'not_configured')

    def test_tide_gauges_by_nation(self):
        rows={r['id']:r['cells'] for r in build({'coastal':{'status':'available','rows':[{'name':'Bangor'},{'name':'Jersey'},{'name':'Lerwick'}]},'marine':{'status':'available','rows':[]}})['subjects']}
        self.assertEqual(rows['coast']['Northern Ireland']['reportingSites'],['Bangor'])
        self.assertEqual(len(rows['coast']['Northern Ireland']['expectedSites']),2)
        self.assertEqual(rows['coast']['Scotland']['reportingSites'],['Lerwick'])
        self.assertEqual(rows['coast']['Wales']['reportingSites'],[])
        self.assertNotIn('Jersey',sum((rows['coast'][n]['expectedSites'] for n in rows['coast']),[]))
        self.assertEqual(sum(len(rows['coast'][n]['expectedSites']) for n in rows['coast']),41)
