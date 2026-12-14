# Britain Live — national coverage gap analysis
**14 December 2026 | Baseline main c6f3a1674241f28283783fc03cf64e5bf5eee8aa (V3.0)**
Companions: [free registration and access checklist](FREE-DATA-ACCESS-CHECKLIST.md) · [Northern Ireland priority workstream](NORTHERN-IRELAND-COVERAGE.md). Northern Ireland is the first geographic remediation priority.

## Completion-first scope — owner direction, 14 December 2026

Close functional and geographic gaps in the existing ten categories before resilience, enrichment or additional providers. A healthy source with adequate subject/jurisdiction coverage is sufficient for this release. Do not add competing providers, redundant station networks, extra earthquake catalogues or additional model layers merely because they are free. Do not interpret an optional distinction such as measured versus modelled weather/air/waves as an automatic release blocker where the existing labelled data meets the agreed subject need. Official warnings, live incidents, river levels and operator outages remain distinct essential subjects; a model or historical inventory is not a substitute. A replacement or supplementary source is in scope only when it repairs a failing feed or supplies demonstrably missing geographic/essential subject coverage. Northern Ireland first; keep existing required tests, freshness and broadcast rights gates. Deferred ideas remain recorded for post-launch resilience. Agents must state which specific gap a proposed integration closes before writing code.

## Coverage Completion Exercise — V3.6 category registers (14 December 2026)

Authoritative per-category record for the completion commission. One PR per category, stacked on #17 (each PR targets the previous category branch so completed work is preserved; GitHub retargets to `main` as each merges). Status vocabulary: COVERED · GAP IDENTIFIED · SOURCE FOUND · IN DEVELOPMENT · IMPLEMENTED · LIVE VERIFIED · DEPLOYED · REGISTRATION REQUIRED · PROVIDER APPROVAL REQUIRED · BLOCKED BY PROVIDER · NO SUITABLE SOURCE FOUND · DEFERRED — POST-LAUNCH ENHANCEMENT. Live-source evidence comes from the commit-bound `Coverage source qualification probe` workflow (branch `probe/coverage-candidates`, never merged) and the existing `Live provider verification` workflow. Merging to `main` (production deploy) requires owner approval in this session, so DEPLOYED is not claimed for any V3.6 row until that happens.

Outstanding PR housekeeping at start: #17 fixed (NI fraction cells shortened to fit the 1080p coverage panel; exact-head CI 49287401984 passed), #10 closed as superseded (diagnostics already on main), #11 closed as out of scope (drought reports are enhancement; deferred backlog D-01).

### Category 2 — Weather (PR: Coverage Completion — Weather)

