# V1.4 — selected open-source integration

## Adopted now
- [Meteocons](https://github.com/basmilius/meteocons) — twelve actual animated SVGs from pinned commit 0ccc40fcff96ac10e325b53d138fed27c4d18afa; MIT licence stored alongside assets. Forecast icon selection uses weather code and the hourly Open-Meteo is_day field, not guessed clock time. No external CDN.
- [OpenRadar](https://github.com/runopsrun/OpenRadar) — adapted its cache-warming principle with original code: request latest radar frames first, retain complete recent frames while replacement tiles load, discard stale frames, and fall back to model precipitation when the feed is unavailable or no sufficiently recent complete frame exists. No OpenRadar dependency or source code copied.
- Open-Meteo model cloud cover — adds cloud_cover to the same 99-point weather-grid request. A bounded bilinear scalar interpolator generates a subdued grey cloud-haze overlay on the dark map. No invented observations, no cloud extrapolation outside sampled coverage and no values across missing grid corners. Cloud layer is a model snapshot, not animated satellite imagery; live updates and the camera move independently. Weather icons and wind are animated.

## Not adopted yet
- Open-Meteo Weather Map Layer: its documentation warns it is not production-ready; a MapLibre/WASM migration is a separate project. No unverified CDN/WASM runtime dependency.
- uPlot, Supercluster, RBush, D3 Contour and WebGL Wind: add when profiling/data density justifies the dependencies. Existing chart/cluster/Canvas code remains intact.
- LibreWXR: UK coverage, licence/continuous broadcast terms and compatibility still need verification. RainViewer remains the observed radar provider.
- BGS OGC API, river gauges and additional UK nation feeds: valuable, but require validation of live schemas, coverage, attribution and deduplication before production integration.

## Verification
Six deterministic logic checks executed for day/night icon selection, scalar interpolation and bounds, missing corner handling, stale radar rejection, cache rollover and chronological radar playback. All twelve SVGs checked for SVG roots and absence of external active references. Updated Python fixtures and browser tests are committed; run `python -m unittest -q test_server`, `node checks/atmosphere_test.js`, `node --check public/app.js` and `python checks/browser_smoke.py output/` on a full checkout. Full Chromium rendering, upstream network responses, animation smoothness in OBS and visual acceptance are not yet verified in this pass.

Backend follow-up: all 17 Python unit tests executed successfully on a local copy of `server.py` and `test_server.py`; both Git blob hashes matched the committed V1.4 files exactly (`7dc165ff502e2d24b1e19711e296eaddca72ce0e`, `eb9d6e11685eaf185b74c0766234c52ce15ba577`). The complete browser suite and live feeds were not executed in this pass.
