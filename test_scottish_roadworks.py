import datetime as dt
import csv,io,zipfile,unittest
from scottish_roadworks import parse,REQUIRED
from server import iso,num,txt,point
class RoadworksTests(unittest.TestCase):
 def test_daily_phase_identity_and_scope(self):
    at=dt.datetime(2026,12,14,11,tzinfo=dt.timezone.utc);archive=at-dt.timedelta(hours=10)
    row={k:'' for k in REQUIRED}
    row.update(ActivityReference='ABC',LocalReference='LOCAL',PhaseNumber='1',ActivityStatus='In Progress',Category='Major',TrafficImpact='Road Closure',TrafficManagement='Road Closure',StartDateTimeUTC='2026-12-10T10:00:00Z',EndDateTimeUTC='2026-12-16T10:00:00Z',LastUpdatedDateTimeUTC='2026-12-13T10:00:00Z',Street='Test street',Town='Test town',RoadAuthorityName='Test authority',Latitude='56',Longitude='-4')
    f=io.StringIO();writer=csv.DictWriter(f,fieldnames=sorted(REQUIRED));writer.writeheader();writer.writerows([row,row,{**row,'ActivityReference':'OTHER','ActivityStatus':'Proposed'},{**row,'ActivityReference':'EXPIRED','EndDateTimeUTC':'2026-12-13T10:00:00Z'}])
    raw=io.BytesIO()
    with zipfile.ZipFile(raw,'w') as z:z.writestr('CurrentActivities.csv',f.getvalue())
    rows=parse(raw.getvalue(),archive,iso,num,txt,point,at);self.assertEqual(len(rows),1);self.assertEqual(rows[0]['id'],'SRWR:ABC:1');self.assertEqual(rows[0]['archiveAt'],archive.isoformat())
    with self.assertRaises(ValueError):parse(raw.getvalue(),at-dt.timedelta(days=3),iso,num,txt,point,at)