| Ref | Geographical area | Required data | Existing provider | Actual coverage | Gap identified | Proposed solution | Status |
|---|---|---|---|---|---|---|---|
| CC-W01 | England, Wales, Scotland, NI (all NSWWS regions incl. Orkney & Shetland, Highlands & Eilean Siar, NI) | Official severe-weather warnings | None | No warning source in any nation | Whole-UK essential subject missing | Met Office NSWWS public ArcGIS layer 0 (`Weather_Warnings`), keyless, NSWWS Open Licence; poll 2 min, 10 min hard expiry; centroid only; unedited headline; credit, issue time and delay disclaimer displayed | IMPLEMENTED · LIVE VERIFIED (schema + empty valid layer, see evidence) |
| CC-W02 | East Midlands, South East England | Modelled current weather / outlook sample | Open-Meteo 30 sites | No named sample in either English region (grid only) | Two English regions without a sample | Add Nottingham, Brighton | IMPLEMENTED |
| CC-W03 | Mid Wales inland, north-east Wales | As above | Open-Meteo | Only coastal Welsh samples (Cardiff, Swansea, Aberystwyth, Bangor) | Powys and Wrexham/Flintshire unsampled | Add Llandrindod Wells, Wrexham | IMPLEMENTED |
| CC-W04 | Southern Scotland (Dumfries & Galloway, Borders), Tayside, Orkney | As above | Open-Meteo | Central Belt, NE, Highlands, Shetland, Western Isles only | Three Scottish areas unsampled | Add Dumfries, Dundee, Kirkwall | IMPLEMENTED |
| CC-W05 | Northern Ireland, six counties | As above | Open-Meteo 8 NI sites (#17) | 8/8 at probe 49276243303 | None | — | COVERED |
| CC-W06 | Whole UK | Measured station observations | None (model + EA rain gauges in England) | Model only | Owner direction: measured vs modelled is not a launch blocker where labelled model meets need | Met Office DataHub observations / NOAA METAR | DEFERRED — POST-LAUNCH ENHANCEMENT |

Evidence: probe run 49287900821 (12:37 UTC) and the batch-2 run on `probe/coverage-candidates` (12:58 UTC): service metadata 200; layer 0 fields `weathertype, warninglevel (RED/AMBER/YELLOW), warningheadline, validfromdate, validtodate, issuedDate, warningVersion, warningLikelihood, warningImpact, affectedAreas, whatToExpect…`; `returnCountOnly` = 0 and the Met Office UK RSS channel also had no items (pubDate 12 Dec 10:00 GMT) — consistent "no warnings in force". Item metadata (3f33c180…) states the layer is empty when no warnings are active and that the Met Office does not support this access route; the licence (NSWWS Open Licence) permits commercial reuse and transmission with attribution, issue time, under-5-minute average delay and a delay disclaimer. A failed request marks the subject Offline, never an all-clear. Model site expansion is the same keyless Open-Meteo request (37 coordinates). Blockers: none for launch. DataHub NSWWS registration becomes a resilience item (supported route), not a coverage gap.

### Category 3 — Flooding (PR: Coverage Completion — Flooding)

| Ref | Geographical area | Required data | Existing provider | Actual coverage | Gap identified | Proposed solution | Status |
|---|---|---|---|---|---|---|---|
| CC-F01 | England (all EA areas incl. English side of Dee, Severn, Wye and Tweed/Solway border catchments) | Official flood warnings/alerts | EA flood-monitoring `id/floods` | Reporting | None | — | COVERED |
| CC-F02 | England | Measured river levels, rainfall | EA inland stage (2,856 gauges, #13), EA rainfall (867, #16) | Reporting | None | — | COVERED |
| CC-F03 | Wales — all four NRW flood-warning regions, Welsh side of Dee/Severn/Wye | Official flood warnings/alerts | None | EA API returns no Welsh flood areas (probe: `floodAreas?county=Powys` → 0 items) | Whole nation missing | NRW API portal "Live Flood Warnings & Alerts" (free subscription key) | REGISTRATION REQUIRED |
| CC-F04 | Wales | Measured river/rain/sea levels | None | None | Whole nation missing | NRW API portal "River Levels, Rainfall and Sea Data" (same account) | REGISTRATION REQUIRED |
| CC-F05 | Scotland — 326 flood warning areas and regional alert areas incl. islands | Official flood warnings/alerts | None | SEPA public pages only (floodline.sepa.org.uk/live-flood-information is HTML; no published machine feed) | Whole nation missing | SEPA Floodline API via ffw@sepa.org.uk (SEPA data publication page lists "Request access") | PROVIDER APPROVAL REQUIRED |
| CC-F06 | Scotland | Measured river/loch levels | SEPA KiWIS (345 stations) | Reporting | None | — | COVERED |
| CC-F07 | Northern Ireland | Official flood warnings | n/a | NI has no public flood-warning service equivalent to GB (DfI Flood Incident Line; Met Office warnings) | Not a data gap — previously shown as "Missing" | Coverage cell now `not_applicable` ("No service"); Met Office NSWWS warnings (CC-W01) cover NI weather risk | IMPLEMENTED |
| CC-F08 | Northern Ireland — 130 DfI river/lough stations, public subset (e.g. Lough Neagh, Erne, Foyle, Bann, Lagan) | Measured river/lough levels | None | Hydromet Cloud viewer only (HTTP 302 session redirect for direct requests in both probe batches); DfI page lists no API, OGL v3 | Whole nation missing | DfI Rivers enquiry for supported bulk/API access (owner action) | PROVIDER APPROVAL REQUIRED |
| CC-F09 | Cross-border catchments (Dee, Severn, Wye, Tweed, Solway, Foyle/Erne with ROI) | Warnings | EA for English side only | Partial | Welsh/Scottish sides follow CC-F03/F05; Foyle/Erne ROI side out of UK scope | Dedup by issuer + warning ID once NRW/SEPA connected | GAP IDENTIFIED (depends on F03/F05) |
| CC-F10 | Whole UK | Modelled river discharge (GloFAS) | — | — | Not a substitute for warnings or measured levels; non-commercial licence | — | DEFERRED — POST-LAUNCH ENHANCEMENT (KL-08, not to be presented as warnings) |

Evidence: probe batches 1–2 (NRW warnings page URL 404, SEPA updates redirect to HTML page, Hydromet 302, EA Powys 0 items). The Flooding scene note now names the missing Welsh and Scottish services and states that NI has no public flood-warning service, so "England only" totals are never read as UK totals. No adapter is written for NRW/SEPA/DfI until real keyed schema is available.

### Category 4 — Earthquakes (PR: Coverage Completion — Earthquakes) — review closed, no code

| Ref | Geographical area | Required data | Existing provider | Actual coverage | Gap identified | Proposed solution | Status |
|---|---|---|---|---|---|---|---|
| CC-Q01 | England, Wales, Scotland, Northern Ireland and surrounding UK waters (North Sea, Irish Sea, Channel, Atlantic margin) | Recent felt/instrumental earthquakes | BGS recent-events GeoRSS (UK national seismic monitoring authority) | Reporting — live probe on #18 head (run 49293011363, 13:06 UTC): 48 events, 48 mapped | None. BGS remit is the whole UK incl. NI and offshore; detection threshold lower onshore than far offshore (documented caveat, not a gap) | — | COVERED |
| CC-Q02 | UK | Induced seismicity classification | BGS induced GeoRSS (#15) | Reporting (0 entries at sample — valid empty) | None | — | COVERED |
| CC-Q03 | UK and adjacent waters | Independent cross-check | EMSC FDSN (#15), 3 mapped at sample | Reporting, used only as matching evidence, never additive | None | — | COVERED |
| CC-Q04 | — | Further catalogues (USGS etc.) | — | — | Would duplicate BGS coverage | — | DEFERRED — POST-LAUNCH ENHANCEMENT (not to be added) |

No code changes: the category is geographically complete for all four nations. Remaining caveat (small offshore events below detection) is a physical monitoring limit, already stated on screen ("detection limits apply").

### Category 5 — Air quality (PR: Coverage Completion — Air Quality) — review closed, shared code in Weather PR

| Ref | Geographical area | Required data | Existing provider | Actual coverage | Gap identified | Proposed solution | Status |
|---|---|---|---|---|---|---|---|
| CC-A01 | All nine English regions | Air quality (labelled European AQI model, PM2.5, PM10, NO2, O3) | CAMS via Open-Meteo, sampled sites | Before: East Midlands and South East had no sample | Two regions unsampled | Same `SITES` list as Weather: Nottingham, Brighton added (CC-W02) | IMPLEMENTED (live 37/37 on #18 head, run 49293011363) |
| CC-A02 | Wales — mid (Powys) and north-east (Wrexham/Deeside) | As above | As above | Coastal samples only | Two areas unsampled | Llandrindod Wells, Wrexham (CC-W03) | IMPLEMENTED |
| CC-A03 | Scotland — Dumfries & Galloway/Borders, Tayside, Orkney | As above | As above | Not sampled | Three areas unsampled | Dumfries, Dundee, Kirkwall (CC-W04) | IMPLEMENTED |
| CC-A04 | Northern Ireland — six counties | As above | 8 NI sites (#17) | 8/8 | None | — | COVERED |
| CC-A05 | Whole UK (AURN ~225 sites; DAERA NI network; Welsh and Scottish networks) | Measured pollutant concentrations / UK DAQI | None | Model only, clearly labelled "not UK DAQI" | Measured data type, not a geographic gap. Owner direction: labelled model meets launch need. Defra SOS timed out, NI SOS timed out, NI KMZ 404 in earlier probes | UK-AIR / DAERA official services; Defra and DAERA contacts | DEFERRED — POST-LAUNCH ENHANCEMENT (KL-03/KL-07, NI-09) |

No duplicate air source added. Measured and modelled remain separately labelled; the scene already states "Model estimates, not UK DAQI".

### Category 6 — Storm overflows (PR: Coverage Completion — Storm Overflows) — audit by sewerage company territory

Live sample: #18 head provider probe, run 49293011363, 13:05 UTC (monitors / monitors with a current status / active).

| Ref | Sewerage territory | Required data | Existing provider | Actual coverage at sample | Gap identified | Proposed solution | Status |
|---|---|---|---|---|---|---|---|
| CC-S01 | Thames Water (London, Thames Valley) | Near-real-time EDM status | Stream ArcGIS | 573 / 545 / 0 | None | — | COVERED |
| CC-S02 | Southern Water (Kent, Sussex, Hampshire, IoW) | As above | Stream ArcGIS | 1,006 / 1 / 0 | Feed current (newest 12:22 UTC) but `LastUpdated` is per-monitor last change, so most monitors fall outside the 3-hour current-status rule and are shown as unknown (never as stopped). Two "Start" records date from Oct 2026 and are correctly withheld | Keep conservative rule; not a geographic gap | COVERED (status completeness limited by provider timestamp semantics) |
| CC-S03 | Wessex Water | As above | Stream | 1,427 / 1,406 / 1 | None (recovered, BL-G11) | — | COVERED |
| CC-S04 | Northumbrian Water (NE England; Essex & Suffolk is water-supply only) | As above | Stream | 1,578 / 9 / 0 | Same last-change semantics as S02; 102 monitors provider-flagged Offline (-1) | As S02 | COVERED (limited) |
| CC-S05 | South West Water (incl. Bournemouth Water area is supply-only) | As above | Stream | 1,342 / 1,298 / 17 | None | — | COVERED |
| CC-S06 | United Utilities (NW England) | As above | Stream | 2,255 / 2,209 / 14 | None | — | COVERED |
| CC-S07 | Anglian Water | As above | Stream | 1,438 / 1,374 / 2 | None | — | COVERED |
| CC-S08 | Severn Trent Water (Midlands; feed contains only Company = "Severn Trent Water", 9 monitors west of 3°W/north of 52°N i.e. border) | As above | Stream | 2,417 / 2,409 / 1 | None | — | COVERED |
| CC-S09 | Yorkshire Water | As above | Stream | 2,178 / 2,135 / 3 | None | — | COVERED |
| CC-S10 | Dŵr Cymru Welsh Water (most of Wales, Herefordshire/Deeside fringes) | As above | Public map ArcGIS | 2,360 / 96 / 49 | Map publication timestamp, many "Under Investigation"/aged | — | COVERED (indicative map status) |
| CC-S11 | Hafren Dyfrdwy (mid-Wales: Powys parts, Wrexham, north-east Wales/Dee) | As above | None | Missing | Territory without live data. ArcGIS search (probe batch 3): only "Hafren Dyfrdwy Event Duration Monitoring 2025" (annual return) and APR datasets under SevernTrent2; not in the Severn Trent live feed | Ask Hafren Dyfrdwy / Severn Trent for live EDM (Stream-equivalent) access | BLOCKED BY PROVIDER (no published live feed) |
| CC-S12 | Scottish Water (all Scotland) | As above | Scottish Water NRT API | 2,091 records but newest `LAST_TRANSMITTED_DATETIME` 09:25 UTC at 13:15 probe → correctly shown Offline (3-hour rule) | Provider freshness outage at sample time, not a coverage gap | Monitor; no substitute (SAS/Rivers Trust maps consume the same data) | COVERED (provider overdue at sample) |
| CC-S13 | Northern Ireland Water (all NI) | As above | None | Missing | Only "NIW Predicted Overflow Assets Data May24" (DAERA, static inventory) and annual 2025 spill data found | NI Water enquiry for live EDM, denominator, licence | BLOCKED BY PROVIDER (no published live feed) |

Annual EDM returns (Rivers Trust 2023–2025, HD 2025) are historical and are not shown as live activity. No code change: the coverage matrix already shows Wales Partial (Hafren missing) and NI Missing with those notes.

### Category 7 — Energy and power (PR: Coverage Completion — Energy)

| Ref | Geographical area | Required data | Existing provider | Actual coverage | Gap identified | Proposed solution | Status |
|---|---|---|---|---|---|---|---|
| CC-E01 | Northern Ireland | System demand (actual) | SONI/EirGrid legacy `DashboardService.svc` | Unavailable: HTTP 503 (probe batch 2) — the deployed adapter had never reported | Feed broken by provider endpoint retirement | Current Smart Grid Dashboard `/api/chart/?region=NI&chartType=demand&areas=demandactual` — keyless, same open-data licence, `SYSTEM_DEMAND` 15-min rows, latest 13:00 at 13:08 UTC probe | IMPLEMENTED · LIVE VERIFIED (schema) |
| CC-E02 | Northern Ireland | System generation (actual) | None | Missing | NI generation absent (GB generation must not stand in) | Same API, `chartType=generation&areas=generationactual`, field `GEN_EXP` (1,136 MW at 00:00 sample) | IMPLEMENTED · LIVE VERIFIED (schema) |
| CC-E03 | Northern Ireland | Wind output (actual) | Legacy vargen export (HTTP 500 .NET host failure) | Unavailable | Provider side: new API `chartType=wind` returned 502 "Upstream unavailable" for NI and ALL in batches 3–4 | Adapter moved to the current API with strict `WIND_ACTUAL` field check, so it reports automatically when SONI restores the series; never substituted | IMPLEMENTED · BLOCKED BY PROVIDER (upstream 502 at sample) |
| CC-E04 | Northern Ireland | Frequency, carbon intensity | None | Missing | Not published as NI-only machine series (all-island only) | Do not substitute all-island/ROI | NO SUITABLE SOURCE FOUND |
| CC-E05 | England, Wales, Scotland | GB demand, generation, frequency, carbon, price | Elexon BMRS, NESO Carbon Intensity | Reporting | None — explicitly labelled Great Britain, not UK | — | COVERED |
| CC-E06 | London, South East and East of England | Distribution outages | UK Power Networks ODS | Reporting (one transient read timeout in run 49293011363) | None | — | COVERED |
| CC-E07 | North East England, Yorkshire, north Lincolnshire | Distribution outages | Northern Powergrid ODS | 39 incidents / 1,017 customers at sample | None | — | COVERED |
| CC-E08 | Midlands, South West England, South Wales | Distribution outages | NGED Connected Data | 38 incidents / 590 customers | None | — | COVERED |
| CC-E09 | North of Scotland incl. Highlands and islands; central southern England | Distribution outages | SSEN PowerTrack | 17 incidents / 230 customers | None | — | COVERED |
| CC-E10 | Central and southern Scotland (Glasgow, Edinburgh, Dumfries & Galloway, Borders, Fife, Ayrshire), North Wales, Merseyside, Cheshire, north Shropshire | Distribution outages | None | Missing | SP Energy Networks territory uncovered | SPEN Open Data Portal, Distribution Network Live Outages (SPEN_026) — free registration/API key | REGISTRATION REQUIRED |
| CC-E11 | North West England: Greater Manchester, Lancashire, Cumbria, parts of Cheshire/Derbyshire | Distribution outages | None | Missing | Electricity North West territory uncovered | ENW ODS `live_incidents` — anonymous request returns HTTP 403 (batch 1); free registration/API key | REGISTRATION REQUIRED |
| CC-E12 | Northern Ireland (all) | Distribution outages | None | Missing | NIE Networks territory uncovered | NIE ODS `nie-networks-network-faults` — anonymous HTTP 403 (batch 1); free registration/API key | REGISTRATION REQUIRED |
| CC-E13 | GB | Renewable project inventory | DESNZ REPD Q3 2026 | Dated inventory, labelled | None | Quarterly refresh | COVERED |

Outages.uk aggregator remains optional/secondary (BL-G07) and is not registered: direct operator keys close the same gaps with clear rights. When SPEN/ENW/NIE keys are added the existing `powercuts` reconciliation and the coverage-matrix operator rows already expect these three operators.

### Category 8 — Weather outlook (PR: Coverage Completion — Outlook)

| Ref | Geographical area | Required data | Existing provider | Actual coverage | Gap identified | Proposed solution | Status |
|---|---|---|---|---|---|---|---|
| CC-O01 | All nine English regions, mid/NE Wales, south Scotland, Tayside, Orkney | 3-day daily model forecast | Open-Meteo daily (shared `SITES`) | Same regional holes as Weather before CC-W02–W04 | As CC-W02–W04 | Shared site list (37 sites) — no new provider | IMPLEMENTED (via #18) |
| CC-O02 | Northern Ireland | 3-day forecast | Open-Meteo 8 NI sites | 8/8 | None | — | COVERED |
| CC-O03 | England, Wales, Scotland, NI | Official forward warnings for the outlook days | None (outlook stated "not a severe-weather warning") | Missing | Outlook days showed no official warning context | Reuse the NSWWS feed from CC-W01 (no new provider): per-day panel of Met Office warnings whose validity overlaps the displayed day (Europe/London date), counts by level, top warning, nations, licence credit; unavailable feed shown as "not an all-clear" | IMPLEMENTED |
| CC-O04 | Wales, Scotland, England | Official flood outlooks (NRW 5-day, SEPA Scottish Flood Forecast, FFC) | None | Missing | Flood outlook subject absent | NRW 5-day Flood Risk (same NRW subscription as CC-F03); SEPA forecast is web-only | REGISTRATION REQUIRED (NRW) / NO SUITABLE SOURCE FOUND (SEPA, FFC machine feed) |
| CC-O05 | UK | Independent forecast resilience | MET Norway 4 capitals (#16) | Reporting | Resilience only | — | DEFERRED — POST-LAUNCH ENHANCEMENT (no further models) |

### Category 9 — Coastal and marine (PR: Coverage Completion — Coastal)

Inventory (probe batch 2, EA `stations?type=TideGauge`): 43 network stations = 41 UK + Jersey and Port Erin (Crown Dependencies, excluded from UK denominators). Live provider probe on #18 head: 34 fresh gauge readings.

| Ref | Geographical area | Required data | Existing provider | Actual coverage | Gap identified | Proposed solution | Status |
|---|---|---|---|---|---|---|---|
| CC-C01 | England coast (22 gauges: Scilly to North Shields incl. Severn estuary, Thames, Wash, Humber, Morecambe Bay, Cumbria) | Measured sea level | EA/UKCFF tide gauge network | Reporting; Avonmouth Portbury, Hinkley Point, Harwich, Washpile stale at earlier samples | None geographic; individual stale gauges are provider telemetry | — | COVERED |
| CC-C02 | Wales coast (7: Newport, Mumbles, Milford Haven, Fishguard, Barmouth, Holyhead, Llandudno) | As above | As above | Reporting; Mumbles, Fishguard stale at earlier samples | None geographic | — | COVERED |
| CC-C03 | Scotland coast (10: Portpatrick, Millport, Leith, Tobermory, Aberdeen, Ullapool, Stornoway, Wick, Kinlochbervie, Lerwick) | As above | As above | Reporting; Ullapool, Stornoway stale at earlier samples | Orkney has no network gauge; east coast between Leith and Aberdeen unsampled | No other official real-time Scottish gauge feed (SEPA KiWIS coastal hydrometry is local datum, BODC is delayed) | COVERED (network limit recorded) |
| CC-C04 | Northern Ireland coast (Bangor, Portrush) | As above | As above | 2/2 fresh (#17 probe 49276243303) | South Down/Carlingford and Lough Foyle not in network | — | COVERED (network limit) |
| CC-C05 | Surrounding seas (Western Approaches, Channel, S/N North Sea, Cardigan Bay, Irish Sea, North Channel, Outer Hebrides, Shetland) | Wave height/period | Open-Meteo marine model, 10 samples | 10/10 at probe | None — labelled model | — | COVERED |
| CC-C06 | Overview accuracy | Per-nation gauge reporting | Registry ignored gauges ("inventory not verified") | — | Overview understated measured coastal coverage | Coverage matrix Coastal row now shows reporting/expected UK gauges per nation (n/n), Crown Dependencies excluded, Orkney limit noted | IMPLEMENTED |
| CC-C07 | UK | Measured waves (Cefas WaveNet), BODC, CCO | — | — | Not a geographic gap (model covers all seas); owner direction | — | DEFERRED — POST-LAUNCH ENHANCEMENT (KL-01, KL-06) |

### Category 10 — Transport (PR: Coverage Completion — Transport)

| Ref | Geographical area / network | Required data | Existing provider | Actual coverage | Gap identified | Proposed solution | Status |
|---|---|---|---|---|---|---|---|
| CC-T01 | Northern Ireland — all roads published by DfI TICC (motorways, A/B roads, urban; e.g. A26 Ballymena, A32 Omagh, M1 Craigavon, Belfast) | Live road incidents | TrafficWatchNI incidents RSS | **Failing in production**: every item rejected ("7 non-approved links", run 49293011363) because the feed has no per-item links | NI live incidents never displayed | Re-read the published RSS terms (probe + terms page): free commercial use if DfI TICC is credited and "all URLs in the feed are preserved and remain functional". The only URL supplied is the channel link, now preserved (https, same host/path) as the item URL; per-item links are still used when present. Feed retains cleared and months-old notices, so only unresolved notices from the last 48 h are shown; resolved wording ("reopened/cleared") excluded | IMPLEMENTED (unit-tested against the live item shape: opaque guid, pubDate, CDATA) |
| CC-T02 | Northern Ireland — roadworks across all council areas | Registered roadworks / lane and road closures | None (DfI Temporary Traffic Restrictions ArcGIS app: licence "for viewing only. Data can not be downloaded" — not reusable) | Missing | NI registered works absent | TrafficWatchNI roadworks RSS (same terms), 1,307 items, 735 KB; parse each item's published "from HH:MM on … to HH:MM on …" window (Europe/London) and show only works within their dates; items without a parseable window are excluded, never guessed. Polled every 30 min. No coordinates published → list only, stated on screen | IMPLEMENTED |
| CC-T03 | Northern Ireland | Events | TrafficWatchNI events RSS | Valid empty at sample | — | Not added (empty; no gap evidence) | DEFERRED — POST-LAUNCH ENHANCEMENT |
| CC-T04 | England strategic road network (motorways and major A roads, all regions outside London) | Live incidents, closures | None | Missing | Whole English SRN outside London uncovered | National Highways Digital Lab "Road and Lane Closures v2.0" (incl. unplanned-event closures since Mar 2025) or NTIS DATEX II — both free registration; legacy hatrafficinfo DATEX feed times out, old RSS page 404 | REGISTRATION REQUIRED |
| CC-T05 | England local roads (all highway authorities) | Registered roadworks, traffic orders | None (London only via TfL) | Missing | Local works outside London absent | DfT Street Manager open data (free registration, push) and D-TRO | REGISTRATION REQUIRED |
| CC-T06 | Scotland trunk road network | Live incidents | None | Missing (registered works covered by SRWR, #16) | Live incidents absent | Traffic Scotland DATEX II (approved subscribers); legacy RSS feeds now 404 on traffic.gov.scot (probe batch 1) | PROVIDER APPROVAL REQUIRED |
| CC-T07 | Scotland all roads | Registered roadworks | SRWR daily export | Reporting (4,247 phases) | None | — | COVERED |
| CC-T08 | Wales trunk roads | Incidents/events | Traffic Wales RSS | Reporting | Local council roads uncovered | No all-Wales local feed found | NO SUITABLE SOURCE FOUND (local roads) |
| CC-T09 | London | Road disruptions | TfL | Reporting (91) | None | — | COVERED |
| CC-T10 | Great Britain rail | Disruption | None | Missing | GB rail absent | National Rail Disruptions/Knowledgebase via Rail Data Marketplace (free registration) | REGISTRATION REQUIRED |
| CC-T11 | London rail (Underground, Overground, Elizabeth line, DLR, tram) | Line status | — | Missing | London-only part of rail gap | TfL Line Status API, keyless (probe batch 1: HTTP 200). Not wired in this PR: a London-only rail panel would read as UK rail status; implement together with CC-T10 once RDM access exists | SOURCE FOUND |
| CC-T12 | Northern Ireland rail and bus | Disruption | None | Missing | NI public transport absent | Translink Open Data API key via servicedata@translink.co.uk | REGISTRATION REQUIRED |
| CC-T13 | UK | Measured congestion | None | Missing | Congestion is a separate subject; road notices are not congestion | Waze for Cities (partner approval); NH NTIS journey times (registration) | PROVIDER APPROVAL REQUIRED |

Live incidents, registered roadworks, planned closures and congestion stay distinct: the NI roadworks phase is titled "registered roadworks … not live incidents" and the Scotland register remains separate from the absent Traffic Scotland incident feed.

### Category 1 — Overview reconciliation (PR: Coverage Completion — Overview) — completed last

Checks against the reviewed categories: (1) headline cards remain scoped — flood alerts "Environment Agency · England", overflows "n of 11 company feeds reporting", wind "n UK locations · model mean", air "CAMS model" — none presented as UK totals; (2) unavailable feeds render "—"/Offline, never zero (existing stale-data browser assertion retained); (3) the coverage matrix now reflects every V3.6 change: Weather warnings Reporting ×4 (CC-W01), NI flood warnings "No service" (CC-F07), NI grid demand+generation+wind sources (CC-E01–E03), tide gauges n/n per nation (CC-C06), NI road traffic incidents + registered works (CC-T01–T02); (4) GB grid figures labelled Great Britain, NI separately; (5) no matrix rows added — the 12-row 1080p fit assertion still passes. No Overview redesign.

#### V3.6 national coverage matrix (after PRs #17–#27; live probe 13:35 UTC on #26 head)

| Category / subject | England | Wales | Scotland | Northern Ireland |
|---|---|---|---|---|
| Weather model | Partial: 22 sites, all 9 regions | Partial: 6 sites incl. Powys, Wrexham | Partial: 10 sites incl. Orkney, Shetland, Western Isles, Tayside, D&G | Partial: 8/8 sites, all six counties |
| Official weather warnings | **Reporting** (NSWWS) | **Reporting** | **Reporting** | **Reporting** |
| Flood warnings | Reporting (EA) | Missing — NRW registration | Missing — SEPA approval | No service (none exists) |
| River levels | Partial (EA 2,819 gauges) | Missing — NRW registration | Partial (SEPA 344) | Missing — DfI enquiry |
| Rainfall gauges | Reporting (EA 868) | Missing (NRW) | — | — |
| Earthquakes | Reporting (BGS) | Reporting | Reporting | Reporting |
| Air quality (model) | Partial: all 9 regions | Partial | Partial | Partial 8/8 |
| Storm overflows | Partial: 9/9 English companies configured | Partial: Welsh Water; Hafren Dyfrdwy blocked by provider | Partial: Scottish Water (overdue at sample) | Missing — NI Water blocked by provider |
| Grid (system) | Reporting (GB) | Reporting (GB) | Reporting (GB) | Partial: demand + generation live; wind upstream 502 |
| Power cuts | Partial: UKPN, NPg, NGED, SSEN; ENW missing | Partial: NGED; SPEN (north) missing | Partial: SSEN; SPEN (central/south) missing | Missing — NIE registration |
| Daily outlook | Partial + NSWWS per-day warnings | Partial + warnings | Partial + warnings | Partial 8/8 + warnings |
| Coastal (tide gauges / waves) | 22-gauge network + wave model | 7-gauge network + model | 10-gauge network (no Orkney gauge) + model | 2-gauge network + model |
| Road incidents | Partial: London only; SRN needs NH registration | Partial: trunk roads | Missing live incidents (approval); registered works Reporting | **Reporting** (TrafficWatchNI, 48 h unresolved) |
| Registered roadworks | London (TfL) only; Street Manager registration | — | Reporting (SRWR) | **Reporting** (TrafficWatchNI, 167 current at sample) |
| Rail disruption | Missing — RDM registration (TfL status found) | Missing — RDM | Missing — RDM | Missing — Translink key |

#### Completed integrations (V3.6)

| Integration | Gap closed | PR | Live evidence |
|---|---|---|---|
| Met Office NSWWS warnings (`weather_warnings`) | Official warnings, all four nations (CC-W01), Outlook warning context (CC-O03) | #18, #24 | Available, 0 warnings in force (13:06, 13:19, 13:25, 13:35 UTC) |
| Regional model sites (+7) | East Midlands, South East, mid/NE Wales, D&G, Tayside, Orkney (CC-W02–04, CC-A01–03, CC-O01) | #18 | weather 37/37, air 37/37 |
| NI flood service state | NI shown "No service", not "Missing" (CC-F07) | #19 | Unit-tested |
| SONI current dashboard API | NI demand restored, NI generation added (CC-E01–E02) | #23 | 53–54 rows each, latest within 15 min |
| Tide gauge accounting | Overview coastal accuracy (CC-C06) | #25 | 34 fresh of 41 UK gauges |
| TrafficWatchNI incidents (repaired) | NI live road incidents (CC-T01) | #26 | Available (0 current unresolved in last 48 h at 13:35) |
| TrafficWatchNI roadworks (`traffic_ni_works`) | NI registered roadworks (CC-T02) | #26 | Available, 167 current |

#### Pull request register

| PR | Category | Type | Exact-head broadcast CI | Merge / deploy |
|---|---|---|---|---|
| #17 | NI parity (pre-existing, fixed) | Code | 49287401984 success | Merged 14 Dec 14:54–14:55 UTC · DEPLOYED (Railway 7c069cf6, 1af2d18) |
| #18 | Weather | Code | 49293011428 success | Merged 14 Dec 14:54–14:55 UTC · DEPLOYED (Railway 7c069cf6, 1af2d18) |
| #19 | Flooding | Code | 49294109874 success | Merged 14 Dec 14:54–14:55 UTC · DEPLOYED (Railway 7c069cf6, 1af2d18) |
| #20 | Earthquakes | Docs | n/a (docs only) | Merged 14 Dec 14:54–14:55 UTC · DEPLOYED (Railway 7c069cf6, 1af2d18) |
| #21 | Air quality | Docs (code in #18) | n/a | Merged 14 Dec 14:54–14:55 UTC · DEPLOYED (Railway 7c069cf6, 1af2d18) |
| #22 | Storm overflows | Docs | n/a | Merged 14 Dec 14:54–14:55 UTC · DEPLOYED (Railway 7c069cf6, 1af2d18) |
| #23 | Energy | Code | 49295622494 success | Merged 14 Dec 14:54–14:55 UTC · DEPLOYED (Railway 7c069cf6, 1af2d18) |
| #24 | Outlook | Code | 49296116721 success | Merged 14 Dec 14:54–14:55 UTC · DEPLOYED (Railway 7c069cf6, 1af2d18) |
| #25 | Coastal | Code | 49296626793 success | Merged 14 Dec 14:54–14:55 UTC · DEPLOYED (Railway 7c069cf6, 1af2d18) |
| #26 | Transport | Code | 49298673658 (see PR) | Merged 14 Dec 14:54–14:55 UTC · DEPLOYED (Railway 7c069cf6, 1af2d18) |
| #27 | Overview reconciliation | Docs | n/a | Merged 14 Dec 14:54–14:55 UTC · DEPLOYED (Railway 7c069cf6, 1af2d18) |

All V3.6 PRs were merged in order on owner approval and deployed: Railway deployment 7c069cf6-099b-48ad-814a-2c5da317d6b5 (commit 1af2d18) SUCCESS. Production logs after start-up show only the known `energy_ni_wind` HTTP 502 (SONI upstream). `Live provider verification` fails overall on every head because of known external gaps (power operators, Scottish Water overdue, NI wind 502); no readiness check was weakened.

#### Outstanding gaps (genuine, after V3.6)
1. Wales flood warnings, river/rain levels, flood outlook — NRW registration.
2. Scotland flood warnings — SEPA approval.
3. NI river and lough levels — DfI Rivers enquiry.
4. Power cuts: SPEN (central/south Scotland, North Wales, Merseyside, Cheshire), ENW (NW England), NIE (all NI) — registration.
5. NI wind output — SONI upstream 502 (adapter ready).
6. Storm overflows: Hafren Dyfrdwy, NI Water — no live feed published.
7. England strategic roads — National Highways registration; England local works — Street Manager/D-TRO.
8. Scotland live road incidents — Traffic Scotland approval.
9. Rail: GB (RDM registration), NI (Translink key); TfL line status ready to add with GB rail.
10. Congestion — Waze/NTIS approval.

#### Deferred post-launch backlog (not implemented by design)
D-01 drought/water-resources reports (#11) · D-02 measured weather observations (DataHub/METAR) · D-03 measured air quality (UK-AIR, DAERA, Sensor.Community) · D-04 measured waves (WaveNet, CCO, Irish buoys) · D-05 GloFAS discharge (never as warnings) · D-06 further seismic catalogues · D-07 extra forecast models · D-08 TrafficWatchNI events feed · D-09 NI frequency/carbon (no NI-only series).

#### Handover — exact next task
After owner merges: verify Railway deployment of `main`, `/api/live` shows `weather_warnings`, `energy_ni_generation`, `traffic_ni_works`; then implement the first owner-provided key (recommended order: NRW → SPEN/ENW/NIE → National Highways → RDM). For every new key: real sample → schema → adapter → coverage_registry entry (operator/nation rows already exist for SPEN/ENW/NIE) → tests → 1080p smoke. Probe tooling: `checks/coverage_probe.py` + workflow on branch `probe/coverage-candidates` (never merge).

## Live work register — update 14 December 2026 (V3.5 Northern Ireland parity pass)

This table is the current operational backlog; the historical coverage matrix below is the V3.0 baseline, not a claim that open PRs are deployed. Agents: select one item, note the branch/PR and date here before duplicating work, and update the row with commit, live sample, CI, deployment and remaining limitations. Status sequence: OPEN → IN DEVELOPMENT → PR/TESTING → MERGED → LIVE VERIFIED; BLOCKED is a separate state with explicit next action. Never mark complete on fixture evidence alone. Keep owner signup actions in the companion checklist.

| ID | Priority | Work item | Current state / evidence | Next action |
|---|---|---|---|---|
| BL-G01 | P0 | Overview coverage indicators | MERGED/DEPLOYED #14; [#17](https://github.com/rhysllwydlewis/Britain-Live/pull/17) adds explicit NI model site reporting counts on the existing matrix | Verify NI sample fractions and broader geographic completeness; see NI-01 |
| BL-G02 | P0 | EA inland stage levels | LIVE VERIFIED at sampled time: [#13](https://github.com/rhysllwydlewis/Britain-Live/pull/13) merged b85a470; Railway deployment 4756eb67-0aef-4c0a-a60f-138976ef7291 SUCCESS; [real probe](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49265471214) 2,856 gauges; exact merge integration and degraded-motion passed | Retain normal freshness monitoring; catalogue-level completeness not yet assessed |
| BL-G03 | P0 | NI road-feed validation | BLOCKED: [all six road feeds checked](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49269741372) at 10:54 UTC. Incidents 7/0 official links, roadworks 1,307/0, events and three Belfast feeds empty. #14 safe GUID handling deployed. | Ask Belfast.TICC@infrastructure-ni.gov.uk for functional links/explicit approved alternative and video rights; no guessed URLs or blanket allowlist relaxation |
| BL-G04 | P0 | NRW warning and hydro | BLOCKED: [three official API products](https://api-portal.naturalresources.wales/product) confirmed, account/subscription needed | Owner subscribes; obtain redacted live schema, keys and coverage; separate warnings/stage/outlook |
| BL-G05 | P0 | SEPA warning feed | BLOCKED: provider agreement; [legacy catalogue](https://oct25legacy.sepa.in/environment/environmental-data/) lists ffw@sepa.org.uk for Floodline API | Request current contact/approved no-cost API, sample and video terms; existing stage feed works |
| BL-G06 | P0 | Met Office NSWWS/observations | PARTIAL DISCOVERY: #16 public ESRI layer 0 polygon schema and count query verified (0 records at sample); MeteoAlarm empty at earlier sample. Primary DataHub account outstanding. | Obtain DataHub key or full NSWWS licence and actual populated records, confirm video/style conditions, issue/expiry and geometry; no empty-feed all-clear or activation yet |
| BL-G07 | P0 | SPEN, ENW, NIE outage operators | BLOCKED: direct registration confirmed, ENW open live_incidents is registered-only; NEO shared dataset restricted. [Outages.uk API](https://outages.uk/developers) offers early-access free key (10/min) as optional secondary source; no key or operator rights validated | Owner registers for direct sources first; optional aggregator only after approved terms, positive per-operator attribution and status freshness; never sum duplicates or accept paid tier |
| BL-G08 | P0 | NI power-system data | MERGED/DEPLOYED #14, upstream still unavailable: [exact merge probe](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49268973713) NI demand 503, wind 500; SONI site still advertises NI data and open-data licence | Contact SONI for supported endpoint/contract and actual live samples; do not substitute ROI/all-island or silently stale data |
| BL-G09 | P0 | National Highways, Traffic Scotland | BLOCKED: register for NTIS and current v2.0 closures (10 calls/minute), Scotland approved DATEX II receiver | Obtain agreements/sample; check exact transport protocol and expiry; no paid account |
| BL-G10 | P0 | Waze | MERGED/DEPLOYED #14, #12 closed as superseded; disabled unless approved feed URL and explicit partner broadcast approval configured | Owner applies, approved URL/polygon/rights and live schema required; no paid tier |
| BL-G11 | P0 | Wessex Water freshness | LIVE VERIFIED at sampled time: [10:36 probe](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49266708947) 1,427 rows; newest 10:33:17 UTC, all 11 configured overflow companies available (18,665 rows) | Keep existing documented Stream feed; monitor freshness; no need to replace recovered source |
| BL-G12 | P0 | NI Water/Hafren Dyfrdwy | BLOCKED: NI Water published 2025 data/inventory, no verified public current feed. Hafren official [map documentation](https://www.hdcymru.co.uk/in-my-area/about-our-storm-overflow-map/) says 15-minute EDM monitoring and a public map; current linked map inaccessible and no supported licensed machine feed verified | Ask both for live EDM contract, asset IDs, denominator, timing and rights; no annual spill counts presented as live |
| BL-G13 | P1 | Scottish registered roadworks | MERGED/DEPLOYED #16: 4,247 mapped phases passed direct probe; head integration 49272735459 passed, merge f9fd548 Railway SUCCESS | Verify continued daily freshness and exact merge acceptance; live traffic remains separate |
| BL-G14 | P1 | UK-AIR measured pollutants | BLOCKED/INVESTIGATION: GB SOS timed out and RSS 404. NI dedicated DAERA OGL SOS/KMZ and spatial registry identified; #17 read-only probes | NI-09 priority; actual fresh observations, units, averaging, source attribution, and QC required |
| BL-G15 | P1 | EA rainfall and NI river gauges | EA rainfall MERGED/DEPLOYED #16, 867 mapped at live probe; NI component now priority P0 in NI-03, DfI Hydromet public subset officially identified | Verify DfI supported access, stage datum/timestamps; NRW account still needed |
| BL-G16 | P1 | Coastal measured waves/tide inventory | PARTIAL: EA 34/43 stations fresh at sampled time (catalogue includes Crown Dependencies); Cefas WaveNet holding 21682, recordset 12651, 10,131 measurement rows, actual dated Tz samples and export link verified via #16 probe | Verify full export, UTC convention, Hs units/QC/latest timestamps and station coverage before adapter; CCO free domain-specific key optional; investigate nine absent/stale tide stations |
| BL-G17 | P1 | Local roadworks/rail | BLOCKED: GB Street Manager/D-TRO/Rail Data Marketplace accounts outstanding; NI Translink official registered JSON API now confirmed includes incidents and departures | NI-08 request access via servicedata@translink.co.uk, confirm free usage/reuse and actual contract |
| BL-G18 | P1 | Outlook/weather resilience | MERGED/DEPLOYED #16 MET Norway four-capital fallback (4/4 live probe); #17 expands primary NI forecast/air/outlook samples from two to eight | Verify #17 and actual sample coverage; no substitute for full UK observed weather or warnings |
| BL-G19 | P2 | Additional seismic verification | MERGED/DEPLOYED #15: 2a2be6c, Railway 15447187-2b9e-417d-9cc6-7e701ba6f9b6 SUCCESS; [exact merge integration](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49270608885) and [degraded motion](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49270608873) passed | Continue source checks, no added primary events/interruptions; strict launch and whole-provider verification remain failed |
| BL-G20 | P0 | Live coverage inventory/acceptance | PARTIAL: #16 head full integration passed; merged f9fd548, Railway a5fa9ba5-6612-4a7f-ac60-c0f875cc3826 SUCCESS. Exact-merge provider verification 49275850066 failed. #17 NI parity and source qualification pending | Preserve readiness gates, record exact-merge motion and launch tests; NI priority workstream and protected provider activation |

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

**Latest P0 discovery:** actual public-source probe [49270050273](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49270050273) retrieved Met Office ArcGIS metadata at 10:55 UTC. Public FeatureServer URL: https://services.arcgis.com/Lq3V5RFuTBC9I7kv/arcgis/rest/services/Met_Office_National_Severe_Weather_Warning_Service_Live/FeatureServer . Item identifies the publisher as Met Office and links its [NSWWS Open Licence](https://www.metoffice.gov.uk/api/assets/file/NSWWSOpenLicencepdf); licence text and layer/query response were inaccessible via independent retrieval, so this is a high-value keyless candidate, not yet a warning adapter. UK MeteoAlarm Atom responded with valid empty entries and updated timestamp 10:36:48 UTC, with CC BY-equivalent plus additional redistribution terms. Do not infer no current warnings until supported feed freshness/coverage and licence conditions are checked. The deployed V3.2 [motion audit](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49268973735) also passed. V3.3 latest head 423bb3c integration [49270050276](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49270050276) in progress at record time; no production merge yet.

### P0/P1 follow-up evidence – 14 December 2026, 11:11 UTC

- V3.3 #15 exact-head CI 49270050276 passed; merged 2a2be6c01c2facd71e9d5968c07569eb753b0fb4, Railway 15447187-2b9e-417d-9cc6-7e701ba6f9b6 SUCCESS. Exact-merge integration and degraded motion passed; strict launch and whole-provider verification failed.
- V3.4 [PR #16](https://github.com/rhysllwydlewis/Britain-Live/pull/16), head 4000028e171b818cc348355db3ab633df4b1e109, [real probe](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49272735295): EA rainfall 867/867 mapped (oldest 09:30, latest 10:30 UTC), MET Norway 4/4, SRWR 4,247/4,247 mapped. Overall probe failed; no blanket readiness claim. Exact-head [broadcast CI](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49272735459) pending at record time. Rainfall uses 900-second mm tipping-bucket measures; zero is valid; invalid/stale records withheld. MET forecast is limited independent capital-city coverage, not observations or primary grid replacement. Official SRWR daily endpoint https://downloads.srwr.scot/export/disruptions-daily/; dedup activity reference/phase, valid current date windows and In Progress/Commenced status, not live traffic. Raw archive included 20,367 records across six statuses; count of eligible phases is not collision count.
- Met Office ESRI layer 0 public Weather_Warnings polygon field metadata and count verified, sample zero. No warnings activated: licence text, populated record and video display rules outstanding. Defra SOS timed out; tested station/region RSS candidates 404. Contact Defra for supported live observation product; do not convert model AQI into measured DAQI.
- Coastal EA catalogue 43, fresh 34 at sampled time. Missing/stale: Avonmouth Portbury, Hinkley Point, Harwich, Washpile, Fishguard, Ullapool, Mumbles, Stornoway, Jersey. Includes Port Erin (Isle of Man) and Jersey, not a UK-only denominator. Cefas WaveNet public holding 21682 / recordset 12651 returned 10,131 measurement rows in paging metadata, actual Tz seconds and coordinates in sample, advertised CSV export https://data-api.cefas.co.uk/api/export/12651?format=csv. Sample was near start of 48-hour window; no confirmed fresh Hs station count yet. Verify data export/units/timezone/QC/last observation before broadcast. Channel Coastal Observatory API requires free domain-specific key; no borrowed keys.
- Early SRWR diagnostic logged a short-lived provider-generated public-download redirect. Later probe strips query strings; adapter reports HTTP status only. Redirect was expiring, not an account credential. No new accounts, expenditure or access terms accepted.

### Northern Ireland remediation — 14 December 2026, 11:32 UTC

- V3.4 PR #16 exact-head integration [49272735459](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49272735459) passed; merged f9fd5482133405afd1c810c3123834a3e3d2b123 and Railway a5fa9ba5-6612-4a7f-ac60-c0f875cc3826 SUCCESS at 11:29 UTC. Three new feeds deployed (EA rainfall, MET Norway fallback, Scottish registered works); strict overall provider verification [49275850066](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49275850066) remains failed.
- [NI parity register](NORTHERN-IRELAND-COVERAGE.md) now tracks NI-01–NI-13 against parent BL-G IDs, with direct official sources, access routes and coverage acceptance rules.
- [PR #17](https://github.com/rhysllwydlewis/Britain-Live/pull/17) adds six NI model samples (eight total; 30 UK) and country-specific actual expected/reporting fractions for weather, air and outlook. This is model expansion only, not measured observations. Adds NI source qualification script/workflow for official DfI, DAERA, Translink, coastal and aviation candidates. [NI-specific live probe 49276243303](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49276243303) verified 8/8 weather and 8/8 air model samples, fresh Bangor and Portrush tide gauges, three actual airport observations (EGAA/EGAC/EGAE), NI air SOS timeout/KMZ 404, hydromet redirect 302 and Translink HTML shell. #17 initial CI failed fixed-count test; corrected 8f7126c. Corrected fixed-count test passed backend, but exact-head CI 49276827837 failed the existing coverage panel fit assertion at 1080p; #17 remains unmerged. Fix display clipping and verify exact head before release. V3.4 merge integration 49275850152 passed, strict production launch 49275850028 failed. No new fees or accounts.

### Keyless candidate queue — 14 December 2026

Completion-first triage: ACTIVE candidates address a currently missing essential subject/region. CONDITIONAL candidates require proof of an uncovered location or a confirmed essential measurement requirement before implementation. DEFERRED candidates are not release blockers. No new adapters were implemented in this discovery pass.

| ID | Parent | Candidate | Evidence / next action |
|---|---|---|---|
| KL-01 | BL-G16 / NI-11 | Cefas WaveNet | CONDITIONAL: measured waves only if required for release or genuinely missing marine coverage; existing modelled waves are working. Public [48h recordset](https://data-api.cefas.co.uk/api/recordsets/12651/data?page=1&resultsPerPage=2), [OGL dataset](https://www.cefas.co.uk/data-and-publications/dois/wavenet-near-real-time-data-feed-from-the-past-48-hours/), [CSV export](https://data-api.cefas.co.uk/api/export/12651?format=csv). Actual rows previously verified; implement after current Hs/Tz time, QC and station coverage checks. |
| KL-02 | BL-G06 / NI-12 | NOAA AWC METAR | DEFERRED: existing UK/NI weather models meet current geographic need; retain candidate for measured-weather enrichment unless owner requires observations. [Public API](https://aviationweather.gov/data/api/), three NI airport reports verified in 49276243303. Expand to UK airport stations; confirm third-party observations' reuse rights, time/units, missing station handling and request limits. |
| KL-03 | BL-G14 / NI-09 | UK regulatory air data files | CONDITIONAL: only fill genuinely missing air-quality locations or a confirmed essential measured-air requirement; no duplicate data where current model is adequate. Alternative to failing SOS: [openair importUKAQ wrappers](https://search.r-project.org/CRAN/refmans/openair/html/importUKAQ-wrapper.html) and [official NI data directory](https://www.airqualityni.co.uk/openair/R_data/). [Defra Atom downloads](https://uk-air.defra.gov.uk/data/atom-dls/) OGL. Verify supported file paths, latest hour/QC/units, update cadence and size; no fresh rows from these routes verified yet. |
| KL-04 | BL-G03 / NI-07 | DfI Temporary Traffic Restrictions | ACTIVE: NI road restrictions are a missing transport subject; not a replacement for live incidents. [Public ArcGIS catalogue item](https://hub.arcgis.com/datasets/bbc314710f674d2f93620acc8b26922b) described as hourly updated current/upcoming NI restrictions. New candidate, custom licence, application not verified underlying feature API. Obtain public layer/schema/licence before coding; not live collisions or proof of congestion. |
| KL-05 | BL-G06 / NI-02 | Met Office public ArcGIS NSWWS | ACTIVE: official severe weather warnings are missing UK-wide, distinct from forecasts. [Official external channels](https://www.metoffice.gov.uk/services/data/external-data-channels). Layer 0 metadata/count verified earlier. Need full licence and populated warning sample; keep DataHub registration as fallback. MeteoAlarm UK Atom alternate has additional terms. |
| KL-06 | BL-G16 / NI-11 | Marine Institute Irish Weather Buoys | DEFERRED: adjacent Irish waters are not proof of closing a UK gap; only revisit if an identified coastal coverage gap needs it. [Public ERDDAP](https://erddap.marine.ie/erddap/tabledap/IWBNetwork.html), [wave buoy dataset](https://erddap.marine.ie/erddap/tabledap/IWaveBNetwork.html). Adjacent waters/Irish Sea context, not NI station coverage. Verify exact buoy coordinates, timestamps and licence; distinguish jurisdictions and deduplicate. |
| KL-07 | BL-G14 | Sensor.Community | DEFERRED: duplicate/enrichment of air-quality coverage; no reference-grade substitution. [Public data service](https://data.sensor.community/). Low-cost citizen sensors, not reference-grade or UK DAQI. Verify actual UK/NI current sample coverage and ODbL obligations before adding separately labelled layer. |
| KL-08 | BL-G15 / NI-03 | Open-Meteo GloFAS discharge | DEFERRED: modelled discharge is not a substitute for missing measured river levels or official warnings. [Public flood model API](https://open-meteo.com/en/docs/flood-api). Modelled flow, not measured level or official warning. Free hosted API restricted to non-commercial use; do not activate if proposed broadcast usage incompatible. Validate selected river mapping, source issue and quota. |
| KL-09 | BL-G15 / NI-03 | DfI Hydromet public subset | ACTIVE: NI observed river/lough coverage missing. [Official network](https://www.infrastructure-ni.gov.uk/articles/dfi-rivers-water-level-network) identifies near-real-time public subset and API GMT; viewer returned HTTP 302. Supported public machine endpoint not established. Provider enquiry may be needed. |

No account is required to inspect these public candidate services; continued access, specific rights and live schema vary. Existing registration-dependent sources remain separate. Never use an unapproved private endpoint or key. No new fees or accounts.

## Evidence and interpretation
Inspected server.py (model samples, weather/radar, floods, BGS, overflow provider registry and expiry), energy.py (operators, outages, Elexon and carbon feeds), extensions.py (SEPA, coast, marine, roads and REPD), README and prior acceptance records. Railway deployment b4fd2f8c-e157-416c-9e8f-6cf087235119 reported SUCCESS on this exact main revision at 09:50 UTC. Runtime logs show repeated NI traffic failures (09:50 through 10:16 UTC: seven records, seven non-approved links, no missing identities). Public /health response could not be retrieved independently in this session; current feed-by-feed availability and exact station coverage therefore remain unverified. Successful deployment is not a successful upstream poll. Older Wessex staleness and rate limiting are historical observations, not asserted current failures. PR #12 Waze is separate and not counted live.

Codes: C = configured source with relevant geographic scope, not necessarily presently available; P = partial/sampled/modelled or restricted scope; G = no configured feed for that subject; F = configured but evidenced failure in current runtime logs. Do not interpret C as continuous or comprehensive. NI = Northern Ireland. P0 critical coverage, P1 high-value expansion, P2 resilience/detail.

## Geographic coverage matrix — traffic light (updated 14 December 2026, after V3.6 deployment)

GREEN = covered by an official or labelled model source · AMBER = partial (some areas, networks or metrics) · RED = missing (registration, approval or provider feed needed) · N/A = no such service exists in that nation. The previous V3.0 baseline matrix is superseded by this one.

| Category | England | Wales | Scotland | Northern Ireland |
|---|---|---|---|---|
| Weather model | GREEN (all 9 regions) | GREEN (incl. Powys, Wrexham) | GREEN (incl. Orkney, Shetland, Western Isles) | GREEN (8 sites, six counties) |
| Weather warnings | GREEN (NSWWS, new) | GREEN (new) | GREEN (new) | GREEN (new) |
| Flood warnings | GREEN (EA) | RED (NRW registration) | RED (SEPA approval) | N/A (no public flood-warning service) |
| River levels | GREEN (EA 2,819 gauges) | RED (NRW registration) | GREEN (SEPA 344) | RED (DfI enquiry) |
| Earthquakes | GREEN (BGS) | GREEN | GREEN | GREEN |
| Air quality (model) | GREEN | GREEN | GREEN | GREEN |
| Storm overflows | GREEN (9 of 9 companies) | AMBER (Hafren Dyfrdwy no live feed) | GREEN (Scottish Water; sometimes overdue at source) | RED (NI Water no live feed) |
| Grid data | GREEN (GB) | GREEN (GB) | GREEN (GB) | AMBER (demand and generation live; wind down at SONI) |
| Power cuts | AMBER (ENW missing) | AMBER (SPEN north missing) | AMBER (SPEN central/south missing) | RED (NIE registration) |
| Daily outlook | GREEN + warnings | GREEN + warnings | GREEN + warnings | GREEN + warnings |
| Coast and tides | GREEN (22 gauges) | GREEN (7) | GREEN (10; no Orkney gauge exists) | GREEN (2) |
| Road incidents | AMBER (London only; NH registration) | AMBER (trunk roads) | RED (Traffic Scotland approval) | GREEN (TrafficWatchNI, repaired) |
| Registered roadworks | AMBER (London only; Street Manager) | RED (no source found) | GREEN (SRWR) | GREEN (TrafficWatchNI, new) |
| Rail disruption | RED (Rail Data Marketplace) | RED (Rail Data Marketplace) | RED (Rail Data Marketplace) | RED (Translink key) |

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
