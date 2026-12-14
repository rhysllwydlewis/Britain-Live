# Britain Live — V1.9 Operations & extended coverage

Non-commercial, UK-focused 16:9 automated environmental dashboard. No runtime dependency installation; optional external radar tiles are enabled by default. Bundled dark vector basemap with GSHHG coastline and ONS 2022 administrative boundaries. Python 3.12+ standard library; browser Canvas and CSS. Not an official emergency alert service.

## Mandatory visual acceptance standard

**The working broadcast must match or exceed the original design renders before it is considered finished.** The V1.6 launch candidate has passed the full 1080p integration suite and genuine data-provider checks. See the [current release record](docs/RELEASE-V16.md) for exact tested revisions; target OBS/Railway acceptance remains separate. See the current [launch runbook](docs/LAUNCH-RUNBOOK.md). All contributors and coding agents must read [the visual acceptance specification](docs/VISUAL-ACCEPTANCE.md) before making changes. Verify against actual 1080p browser screenshots and continuous animation, not generated mock-ups or backend tests alone.


[View all original reference renders](renders/) · [Primary visual benchmark](renders/clean-dashboard-original.png)

![Original design benchmark — illustrative data](renders/clean-dashboard-original.png)

## Category identity — V2.5

Ten muted pastel category accents, a title-free category strip with scheduler-driven progress under the active category, and a restrained yellow NEW INCIDENT overlay with category, plain-language incident description and its own progress indicator. Every incident returns to the saved broadcast scene and elapsed time; all subsequent reports wait at least five seconds of normal programming, including major reports. Severity, radar and data-specific colour scales are unchanged.

## Release candidate — V2.4

Final acceptance separates real-provider readiness from degraded-service rendering checks, verifies exact revision and catches asynchronous scene-transition errors. See [launch decision record](docs/ACCEPTANCE-V24.md). No new categories.

## Production readiness — V2.3

Bounded HTTP concurrency, source-aware rate-limit backoff, reduced history write frequency, worker diagnostics, explicit storage durability, stronger browser recovery and restricted browser content policy. See [production acceptance](docs/PRODUCTION-V23.md). The ten-category limit remains in place.

## Visual presentation — V2.2

Subject-specific context panels for forecast, coastal and transport scenes, a forecast temperature legend, prioritised map labels and clearer incident framing. Ten-category ceiling retained. See [visual review](docs/VISUAL-V22.md).

## Broadcast intelligence — V2.1

Ten-category hard cap retained. Availability-aware automatic timing, current-data incident prioritisation, operator holds with major-report override and bounded routine interruptions. See [V2.1 design and verification](docs/INTELLIGENCE-V21.md).

## Coverage expansion — V2.0

The hard maximum is ten broadcast categories including the overview. Coastal now combines gauge observations and model waves; Transport combines Welsh and Northern Ireland regional notices. See [coverage scope, permissions and remaining blockers](docs/COVERAGE-V20.md).

## Operations — V1.9

