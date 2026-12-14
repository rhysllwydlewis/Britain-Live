import datetime as dt, unittest
from email.utils import format_datetime
from unittest import mock
import extensions, server
UTC=dt.timezone.utc
def feeds(raw):
    f=extensions.create_feeds(server.js,lambda url:raw,server.rss,server.iso,server.num,server.txt,server.point)
    return f
def incidents(items):
    body=''.join(f'<item><title>{t}</title><description><![CDATA[{d}]]></description><pubDate>{p}</pubDate><guid isPermaLink="false">TWNIIncident{i}</guid></item>' for i,(t,d,p) in enumerate(items))
    return ('<?xml version="1.0"?><rss version="2.0"><channel><title>Trafficwatch NI Incidents</title><link>http://www.trafficwatchni.com/</link><description>x</description>'+body+'</channel></rss>').encode()
class NITrafficTests(unittest.TestCase):
    def test_incidents_preserve_channel_url_and_drop_old_or_cleared(self):
        now=dt.datetime.now(UTC);fresh=format_datetime(now-dt.timedelta(hours=2));old=format_datetime(now-dt.timedelta(days=3))
        raw=incidents([('Belfast - Knockbracken Rd - Closed','Road closed due to an ongoing incident. PSNI in attendance.',fresh),('A26 Crankill Rd REOPENED, Ballymena','The road has now been cleared and reopened.',fresh),('M1 East Bound','Collision',old)])
        rows=feeds(raw)['traffic_ni'][0]()
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]['url'],'https://www.trafficwatchni.com/');self.assertEqual(rows[0]['urlScope'],'feed')
        self.assertTrue(rows[0]['name'].startswith('Belfast'))
    def test_resolution_requires_explicit_completion(self):
        fresh=format_datetime(dt.datetime.now(UTC)-dt.timedelta(hours=1))
        cases=[('A2 Shore Rd - Closed','The road remains closed while debris is being cleared.',True),
               ('M2 Northbound','One lane has reopened but two lanes remain closed.',True),
               ('A101 Magherageery Road, Lisburn','The A101 has now reopened West bound and the Eastbound lanes to reopen shortly.',True),
               ('Ballymena - The A26 Crankill Rd REOPENED, Ballymena','The earlier incident has now been cleared and the road has been reopened.',False),
               ('M1 East Bound','The earlier traffic collision between J10 and J9 has now been CLEARED.',False)]
        for title,desc,kept in cases:
            rows=feeds(incidents([(title,desc,fresh)]))['traffic_ni'][0]()
            self.assertEqual(bool(rows),kept,title)
    def test_only_old_items_is_valid_empty(self):
        old=format_datetime(dt.datetime.now(UTC)-dt.timedelta(days=10))
        self.assertEqual(feeds(incidents([('A','b',old)]))['traffic_ni'][0](),[])
    def test_unofficial_channel_link_rejected(self):
        raw=incidents([('A','b',format_datetime(dt.datetime.now(UTC)))]).replace(b'http://www.trafficwatchni.com/',b'https://example.com/')
        with self.assertRaises(ValueError):feeds(raw)['traffic_ni'][0]()
    def test_roadworks_window(self):
        now=dt.datetime.now(UTC).astimezone(__import__('zoneinfo').ZoneInfo('Europe/London'))
        fmt=lambda d:d.strftime('%H:%M on %a ')+str(d.day)+'th '+d.strftime('%b %Y')
        a,b=now-dt.timedelta(hours=1),now+dt.timedelta(hours=3)
        items=[('B0043, POMEROY ROAD, DONAGHMORE - Lane closure, B0043, POMEROY ROAD',f'<div><p>Roadworks will operate from {fmt(a)} to {fmt(b)}.</p><p>Reason: Reset frame</p></div>'),
               ('B0072, MELMOUNT ROAD, STRABANE - Lane closure, B0072','<p>Roadworks will operate from 09:30 on Tue 9th Feb 2027 to 16:30 on Tue 9th Feb 2027.</p>'),
               ('B0002, PRINCES STREET, DROMORE - Lane closure','<p>Roadworks will operate as follows:- 07:00 - 12:00</p>')]
        body=''.join(f'<item><title>{t}</title><description><![CDATA[{d}]]></description><pubDate>Mon, 14 Dec 2026 12:00:01 GMT</pubDate><guid isPermaLink="false">TWNIRoadwork{i}</guid></item>' for i,(t,d) in enumerate(items))
        raw=('<?xml version="1.0"?><rss version="2.0"><channel><title>Current Roadworks</title><link>http://www.trafficwatchni.com/</link><description>x</description>'+body+'</channel></rss>').encode()
        rows=feeds(raw)['traffic_ni_works'][0]()
        self.assertEqual([r['name'] for r in rows],['B0043, POMEROY ROAD, DONAGHMORE'])
        self.assertEqual(rows[0]['impact'],'Lane closure');self.assertEqual(rows[0]['url'],'https://www.trafficwatchni.com/')
if __name__=='__main__':unittest.main()
