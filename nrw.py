"""Natural Resources Wales data, kept separate from EA notices and model output."""
import datetime as dt
import json
import os
import urllib.request as req
from zoneinfo import ZoneInfo

BASE = 'https://api.naturalresources.wales'
SOURCE = 'Contains Natural Resources Wales information © Natural Resources Wales and Database Right. All rights Reserved.'
PATHS = {
    'flood_nrw': ('NRW_WARNINGS_KEY', '/floodwarnings/v3/all', 300, 1200, 'Wales flood warnings'),
    'observations_nrw': ('NRW_STATIONS_KEY', '/rivers-and-seas/v1/api/StationData', 900, 2700, 'Wales observed river, rainfall and sea readings'),
    'outlook_nrw': ('NRW_OUTLOOK_KEY', '/floodforecast/v2/summary', 1800, 7200, 'Wales five-day flood outlook'),
}

class NoRedirect(req.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def keyed_json(path, key):
    request = req.Request(BASE + path, headers={
        'Ocp-Apim-Subscription-Key': key,
        'Accept': 'application/json, application/geo+json',
        'User-Agent': 'BritainLiveBroadcast/1.5',
    })
    with req.build_opener(NoRedirect).open(request, timeout=18) as response:
        raw = response.read(12_000_001)
        if len(raw) > 12_000_000:
            raise ValueError('NRW response exceeded size limit')
        return json.loads(raw)

def warnings(payload, iso, num, txt, point):
    if not isinstance(payload, dict) or payload.get('type') != 'FeatureCollection' or not isinstance(payload.get('features'), list):
        raise ValueError('Expected NRW flood-warning FeatureCollection')
    rows = {}
    for feature in payload['features']:
        if not isinstance(feature, dict) or not isinstance(feature.get('properties'), dict):
            raise ValueError('Malformed NRW flood-warning feature')
        fields = feature['properties']
        identity = txt(fields.get('FWACODE'))
        severity = num(fields.get('SEVERITYVALUE'))
        if not identity or severity not in (1, 2, 3, 4):
            raise ValueError('Unrecognised NRW flood-warning identity or severity')
        if severity == 4:
            continue
        geometry = feature.get('geometry')
        coords = geometry.get('coordinates') if isinstance(geometry, dict) and geometry.get('type') == 'Point' else None
        position = point(coords[1], coords[0]) if isinstance(coords, list) and len(coords) >= 2 else {}
        stamp = iso(fields.get('SEVERITY_CHANGED')) or iso(fields.get('TIMERAISED'))
        item = dict(position, id='NRW:' + identity, name=txt(fields.get('DESCRIPTION'))[:120] or identity,
                    detail=txt(fields.get('SEVERITY'))[:80], severity=int(severity), time=stamp)
        if item['id'] not in rows or (int(severity), stamp or '') < (rows[item['id']]['severity'], rows[item['id']]['time'] or ''):
            rows[item['id']] = item
    return sorted(rows.values(), key=lambda row: (row['severity'], row['name']))

def observations(payload, iso, num, txt, point, current, at=None):
    if not isinstance(payload, list) or not payload:
        raise ValueError('Expected NRW station inventory with readings')
    out = {}
    for station in payload:
        if not isinstance(station, dict) or txt(station.get('statusEN')).lower() != 'online':
            continue
        station_id = txt(station.get('stationId') or station.get('location'))
        position = point(station.get('latitude'), station.get('longitude'))
        parameters = station.get('parameters')
        if not position or not station_id or not isinstance(parameters, list):
            continue
        for p in parameters:
            if not isinstance(p, dict):
                continue
            identity, name, unit = txt(p.get('parameter')), txt(p.get('paramNameEN')), txt(p.get('units'))
            stamp, value = iso(p.get('latestTime')), num(p.get('latestValue'))
            if not identity or not name or not unit or value is None or not current(stamp, 7200, at):
                continue
            key = f'NRW:{station_id}:{identity}'
            row = dict(position, id=key, stationId=station_id, name=txt(station.get('nameEN'))[:100] or station_id,
                       time=stamp, value=value, unit=unit[:24], parameter=name[:45])
            if key not in out or stamp > out[key]['time']:
                out[key] = row
    if not out:
        raise ValueError('No fresh NRW station readings')
    return sorted(out.values(), key=lambda r: (r['time'], r['id']), reverse=True)

def outlook(payload, txt, current, at=None):
    try:
        local = dt.datetime.strptime(payload['IssueDate'], '%m/%d/%Y %I:%M:%S %p')
        zone = ZoneInfo('Europe/London')
        if local.replace(tzinfo=zone, fold=0).utcoffset() != local.replace(tzinfo=zone, fold=1).utcoffset():
            raise ValueError('Ambiguous issue time')
        stamp = local.replace(tzinfo=zone).astimezone(dt.timezone.utc).isoformat()
        summary = txt(payload['Summary_en'])
    except (KeyError, ValueError, TypeError):
        raise ValueError('Invalid NRW outlook issue time or summary') from None
    if not summary or not current(stamp, 172800, at):
        raise ValueError('Missing or outdated NRW outlook')
    # Do not republish the large base64 images or conflate forecast with warnings.
    return [{'id': 'NRW:outlook', 'time': stamp, 'name': 'Wales', 'summary': summary[:1200]}]

def create_feeds(iso, num, txt, point, current):
    parse = {
        'flood_nrw': lambda body: warnings(body, iso, num, txt, point),
        'observations_nrw': lambda body: observations(body, iso, num, txt, point, current),
        'outlook_nrw': lambda body: outlook(body, txt, current),
    }
    out = {}
    for name, (env, path, frequency, ttl, label) in PATHS.items():
        key = os.getenv(env, '').strip()
        if key:
            out[name] = (lambda path=path, key=key, parser=parse[name]: parser(keyed_json(path, key)),
                         frequency, ttl, label + ' · ' + SOURCE)
    return out