Ten rotating scenes: the original seven including Energy & Power, plus daily weather outlook, coastal gauge observations and Welsh trunk-road disruption. New private-data [operations control centre](https://britain-live-production.up.railway.app/ops), SQLite polling journal, timed operator scene holds, major-report priority and watchdog. Selected REPD renewable projects are a dated installed-capacity map layer, not live generation. See [implementation, permissions and remaining launch gates](docs/OPERATIONS-V19.md). The earlier whole-repository audit is recorded in [WHOLE-REPO-AUDIT.md](docs/WHOLE-REPO-AUDIT.md). Verify the latest commit before declaring the expanded release ready.

## Previous release — V1.8 Energy & Power

The existing six environmental scenes remain. The seventh scene is a 72-second Energy & Power segment, with six rotating 12-second panels: National grid, Generation mix, Power cuts, International flows, Carbon & prices, and Forecast & notices. Ten independently polled source groups supply real Elexon, Carbon Intensity API and distribution network data; stale or unavailable values are never replaced with invented readings. New confirmed mapped outages affecting at least 100 customers may interrupt the rotation, which resumes afterwards. See [energy sources, coverage and limitations](docs/ENERGY-V18.md).

**Evidence for the deployed implementation at `9ae4e90b`:** [live provider probe](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49163398210) (all ten energy source groups available, 14 regional carbon points, 16 power cuts across two operators), [1080p integration evidence](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49163398021) (26 backend tests and six energy panels passed), [natural rotation verification](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49163398011) (check the run for its final result). Launch verification now explicitly requires all ten energy feeds, both configured outage operators and intact energy payloads. This does not make temporary upstream outages fatal to the running broadcast. Power-cut totals are partial GB coverage, not national totals. Final visual sign-off requires actual screenshots and natural-motion evidence; a passing fixture test alone does not establish visual parity.

[Production broadcast](https://britain-live-production.up.railway.app/broadcast) · [Health](https://britain-live-production.up.railway.app/health)

The full energy change-set review is recorded in [the energy release notes](docs/ENERGY-V18.md), including the previous live clipping failure, corrections and limitations. Current sign-off requires matching-commit live audit evidence.

Older version notes below are historical.

## Latest development pass — V1.2

The new default map is an original dark vector broadcast basemap, with 217 upper-tier administrative areas from the ONS 2022 snapshot and separately highlighted national borders. It uses bundled data rather than external satellite tiles. Radar, model precipitation, wind and incident overlays remain dynamic. See [map design, implementation and attribution](docs/DARK-MAP-V12.md). The 2022 snapshot is administrative geography, not historic or ceremonial counties or later council reorganisations. Local browser checks used an explicitly labelled small boundary fixture; the full bundled data was independently checked for its four-nation area counts. Full live appearance and feed validation on Railway remain outstanding.

## Previous development pass — V1.1

The fixed asset library now contains 23 original scalable SVG symbols, three panel SVGs, and the broadcast design stylesheet. Map markers, warning counts and legends share the same visual symbols. See the [asset register](docs/ASSET-REGISTER.md), [V1.1 asset audit](docs/ASSET-AUDIT-V11.md), and reproducible asset catalogue generator (`python checks/asset_audit.py asset-catalogue.png`). All 23 glyphs and their references passed Chromium geometry checks; all 17 backend tests and six broadcast scene checks passed. The live map imagery and upstream coverage remain unverified on Railway, so visual parity is not yet signed off.

## Previous development pass — V1.0

Reusable original SVG artwork, shared forecast symbols and render-aligned layout are now in `public/assets/`. See the [asset register](docs/ASSET-REGISTER.md) and [V1 gap analysis](docs/GAP-ANALYSIS-V1.md). Radar now supports the current RainViewer opaque frame IDs; satellite imagery can render loaded tiles over bundled terrain. All 17 backend fixture tests and six 1080p browser scenes passed locally, including simulated radar and satellite loading. Live upstream connectivity, coverage, imagery quality and continuous broadcast testing remain outstanding. The primary original reference remains the visual acceptance gate.

## V1.3 — established open-source techniques

The new wind renderer uses Earth vector interpolation and a locally implemented Canvas trail engine. Map labels avoid broadcast overlays and nearby active overflow markers show grouped counts. See [repository audit](docs/OPEN-SOURCE-AUDIT-V13.md) and [third-party notices](docs/THIRD-PARTY.md). Run `node checks/atmosphere_test.js` for deterministic unit checks. Live imagery and OBS visual sign-off remain outstanding.

## V1.4 — weather graphics

Pinned local animated Meteocons icons, day/night-aware forecasts, model cloud haze and a refresh-safe radar frame cache. See [integration record](docs/OPEN-SOURCE-INTEGRATION-V14.md). The full browser and live-feed acceptance remain required.

## V1.6 — pre-deployment release candidate

Eight CC BY 4.0 Stream water-company feeds now report live data: Thames, Wessex, Northumbrian, South West, Anglian, Severn Trent, United Utilities and Yorkshire. The launch probe retrieved 13,209 mapped monitors. The dashboard displays a real current provider breakdown when history is not yet collected. Stale provider values become unavailable instead of retaining old counts. `/api/broadcast` supplies the active locations plus exact full-population monitor totals; `/api/live` remains the complete diagnostic data. This reduces continuous OBS transfers without dropping counts. Radar opacity was reduced to keep the user-selected dark map and county boundaries readable. The flood panel is labelled flood warnings, since direct river gauge monitoring is not part of this release.

**Evidence:** [V1.6 release record](docs/RELEASE-V16.md), [current runbook](docs/LAUNCH-RUNBOOK.md), [live provider probe](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49144381334), [integration test](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49144381401), [latest production rotation](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49144381379).

## V1.5 — launch candidate

Recovering map downloads and feed connections, persistent connection warning, gzip JSON responses, a separate data-readiness endpoint, larger animated forecast icons and sharper coastlines. The new [production launch verification workflow](https://github.com/rhysllwydlewis/Britain-Live/actions/workflows/launch-verification.yml) builds the actual Docker image, uses real providers and captures a natural live rotation. The earlier [V1.5 integration run](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49143130719) passed fixture-based checks. See [launch runbook](docs/LAUNCH-RUNBOOK.md) for the latest acceptance gates and OBS steps. Older version notes below are historical, not the current implementation.

## Deploy to Railway

1. Unzip this directory. Create a new Railway project/service (do not reuse an unrelated production project).
2. With the Railway CLI installed and authenticated, run `railway init` in this directory, then `railway up`. Alternatively commit these files to a new GitHub repository and deploy that repository in Railway. Railway builds the included Dockerfile.
3. In the service Networking settings generate a public domain. Open `https://YOUR-DOMAIN/broadcast`. `/health` gives process and feed statuses; `/api/live` shows source data and errors. A healthy HTTP process does not imply every external feed is healthy.
4. Check all five feed statuses before broadcasting. An unavailable feed is shown as unavailable, not zero. Inspect Railway logs for upstream errors. Railway hosting itself may incur charges; the API integrations are intended for free non-commercial use.

## Data and limitations

| Feed | Source | Poll interval | Scope |
|---|---|---|---|
| Weather | Open-Meteo forecast API | 15 min | Modelled current conditions sampled at 24 UK locations; not measured rain radar |
| Observed radar | RainViewer Weather Maps API | 10 min | Recent radar frame animation; disable with ENABLE_RAINVIEWER=0 |
| Weather map grid | Open-Meteo forecast API | 60 min | 99 additional model sampling points; interpolated precipitation and wind |
| Floods | Environment Agency flood-monitoring API | 5 min | EA published warnings; England coverage, Wales not verified, Scotland/NI not connected |
| Earthquakes | BGS UK GeoRSS | 10 min | Reports in and around UK; magnitude parsing must be checked against live XML |
| Air | Open-Meteo / CAMS ENSEMBLE | 60 min | Modelled European AQI and pollutant values at the same 24 locations; not UK DAQI or monitored measurements |
| Storm overflows | Eight Stream water-company ArcGIS layers, listed above | 10 min | Reporting company areas only; individual freshness checks; indicative EDM status, not confirmation of pollution |

The free Open-Meteo hosted endpoints are for non-commercial use, subject to its limits and attribution. Budget: 24 locations × (96 weather + 24 air polls) = approximately 2,880 location requests per day plus 99 × 24 = 2,376 grid location requests, or 5,256 total, before provider weighting or multiple instances. Run only one instance initially. Confirm actual usage against current quotas. Attribution: Open-Meteo https://open-meteo.com/ and CAMS ENSEMBLE https://atmosphere.copernicus.eu/. EA: This uses Environment Agency flood and river level data from the real-time data API (Beta). BGS: Contains British Geological Survey materials © UKRI [current year]. Stream's eight named datasets are published under CC BY 4.0; see the current release record. RainViewer public continuous broadcast permission still needs confirmation. Map: GSHHG intermediate-resolution coastlines, clipped and simplified, LGPL; see map-source/NOTICE.txt and rebuild script. Model precipitation is interpolated from nearby valid grid points, with fallback to sampled city locations if the grid is unavailable; model precipitation is used only as a fallback when radar is missing or disabled. Wind particles interpolate sampled model vectors, not exact observed winds along their paths. The production map is vector-based; the retained raster asset is not live satellite imagery. No fabricated data or synthetic alerts on the live page. No river level charts in this version. Provider-side freshness may differ from fetch time. Current feed data are in memory. History is cached atomically on disk; restart resets the event baseline and waits for fresh current data. For persistence across Railway redeploys, mount a Railway volume at /data and set DATA_DIR=/data (optional, may incur storage charges). No guarantee of API uptime.

## On-air behaviour

30-second rotation: overview, weather, flooding, earthquakes, air quality, storm overflows. Periodic regional framing and smooth map camera transitions. Newly detected mapped flood warnings, BGS earthquakes of parsed magnitude >=1.5 and active overflow indications can interrupt the loop after an initial 7-second hold; 24-second spotlight. Existing events on first fetch are not presented as new. Incident markers pulse; model wind particles move; panels fade. Live UK clock. Data collection server-side; browsers fetch cached snapshots every 15 seconds. No accounts, advertisements or SEO features.

## OBS and YouTube

In OBS add a Browser Source with the Railway `/broadcast` URL, width 1920, height 1080, 30 FPS; set canvas/output to 1920×1080 at 30 FPS. Configure YouTube Live in OBS using your account or stream key. Keep OBS and the host machine running. Do not put a YouTube stream key in the website or repo. Test privately/unlisted first. This service does not encode or upload video and contains no music.

## Local checks

`python server.py` starts on port 8080 (or `PORT`). `NO_POLL=1` starts a no-network test server. `python -m unittest -v` runs fixture-based adapter/event/state checks. `node --check public/app.js` checks JS syntax. Live endpoint connectivity and HTTP browser navigation must still be checked on deployment. Sixteen backend fixture tests and a Chromium in-memory page smoke test passed. Browser smoke test uses synthetic fixtures, not live data; install Playwright and adjust the Chromium executable path if needed, then run `python checks/browser_smoke.py`. No API keys are embedded. Chromium network navigation was blocked in the development environment; the smoke test embeds the production HTML/CSS/JS and local map assets and supplies fixture JSON. Actual HTTP navigation and live upstream connectivity remain unverified.

## V0.2 changes

Detailed coastlines and regional map framing, redesigned headline metrics and sparklines, more readable five topic scenes, weather model freshness validation, filtering old incident reports, overflow source timestamp checks, client fetch timeout, meaningful news ticker, and layout fixes discovered by Chromium testing. Charts accumulate after startup rather than inventing historical data. The test screenshot is explicitly marked as test data. Radar is not integrated: RainViewer’s current free tier is described as personal/educational; public broadcast permission is not established. Wales/Scotland/Northern Ireland flood feeds and further water companies remain outstanding. The Thames feed fields/status codes and BGS feed URL were checked against publisher documentation, not a real live response.

## V0.3 changes

Bundled static NASA Earth Observatory Blue Marble terrain, 99-point precipitation and wind model grid, more legible colour legend, cached coastline rendering, more prominent wind particles, topic highlighting, rotating ticker, regional weather camera sequence, four-nation city strip and redesigned editorial panels. All six scenes checked at 1920×1080 with labelled fixtures; incident recovery and stale-data handling checked. The free Open-Meteo API budget is an estimate, subject to provider weighting and limits. Genuine animated rainfall radar, further flood/overflow coverage, persistent history and a deployed soak test remain outstanding. Public broadcast should not begin until feed permissions and actual connectivity have been verified. The visual target is not yet fully met, especially the radar and high-resolution regional map detail.

## V0.4 changes

RainViewer radar is enabled by default for the intended small non-monetised community project, with visible credit and a link in this documentation: https://www.rainviewer.com/. The provider describes its free service as personal, educational and small-scale community use; public continuous broadcast permission is not explicitly confirmed. Review the terms at https://www.rainviewer.com/api.html if the project grows or changes purpose. To disable the feed, set ENABLE_RAINVIEWER=0 in Railway. The browser loads recent radar tiles directly, caches the current frames, animates them with a timestamp, retries failures with throttling, and falls back to labelled model precipitation if no fresh complete frame is available. No API key or paid map service is required. The five main topic panels remain independent of radar availability. Redesigned overview cards and sparklines, larger metrics, topic detail strips and source-specific captions. Live external responses, wider UK flooding/overflow coverage, durable history and extended live soak testing are still outstanding.

## V0.5 changes

Aligned five-row national overview, time-based trend charts with change labels, clearer broadcast typography and data tables, cached wind field lookups, more visible wind streaks, map distance scale, regional locator inset, reference town labels and calculated straight-line incident distances. Test fixture histories now vary by feed and end at the displayed metric. All 12 backend fixture tests, six scene layout checks, incident layout and recovery, stale feed handling and intercepted radar playback/fallback passed. Real upstream connectivity, full UK flood/overflow coverage, higher-resolution regional terrain and long-duration deployment tests remain outstanding. Screenshots are labelled synthetic test data, not actual current conditions.

## V0.6 changes

Four individually checked storm-overflow company integrations (Thames Water, Wessex Water, Northumbrian Water and South West Water). Only current reporting companies are counted; stale or missing monitor timestamps produce unknown status. A recovered company establishes its own baseline rather than triggering false new incidents. Comparison history resets on coverage changes. The overview and detail panels show partial coverage explicitly, and no national total is claimed. Company layer schemas were checked in their published ArcGIS REST directories; live requests could not be executed from this development environment.

Every topic now has a map tour: after 11 seconds, it zooms to an existing relevant mapped report or regional view, then returns to the national view at 24 seconds. Existing reports are clearly distinguished from newly detected incidents. Added national city reference labels to non-weather scenes, improved visual hierarchy, reduced stale queued incidents, and fitted the additional provider rows to the 1080p layout.

History is written atomically to DATA_DIR/history.json (default /tmp/britain-live), and retained for up to 48 hours and 288 samples per feed. Current incident data are never restored as fresh. A persistent Railway volume is optional.

Checks: 16 backend fixture tests; all six scenes at 1920x1080; existing-event map zoom and return; incident interruption recovery; stale feed handling; simulated radar frame switching and fallback; no browser JavaScript exceptions. These are controlled tests, not proof of upstream connectivity or continuous uptime. Remaining acceptance gaps: live API validation and soak test on the target host; full UK flood/overflow coverage; original-render terrain detail.

Incident straps include provider-supplied impact, source, time and estimated restoration when known, with distinct lifecycle labels and a same-browser operator queue monitor.

## Broadcast continuity — V2.6
The browser saves its rotation position and elapsed time every second and on page hide. Refresh resumes the actual scene/sub-panel and accounts for elapsed wall time. A fresh tab in the same browser profile can use the last shared checkpoint; independent browsers are not synchronised. Pending incidents must be revalidated against the live API before they resume. Stale or unavailable data is never restored as live.

Coverage V2.6 adds the official Southern Water Stream layer, SSEN's documented PowerTrack open endpoint and National Grid Electricity Distribution's published CKAN datastore. All seven electricity network groups are represented as reporting, unavailable or not connected. Freshness is independently enforced; SSEN reports affected customers and NGED counts confirmed off supply only. Sources not supplying a current valid payload are not counted as live.

## Additional regional transport coverage
London road disruptions use the official TfL Unified API (`https://api.tfl.gov.uk/Road/all/Disruption?stripContent=true`), with provider-supplied coordinates and active date/schedule validation. Powered by TfL Open Data. The existing Transport category rotates Wales, Northern Ireland and London without adding a category. London does not represent England-wide coverage. Unavailable feeds stay distinct from zero notices.

## Scottish water-level coverage
SEPA's documented open hydrometric API (https://timeseriesdoc.sepa.org.uk/) returns latest inland gauge observations. Code 254 is unchecked; suspect readings, tidal gauges and readings older than two hours are excluded. Scottish gauge observations have a separate panel and marker legend within Flooding. They do not count as warnings or generate incident interruptions. Local gauge datums are not comparable. SEPA Open Government Licence v3.0. Official Scottish warnings still require a separate approved feed.

## Multi-source incident reconciliation (V3.0)
The reusable reconciliation module accepts provider-normalised snapshots with a stable namespaced incident identity and source observation timestamp. It unions unique reports, deduplicates matches, retains evidence per source, selects newer contradictory observations, and withholds equal-time contradictory records. A missing report is not a restoration; only explicit provider evidence can resolve an incident. No fuzzy geographic matching is used for live totals. Sources from the same publisher are cross-checks, not independent corroboration.

NGED uses its public standard and detailed CSV and CKAN JSON feeds. The 14 Dec 2026 live probe found fresh CSV snapshots while JSON rows were three days old despite current metadata. Every source is independently checked, including row upload timestamps; incomplete or stale snapshots are rejected. Confirmed off-supply counts only; predicted counts are not summed. Current planned work can be included with its own label; planned works do not trigger breaking-incident notifications. Incident IDs are shared across these NGED formats and are never double counted. The API exposes per-source status, selected observations, conflicting sources and counts of matched, single-source, disputed and withheld records; the Energy & Power scene shows a compact NGED evidence summary. Other providers remain single-source until comparable feeds and explicit matching rules are verified.

## Welsh Water storm overflow coverage
Dŵr Cymru Welsh Water's public [storm overflow map](https://corporate.dwrcymru.com/en/community/environment/storm-overflow-map) uses the public ArcGIS [Spill_Prod__view layer](https://services3.arcgis.com/KLNF7YxtENPLYVey/arcgis/rest/services/Spill_Prod__view/FeatureServer/0). The 14 December 2026 probe returned 2,360 published assets and four status strings. The integration independently validates pagination, record count, coordinates, status and publication freshness. Operating is active; both not-operating states are inactive; under investigation is unknown. EditDate is a map publication timestamp, not individual monitor telemetry. Offset-free event timestamps are not used for automatic interruption or resolution notifications. Attribution is shown separately from Stream's CC BY 4.0 terms; Welsh Water reuse permission is user-confirmed, not independently established by the public layer metadata. The map covers published assets, not every overflow, and indications do not establish pollution or bathing safety.

## Water & Wastewater: official water-resource reports
A new third-phase view in the existing overflow scene uses the free GOV.UK Content API to discover the latest Environment Agency weekly England drought report by its reporting-period end date (not the frequently revised publication timestamp). It shows reservoir storage where explicitly published, incumbent suppliers with temporary use bans and EA drought-area status. It is dated weekly context, not live water-supply interruption monitoring or drinking-water safety advice. Reports older than 21 days are unavailable; missing reservoir metrics are not inferred. Source: https://www.gov.uk/government/collections/water-situation-reports-for-england (Crown copyright, OGL v3.0). No subscription or new category.

Potential future supply-incident sources: Scottish Water https://www.scottishwater.co.uk/In-Your-Area/Latest-In-Your-Area ; Welsh Water https://www.dwrcymru.com/en/help-advice/in-your-area ; Northern Ireland Water https://www.niwater.com/whats-happening-in-your-area/current-service-updates/ ; United Utilities https://www.unitedutilities.com/Issues . These links are research references, not ingested datasets. NI Water explicitly restricts public redistribution without written approval. MyTapWater commercial API is excluded (no paid sources). Do not treat the ArcGIS UK_Water_Outage_Areas_Public_VIEW as nationally authoritative: publisher provenance and live status are not verified.
