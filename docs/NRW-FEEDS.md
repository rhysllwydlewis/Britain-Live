# Natural Resources Wales feeds

Use one server-side secret per subscription. Do not add keys to GitHub code,
client variables, URLs, or logs.

| Variable | Verified provider operation | Dashboard feed |
| --- | --- | --- |
| NRW_WARNINGS_KEY | GET /floodwarnings/v3/all | flood_nrw |
| NRW_STATIONS_KEY | GET /rivers-and-seas/v1/api/StationData | observations_nrw |
| NRW_OUTLOOK_KEY | GET /floodforecast/v2/summary | outlook_nrw |

All three returned HTTP 200 using the subscriptions in the official NRW portal
on 14 December 2026. The warnings result was an empty GeoJSON FeatureCollection,
monitoring returned recent station data, and the outlook returned dated
commentary. Active non-empty warning fixtures follow the NRW API field
documentation. Warnings, readings and outlook are intentionally separate from EA
totals, modelled data and automatic incident interruptions. No automated NRW
incident interruption is enabled by this change.

Verify the three feeds in /api/live after staging the secrets and deploying this
change. Check publication and observation times, a genuinely empty warning
response versus a failed/unavailable request, and the Floods and Outlook scenes
in the 1920x1080 broadcast before release. Use the official NRW warning service
for safety-critical decisions. The dashboard includes NRW's Open Government
Licence attribution.
