# V0.8 — reference-led visual rebuild

Primary benchmark: `renders/clean-dashboard-original.png`. The prior V0.7 screenshot was rejected by the owner. Do not treat this change as final sign-off.

## Differences addressed

- Reference's larger banner, red slash, title/subtitle grouping, bordered clock: rebuilt as a broadcast header, no YouTube chrome.
- Reference's blue-headed, rounded information graphics: recreated with restrained line icons, strong headlines, split panels and consistent typography; rebalanced three-column proportions.
- Empty weather card: actual Open-Meteo hourly forecast for a named UK city, with WMO weather symbols, six future hourly values and UK-local timestamps. No invented forecast values.
- Flood card: severity icons, separate active-notice total, historical warning count. EA coverage explicitly England only; no fabricated river readings.
- Earthquake card: actual reported magnitudes and timestamps in a seven-day stem plot, rather than a misleading rolling event-count sparkline.
- Air card: real modelled European AQI classification and four pollutant means (common concentration scale), not UK DAQI; missing values unavailable.
- Overflow card: labelled axes, actual collected history and per-company coverage. No invented seven-day history or national count.
- Map: toned down coastline outlines and wind clutter, clearer city labels, compact vertical legend, no overlapping air dots in weather overview. Higher-resolution NASA GIBS Blue Marble tiles at zoom 7/8 load on demand; bundled terrain remains fallback, with attribution reflecting active layer. Static satellite composite, not current satellite imagery.
- Radar: increased tile resolution to 512px at zoom 5, bounded 84-tile initial seven-frame set. Universal Blue provider palette retained; unsmoothed observed radar tiles, not simulated radar. Preserve separately labelled model fallback.

## Verification

17 backend fixture tests, JS syntax, all six Chromium 1920x1080 layouts, forecast strip, event interruption and recovery, map tours, stale feed handling, simulated radar and GIBS tile loading/fallback passed. Screenshots use test data. External DNS unavailable locally; real provider calls and live radar/terrain appearance not verified. GIBS tiles, model forecast and radar must be checked on the actual Railway domain and OBS. Full UK flood/overflow coverage and extended live soak test still outstanding. Visual acceptance remains subject to comparison against original renders and owner review.

References: https://open-meteo.com/en/docs ; https://open-meteo.com/en/docs/air-quality-api ; https://www.rainviewer.com/api/weather-maps-api.html ; https://nasa-gibs.github.io/gibs-api-docs/access-basics/ .
