"""Met Office National Severe Weather Warning Service (NSWWS) — UK-wide official warnings.

Source: public Met Office ArcGIS feature service listed on
https://www.metoffice.gov.uk/services/data/external-data-channels (public beta; the
Met Office does not offer support for this access route — the supported route is
the Weather DataHub, which remains on the owner registration checklist).
Item 3f33c180f82a460ebc6f241d68841cd7: "this layer only shows live warnings, so it
will be empty when no warnings are active". An empty, well-formed response is
therefore a valid "no warnings in force" state; a failed request is not.

Licence: NSWWS Open Licence. Attribution "Met Office Weather Warnings" and
"© Crown copyright <year>, Met Office"; show issue time; average redistribution
delay under five minutes and never over ten; display a delay disclaimer pointing
to the Met Office site; no implied endorsement. Warning text is never edited.
"""
import datetime as dt
from urllib.parse import urlencode

UTC = dt.timezone.utc
SERVICE = ('https://services.arcgis.com/Lq3V5RFuTBC9I7kv/arcgis/rest/services/'
           'Met_Office_National_Severe_Weather_Warning_Service_Live/FeatureServer/0')
WARNINGS_PAGE = 'https://weather.metoffice.gov.uk/warnings-and-advice/uk-warnings'
POLL_SECONDS = 120          # licence: average delay < 5 minutes
MAX_AGE_SECONDS = 600       # licence: never more than 10 minutes
LEVELS = {'RED': 3, 'AMBER': 2, 'YELLOW': 1}
FIELDS = ('OBJECTID,GlobalID,weathertype,warninglevel,warningheadline,validfromdate,validtodate,'
          'issuedDate,warningVersion,warningLikelihood,warningImpact,affectedAreas,modifiedDateString')
# NSWWS warning regions → nation. Matching is on the provider's own region names.
REGION_NATION = (
    ('northern ireland', 'Northern Ireland'),
    ('orkney', 'Scotland'), ('shetland', 'Scotland'), ('highland', 'Scotland'), ('eilean siar', 'Scotland'),
    ('grampian', 'Scotland'), ('tayside', 'Scotland'), ('fife', 'Scotland'), ('strathclyde', 'Scotland'),
    ('lothian', 'Scotland'), ('borders', 'Scotland'), ('south west scotland', 'Scotland'), ('scotland', 'Scotland'),
    ('central', 'Scotland'), ('wales', 'Wales'),
    ('north west england', 'England'), ('north east england', 'England'), ('yorkshire', 'England'),
    ('midlands', 'England'), ('east of england', 'England'), ('london & south east', 'England'),
    ('south east england', 'England'), ('south west england', 'England'), ('england', 'England'))
NATIONS = ('England', 'Wales', 'Scotland', 'Northern Ireland')


def _epoch(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        return dt.datetime.fromtimestamp(value / 1000, UTC).isoformat()
    except (OverflowError, OSError, ValueError):
        return None


def nations(text):
    low = (text or '').lower()
    return [n for n in NATIONS if any(key in low and nation == n for key, nation in REGION_NATION)]


def normalize(payload, txt, point, at=None):
    at = at or dt.datetime.now(UTC)
    if not isinstance(payload, dict) or 'error' in payload:
        raise ValueError('NSWWS service error')
    features = payload.get('features')
    if not isinstance(features, list):
        raise ValueError('NSWWS response missing features array')
    out = {}
    unrecognised = 0
    for feature in features:
        a = (feature or {}).get('attributes') if isinstance(feature, dict) else None
        if not isinstance(a, dict):
            unrecognised += 1
            continue
        level = str(a.get('warninglevel') or '').strip().upper()
        ident = txt(a.get('GlobalID') or a.get('OBJECTID'))
        valid_from, valid_to, issued = _epoch(a.get('validfromdate')), _epoch(a.get('validtodate')), _epoch(a.get('issuedDate'))
        if level not in LEVELS or not ident or not valid_to:
            unrecognised += 1
            continue
        if dt.datetime.fromisoformat(valid_to) <= at:
            continue  # expired warnings are never shown as in force
        hazard = txt(a.get('weathertype')).title() or 'Weather'
        areas = txt(a.get('affectedAreas'))
        c = feature.get('centroid') or {}
        p = point(c.get('y'), c.get('x')) if isinstance(c, dict) else {}
        started = valid_from is not None and dt.datetime.fromisoformat(valid_from) <= at
        out[ident] = {**p, 'id': 'NSWWS:' + ident, 'name': level.title() + ' warning · ' + hazard,
                      'level': level.title(), 'rank': LEVELS[level], 'hazard': hazard,
                      'headline': txt(a.get('warningheadline'))[:400], 'areas': areas[:600],
                      'nations': nations(areas), 'validFrom': valid_from, 'validTo': valid_to,
                      'issued': issued, 'time': issued or valid_from, 'state': 'in force' if started else 'upcoming',
                      'version': txt(a.get('warningVersion')), 'likelihood': txt(a.get('warningLikelihood')),
                      'impact': txt(a.get('warningImpact')), 'url': WARNINGS_PAGE}
    if unrecognised:
        # Never publish a partial picture: one uninterpretable warning makes the whole response unusable.
        raise ValueError(f'{unrecognised} unrecognised NSWWS record(s)')
    return sorted(out.values(), key=lambda r: (-r['rank'], r['validFrom'] or '', r['id']))


def create_feed(js, txt, point):
    def load():
        query = urlencode({'where': '1=1', 'outFields': FIELDS, 'returnGeometry': 'false', 'returnCentroid': 'true',
                           'outSR': 4326, 'resultRecordCount': 500, 'f': 'json'})
        return normalize(js(SERVICE + '/query?' + query), txt, point)
    source = ('Met Office Weather Warnings · © Crown copyright ' + str(dt.datetime.now(UTC).year) +
              ', Met Office · NSWWS Open Licence · delays possible, latest at metoffice.gov.uk')
    return {'weather_warnings': (load, POLL_SECONDS, MAX_AGE_SECONDS, source)}


def current(rows, at=None):
    at = at or dt.datetime.now(UTC)
    return [r for r in rows or [] if r.get('validTo') and dt.datetime.fromisoformat(r['validTo']) > at]
