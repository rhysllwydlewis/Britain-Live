# Britain Live — national coverage gap analysis
**14 December 2026 | Baseline main c6f3a1674241f28283783fc03cf64e5bf5eee8aa (V3.0)**
Companion: [free registration and access checklist](FREE-DATA-ACCESS-CHECKLIST.md).

## Live work register — update 14 December 2026 (V3.3 P0/P2 pass)

This table is the current operational backlog; the historical coverage matrix below is the V3.0 baseline, not a claim that open PRs are deployed. Agents: select one item, note the branch/PR and date here before duplicating work, and update the row with commit, live sample, CI, deployment and remaining limitations. Status sequence: OPEN → IN DEVELOPMENT → PR/TESTING → MERGED → LIVE VERIFIED; BLOCKED is a separate state with explicit next action. Never mark complete on fixture evidence alone. Keep owner signup actions in the companion checklist.

| ID | Priority | Work item | Current state / evidence | Next action |
|---|---|---|---|---|
| BL-G01 | P0 | Overview coverage indicators | MERGED/DEPLOYED: [#14](https://github.com/rhysllwydlewis/Britain-Live/pull/14), exact-head CI [49267236639](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49267236639), merge 50bb443, Railway b5081ec2-4b73-41fa-bd81-b9cf94327e4f SUCCESS; merge CI 49268973696 passed | Coverage registry is operating code; geographic completeness and deployed motion evidence remain separate |
| BL-G02 | P0 | EA inland stage levels | LIVE VERIFIED at sampled time: [#13](https://github.com/rhysllwydlewis/Britain-Live/pull/13) merged b85a470; Railway deployment 4756eb67-0aef-4c0a-a60f-138976ef7291 SUCCESS; [real probe](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49265471214) 2,856 gauges; exact merge integration and degraded-motion passed | Retain normal freshness monitoring; catalogue-level completeness not yet assessed |
| BL-G03 | P0 | NI road-feed validation | BLOCKED: [all six road feeds checked](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49269741372) at 10:54 UTC. Incidents 7/0 official links, roadworks 1,307/0, events and three Belfast feeds empty. #14 safe GUID handling deployed. | Ask Belfast.TICC@infrastructure-ni.gov.uk for functional links/explicit approved alternative and video rights; no guessed URLs or blanket allowlist relaxation |
| BL-G04 | P0 | NRW warning and hydro | BLOCKED: [three official API products](https://api-portal.naturalresources.wales/product) confirmed, account/subscription needed | Owner subscribes; obtain redacted live schema, keys and coverage; separate warnings/stage/outlook |
| BL-G05 | P0 | SEPA warning feed | BLOCKED: provider agreement; [legacy catalogue](https://oct25legacy.sepa.in/environment/environmental-data/) lists ffw@sepa.org.uk for Floodline API | Request current contact/approved no-cost API, sample and video terms; existing stage feed works |
| BL-G06 | P0 | Met Office NSWWS/observations | BLOCKED for primary DataHub account. Free MeteoAlarm UK Atom feed and official ESRI public beta identified as possible alternate delivery paths, [#15](https://github.com/rhysllwydlewis/Britain-Live/pull/15) adds read-only metadata probes; terms/style guide and live warning records needed before public broadcast | Obtain DataHub key or verified free alternate schema and explicit applicable rights; keep measured/model data distinct |
| BL-G07 | P0 | SPEN, ENW, NIE outage operators | BLOCKED: direct registration confirmed, ENW open live_incidents is registered-only; NEO shared dataset restricted. [Outages.uk API](https://outages.uk/developers) offers early-access free key (10/min) as optional secondary source; no key or operator rights validated | Owner registers for direct sources first; optional aggregator only after approved terms, positive per-operator attribution and status freshness; never sum duplicates or accept paid tier |
| BL-G08 | P0 | NI power-system data | MERGED/DEPLOYED #14, upstream still unavailable: [exact merge probe](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49268973713) NI demand 503, wind 500; SONI site still advertises NI data and open-data licence | Contact SONI for supported endpoint/contract and actual live samples; do not substitute ROI/all-island or silently stale data |
| BL-G09 | P0 | National Highways, Traffic Scotland | BLOCKED: register for NTIS and current v2.0 closures (10 calls/minute), Scotland approved DATEX II receiver | Obtain agreements/sample; check exact transport protocol and expiry; no paid account |
| BL-G10 | P0 | Waze | MERGED/DEPLOYED #14, #12 closed as superseded; disabled unless approved feed URL and explicit partner broadcast approval configured | Owner applies, approved URL/polygon/rights and live schema required; no paid tier |
| BL-G11 | P0 | Wessex Water freshness | LIVE VERIFIED at sampled time: [10:36 probe](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49266708947) 1,427 rows; newest 10:33:17 UTC, all 11 configured overflow companies available (18,665 rows) | Keep existing documented Stream feed; monitor freshness; no need to replace recovered source |
| BL-G12 | P0 | NI Water/Hafren Dyfrdwy | BLOCKED: NI Water published 2025 data/inventory, no verified public current feed. Hafren official [map documentation](https://www.hdcymru.co.uk/in-my-area/about-our-storm-overflow-map/) says 15-minute EDM monitoring and a public map; current linked map inaccessible and no supported licensed machine feed verified | Ask both for live EDM contract, asset IDs, denominator, timing and rights; no annual spill counts presented as live |
| BL-G13 | P1 | Scottish registered roadworks | OPEN/BLOCKED on source retrieval; official keyless [export](https://downloads.srwr.scot/disruptions-export) timed out on independent fetch | Retrieve actual archive/spec; distinguish planned works from live incidents |
| BL-G14 | P1 | UK-AIR measured pollutants | OPEN: official UK-AIR SOS and devolved Wales, Scotland, NI SOS documentation located | Probe station catalogue and actual readings, verify observation units/age; no unverified DAQI computation |
| BL-G15 | P1 | EA rainfall and NI river gauges | OPEN: EA keyless documented, NI access unverified | Implement rainfall separately with reporting interval; contact NI |
| BL-G16 | P1 | Coastal measured waves/tide inventory | OPEN: EA inventory, Cefas/BODC optional registration | Actual gauge catalogue and timestamp coverage before changes |
| BL-G17 | P1 | Local roadworks/rail | BLOCKED: Street Manager/D-TRO/Rail Data Marketplace accounts | Free push consumer and rail disruption feed, maintain separate counts |
| BL-G18 | P1 | Outlook/weather resilience | OPEN: MET Norway Locationforecast keyless alternative candidate; independent official forecast contract and limits must be verified | Scope, licence, actual response, source distinction and rate limits |
| BL-G19 | P2 | Additional seismic verification | PR/TESTING [#15](https://github.com/rhysllwydlewis/Britain-Live/pull/15): BGS induced and EMSC catalogues independently polled, reciprocal unique time/location/magnitude matches; [real probe](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49269741372) EMSC 3 mapped, BGS induced 0 valid records. No added primary events/interruptions | Exact-head CI, merge and deploy, verify actual dashboard and subsequent data; do not claim independence when EMSC uses BGS origin |
| BL-G20 | P0 | Live coverage inventory/acceptance | PARTIAL: #14 exact merge [integration](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49268973696) passed, Railway deploy SUCCESS; [strict launch](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49268973739) failed; [live probe](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49268973713) still partial outages, NI grid unavailable and NI RSS invalid | Preserve readiness gates, investigate weather provider resilience and missing operator coverage; actual station inventories and host acceptance |

**Changes this pass:** EA source contract checked against [official API reference](https://environment.data.gov.uk/flood-monitoring/doc/reference). Stage observations use official station/measure IDs, supplied coordinates, actual times, 2h freshness and explicit datum; not warnings or flood risk. NI logs remain a confirmed defect, not a completed fix. UK-AIR official [SOS](https://uk-air.defra.gov.uk/data/about_sos) and separate [Welsh](https://www.airquality.gov.wales/maps-data/open-data-services/sensor-observation-services-sos), [Scottish](https://www.scottishairquality.scot/data/sos/about) and [NI](https://www.airqualityni.co.uk/data/sos-about) sources recorded to avoid an assumed nationwide catalogue. No new paid resources. No account created.

### P0 pass evidence – 14 December 2026

- PR #13 exact-head CI 49264623746 passed and merged. Main b85a470 deploy succeeded; exact-merge CI 49265471228 and degraded-motion 49265471143 passed. Real probe 49265471214 recorded EA 2,856 stage gauges, SEPA 345, 34 coastal gauges, 18,665 overflow monitors, four reporting power groups. Overall probe failed because NI RSS was unavailable and power coverage partial. Strict launch 49265471192 failed independently because weather/weather_grid did not become ready. No readiness gates relaxed.
- PR #14 (audit/p0-coverage-v32) consolidates coverageMatrix, Waze, NI permalink hardening, NI grid and inventory tests. Integration 49266813052 passed 85 backend tests, JS checks and container build, but failed 1080p Energy panel 0 clipping. Corrected by commit 868159e, replacing redundant frequency summary with compact NI metrics; exact-head re-verification required. No merge of #14 before success. Live probe 49266708947 showed EA 2,851, SEPA 345, Wessex fresh, NI RSS opaque GUIDs, NI demand 503/wind 500 and a temporarily unavailable power operator; partial/failure is accurately retained. Data counts are point-in-time observations, not complete asset inventories.
- EirGrid official [API guidance](https://cms.eirgrid.ie/sites/default/files/2024-11/CleanerGrid-Extra-Information-Document-November-2024.pdf) and [licence](https://www.smartgriddashboard.com/ni/open-data-license/) establish public reuse; endpoint candidates from [documented community integration](https://grid.18for0.ie/guide/upstream-data/) were tested via real probe, not assumed live. Use `Supported by EirGrid Group Data` attribution; source times/NI region required. No new fees, accounts or provider applications.
- Protected data handover: [free registration checklist](FREE-DATA-ACCESS-CHECKLIST.md), updated ENW dataset access, Met Office map-image limitation and NI licence. Agents must not claim integration for access-blocked providers; obtain real schema before code.

### P0/P2 follow-up evidence – 14 December 2026

- V3.2 #14 head 868159e passed full integration 49267236639. Merged 50bb443a25f25613bec70a410bf3c334c2861b44; Railway b5081ec2-4b73-41fa-bd81-b9cf94327e4f reported SUCCESS at 10:49:41 UTC. Exact-merge integration 49268973696 passed; strict launch 49268973739 and real probe 49268973713 failed. Waze #12 closed as superseded, not independently merged. Provider-side NI errors remain visible.
- All six official NI road RSS feeds sampled at 10:54:14 UTC using checks/p0_access_probe.py, evidence run 49269741372. Neither populated feed supplied eligible official URLs. Empty Belfast/events feeds are not evidence of a working fallback. Published terms require links and credit; https://trafficwatchni.com/twni/contacts identifies Belfast.TICC@infrastructure-ni.gov.uk.
- P2 #15 adds keyless BGS induced GeoRSS (https://www.earthquakes.bgs.ac.uk/feeds/feeds.html, OGL attribution) and EMSC bounded regional FDSN catalogue (https://www.seismicportal.eu/fdsn-wsevent.html, CC BY 4.0). Matching uses reciprocal unique candidate within 60 seconds, 25 km and 0.7 magnitude; ambiguity withheld. Distinct magnitude methods/timestamps and common publisher mean possible matches only; no additive counts or automated new alerts. Real probes 49269303659 and 49269741372 both reported EMSC 3 mapped and induced 0 valid entries. Exact-head browser tests and production release remain separate.
- New P0 candidates: Met Office officially lists public beta ESRI NSWWS item https://www.arcgis.com/home/item.html?id=3f33c180f82a460ebc6f241d68841cd7 and WMO identifies https://feeds.meteoalarm.org/feeds/meteoalarm-legacy-atom-united-kingdom as the UK feed. MeteoAlarm terms impose additional redistribution requirements (https://meteoalarm.org/en/live/page/terms-and-conditions). #15 adds public metadata and Atom schema diagnostics only; do not activate until rights, unmodified warning content, issue/expiry/geometry and broadcast display compliance established. Existing Met Office RSS terms require working direct links and unedited content; not a drop-in video source.
- Direct SPEN/ENW/NIE registration requirements remain. Optional Outages.uk early-access key is free at audit date, 10/min, but downstream rights vary by operator; null attribution means no redistribution. No paid fallback, accounts, or permission applications made. Hafren public map documented, no actual licensed live API verified. Wessex remains a previously closed freshness incident; continue normal checks.

## Evidence and interpretation
Inspected server.py (model samples, weather/radar, floods, BGS, overflow provider registry and expiry), energy.py (operators, outages, Elexon and carbon feeds), extensions.py (SEPA, coast, marine, roads and REPD), README and prior acceptance records. Railway deployment b4fd2f8c-e157-416c-9e8f-6cf087235119 reported SUCCESS on this exact main revision at 09:50 UTC. Runtime logs show repeated NI traffic failures (09:50 through 10:16 UTC: seven records, seven non-approved links, no missing identities). Public /health response could not be retrieved independently in this session; current feed-by-feed availability and exact station coverage therefore remain unverified. Successful deployment is not a successful upstream poll. Older Wessex staleness and rate limiting are historical observations, not asserted current failures. PR #12 Waze is separate and not counted live.

Codes: C = configured source with relevant geographic scope, not necessarily presently available; P = partial/sampled/modelled or restricted scope; G = no configured feed for that subject; F = configured but evidenced failure in current runtime logs. Do not interpret C as continuous or comprehensive. NI = Northern Ireland. P0 critical coverage, P1 high-value expansion, P2 resilience/detail.

## Geographic coverage matrix

| Existing category / actual subject | England | Wales | Scotland | NI |
|---|---|---|---|---|
| Overview | P | P | P | P |
| Weather model | P | P | P | P |
| Official severe weather warnings / station observations | G | G | G | G |
| Flood warnings | C (EA) | G (dedicated NRW) | G (SEPA) | G (different warning system) |
| River observations | G (separate gauge layer) | G | P (SEPA) | G |
| Earthquakes | C (BGS) | C | C | C |
| Air quality model | P | P | P | P |
| Observed air quality / UK DAQI | G | G | G | G |
| Storm overflows | P (9 companies) | P (Dŵr Cymru) | P (Scottish Water) | G |
| Grid demand/generation/frequency/carbon | C (GB) | C (GB) | C (GB) | G |
| Distribution outages | P | P (NGED; missing SPEN) | P (SSEN; missing SPEN) | G |
| Daily outlook model | P | P | P | P |
| Official outlook warnings | G | G | G | G |
| Coastal tide gauges | P | P | P (verify actual gauge inventory) | P (verify actual gauge inventory) |
| Marine waves model / measured buoys | P / G | P / G | P / G | P / G |
| Road notices | P (London only) | P (trunk roads) | G | F (trunk roads) |
| Rail disruption | G | G | G | G |

Coverage is based on source jurisdiction, not rectangular map bounds. England's regions, Scottish islands, Welsh borders, NI counties and coastal areas must be tested at provider/service-area level, not inferred from a marker. No promise of coverage of Crown Dependencies, which are not part of the UK.

## 1. Overview — P0
The overview aggregates other feeds and inherits all gaps. It is not a separate provider. Add a compact nation-by-topic coverage state (reporting, partial, unavailable, not configured, no current incidents, not applicable), independent of incident count. Distinguish no observations from zero events. A national headline should identify the actual denominator and source age; avoid totalising model/station samples or overlapping provider counts. Add operator-only per-source/area inventory and discrepancy queue; public graphics remain legible. Acceptance: four nations visible in the coverage view, explicit excluded scope, failed-source fixtures, no all-clear on missing data.

## 2. Weather — P0
Existing Open-Meteo 24 named UK sites and 99-point rectangular regional grid, model cloud/wind/precipitation and optional RainViewer historical radar. Not observed local weather; model resolution cannot guarantee coverage of individual valleys, mountain peaks, islands or urban microclimates. Site list includes major capitals and some island locations but sparse central Wales, border regions, rural NI, Highlands/islands, Pennines, east coast and Cornwall. No official severe-weather warning feed or current measured weather stations. 
- Met Office NSWWS free API: national coverage for wind, rain, snow, ice, lightning, fog, extreme heat, thunderstorms. Add actual validity windows and warning area geometry; distinguish warning from observation.
- Met Office free observations: sample stations across nations/regions including Orkney/Shetland, Western Isles, central Wales, NI west, southwest and east England. Get actual station catalogue; enforce quota rather than query every station every minute.
- Met Office map images/free tier: test supported radar product, spatial reference, licensing and timestamps; RainViewer fallback only with compliant reuse. Model-only fallback clearly labelled.
- Open-Meteo source independence: forecasts/air/marine may fail together. Use independent observed source and official warnings; no fake radar or interpolation presented as observations.
Sources: https://datahub.metoffice.gov.uk/pricing/warnings ; https://datahub.metoffice.gov.uk/pricing/observations ; https://datahub.metoffice.gov.uk/pricing/map-images ; https://datahub.metoffice.gov.uk/support/faqs .

## 3. Flooding — P0
EA warnings cover England. No dedicated NRW warning source, despite possible border records. SEPA current stage observations configured; not official Scottish flood warnings. EA river-level/rainfall layer not yet separately displayed despite available OGL API. NI hydrometric network not connected. Public flood warning arrangements differ in NI: no equivalent confirmed feed; show Met Office warnings as weather warnings, not DfI flood warnings.
- NRW free account: live warnings/alerts, river/rain/sea data, 5-day flood outlook; North/Mid/South/West Wales including cross-border catchments. Request stable IDs and official polygons.
- SEPA third-party alerts/ward areas: permission and schema first. Existing gauges keyless OGL. Islands and remote catchments monitored only where stations exist.
- EA keyless river gauges: add measured level, local datum, threshold if supplied; rainfall gauge layer; no invented stage-to-flood conversion. Validate actual current station inventory (England and cross-border as applicable).
- NI DfI Rivers approx 130 level locations; request official current readings/metadata. NI flood hazard maps static context only. No direct flood warning replacement.
- Cross-border dedup by issuer and stable warning ID, then corroboration only with overlapping affected geometry/time and compatible warning type. Hydrometric measurements corroborate conditions, not count as a second warning.
Sources: https://api-portal.naturalresources.wales/apis ; https://environment.data.gov.uk/flood-monitoring/doc/reference ; https://timeseries.sepa.org.uk/ ; https://www.sepa.org.uk/flooding/prepare-for-flooding/about-flood-alerts-and-warnings/ ; https://www.infrastructure-ni.gov.uk/articles/introduction-rivers-and-lough-levels ; https://weather.metoffice.gov.uk/guides/flood-warnings .

## 4. Earthquakes — P2
BGS national recent seismicity feed configured. UK and surrounding waters are within remit; no known missing UK national jurisdiction. Small events below detection/reporting thresholds cannot be inferred absent, especially offshore/sparse networks. BGS separately publishes induced events; verify if current feed includes them before adding distinct labelled induced-feed layer. Optional independent EMSC/USGS catalogues for larger events, test exact UK detection thresholds and licence; USGS not reliable substitute for small UK events. Merge by origin time, geographic distance and magnitude tolerance, not proximity alone. Never infer induced cause without BGS classification. No need for account for existing public BGS feed.
Source: https://www.quakes.bgs.ac.uk/feeds/feeds.html ; https://www.quakes.bgs.ac.uk/earthquakes/recent_uk_events.html .

## 5. Air quality — P1
Only modelled CAMS/Open-Meteo European AQI at 24 locations, not measurements or UK DAQI. Coverage gaps include neighbourhood roadside pollution and rural stations, industrial areas of South Wales/Teesside/Humber, Belfast/Derry, Central Belt and islands; exact missing stations not enumerated until catalogue join.
- Official UK-AIR Sensor Observation Service (Defra plus devolved administrations): machine-readable measured PM2.5, PM10, ozone, NO2 and other pollutants. AURN page lists 225 current sites at audit date, but not all instruments measure every pollutant and not all stations update together. Fetch station metadata then current hourly data; verify endpoint and OGL terms. No registration documented for initial SOS candidate.
- Add UK DAQI using correct pollutant-specific averaging windows and units only when enough valid data; keep European model AQI separately labelled. Unvalidated measurements clearly identified. Add local authority monitoring via official networks where compatible.
- OpenAQ free API optional independent delivery path, not independent evidence if both use same station.
Sources: https://uk-air.defra.gov.uk/data/about_sos ; https://uk-air.defra.gov.uk/networks/network-info?view=aurn ; https://www.api.gov.uk/defra/uk-air-sensor-observation-service/ ; https://uk-air.defra.gov.uk/networks/network-info?view=nondefraaqmon ; https://docs.openaq.org/ .

## 6. Storm overflows — P0
Current code configures 11 providers: nine English sewerage groups (Thames, Southern, Wessex, Northumbrian, South West, United Utilities, Anglian, Severn Trent, Yorkshire), Welsh Water and Scottish Water. These are company service areas, not nation boundaries; e.g. Welsh Water has English border locations and English company groups may serve Wales. Coverage is not all assets.
- Wessex (Somerset, Dorset, Bristol/west Wiltshire etc.): prior documented stale upstream, not confirmed current. Compare official Stream metadata and live payload; obtain fresh alternate direct feed if available, preserve expiry. Do not switch to annual EDM data.
- Hafren Dyfrdwy (mid/northeast Wales/border area): no live feed verified; request service area and near-real-time data.
- NI Water (all NI): not configured. Published 2025 spill data and monitor map are historic/inventory; request live EDM, timestamps, operational denominator and permission.
- Check regional branding/merged operations (e.g. South West Water/Bournemouth/Pennon and Northumbrian/Essex & Suffolk): water supply companies are not automatically sewerage providers. Verify company asset IDs, territorial boundaries, monitoring completeness, not simply count brand names.
- Scottish Water: only reporting monitored assets, check expected vs available and unknown timestamps. Dŵr Cymru: direct feed configured; validate current status/coverage against agreed rights. For every company preserve no-monitor/unknown/active/inactive distinction; source timestamp, telemetry age, full catalogue denominator where known. Never infer sewage volume, contamination, bathing safety or all-clear.
- Secondary SAS live map may provide discovery/context, but not independent evidence if it consumes same operator feed. Do not extract without permission.
Sources: https://datahq.sas.org.uk/sewage-data-hq/ ; https://www.niwater.com/about-your-water/storm-overflows/ ; https://www.niwater.com/about-your-water/storm-overflows/storm-event-duration-monitors ; https://www.scottishwater.co.uk/Help-and-Resources/Open-Data/Overflow-Map-Data ; https://corporate.dwrcymru.com/en/community/environment/storm-overflow-map .

## 7. Energy & power — P0
Six energy panels; Elexon/Carbon Intensity/NESO-related GB system sources do not cover NI grid. Four of seven operator groups configured, not necessarily reporting. Missing groups:
| Network | Area | Action |
|---|---|---|
| SP Energy Networks | Central/south Scotland, north Wales, Merseyside/Cheshire | Free portal, SPEN_026 live outages |
| SP Electricity North West | Greater Manchester, Lancashire, Cumbria and other NW areas | Free portal, NEO primary/live incidents secondary |
| NIE Networks | Northern Ireland | Register, check live faults dataset freshness and permissions |
| UKPN | London, southeast/east England | Existing; confirm current coverage and timestamps |
| Northern Powergrid | Northeast, Yorkshire and north Lincolnshire | Existing; confirm current coverage |
| NGED | Midlands, southwest England and south Wales | Existing multi-source CSV/API reconciliation; validate partial/withheld and region counts |
| SSEN Distribution | Northern Scotland incl. islands, central southern England | Existing PowerTrack API; reported vs confirmed counts; unknown status withheld; verify licence |

NI grid generation/demand/carbon/frequency: SONI/EirGrid all-island Smart Grid Dashboard offers NI view; request supported NI-only machine-readable endpoints, sample, licence and scope. All-island values not NI-only values, and GB totals must not be called UK totals. No need to add static installed capacity into current live generation. REPD selected operational >=20MW is dated inventory (October 2026); refresh quarterly, separate from actual output. Optional ENTSO-E transparency platform as secondary source only after relevant GB/NI coverage and terms verified.
Independent provider outage reports can be cross-checked, but NEO and operator's own outage listing may describe same fault. Match canonical identifiers, timestamps and source scope; report confirmed vs reported counts separately. Do not suppress unknown regions by returning zero.
Sources: https://spenergynetworks.opendatasoft.com/p/faq/ ; https://www.spenergynetworks.co.uk/pages/data_information_sharing.aspx ; https://electricitynorthwest.opendatasoft.com/pages/registration_log_in/ ; https://electricitynorthwest.opendatasoft.com/explore/dataset/sp-enw-live-neop/ ; https://nienetworks.opendatasoft.com/explore/dataset/nie-networks-network-faults/ ; https://www.soni.ltd.uk/grid/real-time-system-information .

## 8. Outlook — P1
Shares 24-site model feed with Weather, so same geography and provider failures. No independent warning/forecast; add Met Office NSWWS future warning windows and selective free spot forecasts for underserved areas. NRW 5-day flood risk and SEPA/EA regional outlook when licensed, clearly differentiated from active warnings. Do not add category; show outlook within existing scene. Validate tonight/tomorrow timezone, issue time and expiry.
Source: https://datahub.metoffice.gov.uk/pricing/site-specific ; https://api-portal.naturalresources.wales/product .

## 9. Coastal & marine — P1
EA tide-gauge data and ten Open-Meteo model offshore samples. Tide network is UK partnership, but API browse page explicitly mentions England/Wales/NI; actual Scottish station availability and freshness must be enumerated rather than assumed. Existing fixture includes Scottish ports but fixture does not prove real coverage. No real wave buoy observations, tidal predictions or storm-surge measurements.
- EA station/measure inventory by nation, coverage and last-observation timestamp; identify Scottish islands, west Wales, NI north coast, Irish Sea, southwest approaches and east-coast coverage gaps from actual inventory.
- BODC NTSLF raw data (registration): fallback where near-real-time measured data supported; archive not live. Correct datum comparison.
- Cefas WaveNet buoy network: measured significant wave height/period/direction when available with station-specific licences. Validate automated API/export, actual sample latency and coverage, not website charts.
- NRW sea levels; SEPA coastal hydrometry as compatible observations, keep local datum separate. Official weather warnings overlay via Met Office if permitted.
Sources: https://environment.data.gov.uk/flood-monitoring/doc/tidegauge ; https://environment.data.gov.uk/flood-monitoring/tidegauge/index.html ; https://ntslf.org/tides/uk-network/data-availability ; https://www.bodc.ac.uk/data/hosted_data_systems/sea_level/uk_tide_gauge_network/raw/ ; https://www.cefas.co.uk/data-and-publications/wavenet/ ; https://www.cefas.co.uk/data-and-publications/wavenet/data-policy/ .

## 10. Transport — P0
Current configured: Wales strategic roads, NI motorway/trunk road RSS (actual failing link validation), London TfL road disruptions. No England-wide official source, Scottish road incidents, local-road nationwide feed, rail or measured congestion network. Waze branch pending permission.
- England: National Highways NTIS free DATEX II + Digital Lab closures. England outside London is entirely missing dedicated incident coverage. Covers strategic roads, not all county/local streets. Street Manager free push feed plus D-TRO restrictions for local works/orders; never treat future works as live collision. DfT Find Transport Data for local authorities/combined authorities with gaps (Manchester, West Midlands, Liverpool, West Yorkshire, northeast, Bristol, rural authorities); individual data products must be verified.
- Scotland: approved Traffic Scotland DATEX II; Scottish Road Works Register keyless Disruptions Export for daily registered works, inspect ZIP schema/OGL before implementation. Not live collisions. Islands/local streets coverage still incomplete.
- Wales: existing RSS; request richer DATEX II if available; local council roads beyond trunk network remain gap, especially valleys/rural roads.
- NI: repair TrafficWatchNI using real raw RSS and verified item hosts/paths; all seven entries rejected on deployed V3.0. Do not indiscriminately relax link allowlist. Request approved alternative when feed terms require clickable links not possible on video.
- Waze: partner approval and polygons; reports are crowdsourced, unconfirmed and may duplicate official reports; match by road, direction, location and time; never equate absence of Waze alerts to clear roads.
- Rail: free National Rail Disruptions/Knowledgebase via Rail Data Marketplace for GB, NI Translink separate enquiry. Keep under existing Transport scene. Optional bus, ferry and aviation disruption later (not current road scope); search official data/rights before adding. No individual train/aircraft tracking required.
Sources: https://trafficengland.info/ ; https://nationalhighways.co.uk/our-contribution/innovation-and-technology/digital-lab/data-lab/ ; https://www.traffic.gov.scot/traffic-scotland-developer-hub ; https://roadworks.scot/publications/scottish-road-works-register-open-data ; https://www.gov.uk/guidance/find-and-use-roadworks-data ; https://d-tro.dft.gov.uk/ ; https://www.waze.com/wazeforcities/ ; https://www.nationalrail.co.uk/developers/online-journey-planner-data-feeds/ .

## Prioritised development backlog
1. P0: live NI RSS fix and exact-commit provider probe; separate configured vs live source coverage.
2. P0: NRW and SEPA warning feeds, Met Office NSWWS; avoid warning duplication; EA gauge observations (keyless).
3. P0: SPEN/ENW/NIE power outages and NI grid investigation; reuse reconciliation engine.
4. P0: National Highways/Traffic Scotland; Waze if approval; Scottish roadworks keyless export.
5. P0: resolve Wessex freshness and request Hafren/NI Water; company denominator and unknown monitor accounting.
6. P1: measured UK-AIR; Met Office observed weather; expand representative sampling; buoy/tide coverage inventory; NI hydrometry.
7. P1: local roadworks, rail, NI public transport and free independent outlook.
8. P2: BGS induced events, optional independent seismic catalogue; source-health automation and long-run display acceptance.

## Acceptance and closure criteria
Build a source registry with jurisdiction/coverage polygon or station catalogue, data type, access, licence, approved broadcast usage, quota, last successful source update, last poll, expected denominator, available count and explicit limitations. Keep keys server-side. For each new provider: capture real payload, verify schema, use provider timestamps, bound polling and retry, validate geographical coverage (including boundaries/islands), identify common upstream origin, reconcile duplicate reports, record actual coverage and failures. Test malformed/stale/empty/recovered data and map coordinates; test one source down while other sources continue; verify 1080p rotation, source attribution and no unsupported incident or totals. Commit acceptance evidence with exact revision. No extra categories or paid resources. No claim of exhaustive national coverage until actual inventory comparison is complete.
