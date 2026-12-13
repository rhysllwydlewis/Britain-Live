# V1.3 — open-source component audit and atmospheric improvements

## Implemented
- **Earth / Nullschool** (MIT): reused its bilinear vector interpolation routine from public/libs/earth/1.0.0/products.js. Interpolation happens on east/north vectors, not headings; 350° and 10° therefore interpolate correctly. Regular weather-grid cells use bilinear interpolation. Missing corners and irregular city samples use a limited local inverse-distance fallback; outside supported areas no wind is drawn.
- **Wind.js** (Apache-2.0) and Earth: studied their Canvas particle advection approach; implemented a new geographically anchored particle/trail engine for the existing Open-Meteo data and Mercator camera. No dependency on their global GFS files or map frameworks. Trails age, move, expire and remain geographically coherent during camera zoom. The existing vector basemap remains.
- **UK Grid Atlas** (MIT licence file; independent data terms): studied its offline map styling and marker hierarchy. The new placement logic tries alternative positions around map labels, avoids actual dashboard furniture, and groups nearby active overflow sites with counts at national zoom. Individual markers remain visible on regional zoom; flood and earthquake events are not grouped. No UK Grid Atlas map data or code copied.
- The atmosphere module has no package installation, paid service or API change.

## Ranked remaining gaps
| Weakness | Candidate repository | Decision |
|---|---|---|
| Dense live points and label collisions | mapbox/supercluster (ISC), mourner/rbush (MIT) | Screen-space grouping now for overflows; consider these if volume makes native logic too expensive. |
| Model rain edges and cloud structure | d3/d3-contour (ISC) | Useful to draw smooth, labelled model isopleths; cannot substitute for genuine observed radar. Needs denser samples and a separate comparison. |
| Sparse charts and irregular historical timestamps | leeoniya/uPlot (MIT) | Candidate for measured time-series graphs; keep existing broadcast graphics until real history makes replacement valuable. |
| 24/7 CPU/GPU use | mapbox/webgl-wind (ISC), MapLibre GL JS, TheBeachLab/maplibre-wind-gl | Profile in OBS first. No wholesale map migration yet; WebGL drivers/OBS recovery and source data adaptation must be tested. |
| Geographic data coverage | official flood, river and water-company APIs | Libraries do not fix coverage. Expand and validate four-nation feeds, with licence and attribution. |
| Unattended operation | microsoft/playwright (Apache-2.0) | Existing Chromium suite is valuable; add sustained runtime, failure and visual regression checks. |

Reference links: https://github.com/cambecc/earth ; https://github.com/gijs/wind-js ; https://github.com/jacobwright32/uk-grid-atlas ; https://github.com/mapbox/supercluster ; https://github.com/mourner/rbush ; https://github.com/d3/d3-contour ; https://github.com/leeoniya/uPlot ; https://github.com/mapbox/webgl-wind ; https://github.com/maplibre/maplibre-gl-js ; https://github.com/TheBeachLab/maplibre-wind-gl ; https://github.com/microsoft/playwright .

## Verification
The integration's pure-JavaScript checks cover wind direction, wraparound, missing values, grid bounds, grouping conservation and label collision. A committed Node regression suite and updated browser fixture wiring are included. Full 1080p playback, actual upstream weather and radar, visual acceptance and extended OBS soak testing must still be checked. No claim of full visual acceptance.

## Further source-led candidates (ranked by value)

1. **[Open-Meteo Weather Map Layer](https://github.com/open-meteo/weather-map-layer)** / [live map](https://maps.open-meteo.com/) — high-value alternative to interpolating 99 sampled points. Provides model precipitation, wind, clouds, temperature and contours from spatial weather files, with WebAssembly and a worker. Its README says it is under construction/not production-ready; verify UK model availability, usage terms, bandwidth and OBS behaviour before adoption. Model imagery must not be labelled observed radar.
2. **[OpenRadar](https://github.com/runopsrun/OpenRadar)** — study radar frame cache, timestamps, coverage display, graceful failure and distinct observed/nowcast styling. It uses LibreWXR by default and RainViewer as fallback. Verify actual UK coverage, API usage conditions and continuous broadcast suitability; do not assume US radar coverage implies UK coverage.
3. **[Meteocons](https://github.com/basmilius/meteocons)** ([demonstration](https://basmilius.github.io/weather-icons/)) — MIT-licensed animated weather symbols. Compare a pinned, locally bundled release with our own SVG icon pack; don't replace all icons blindly or depend on an unpinned CDN. Current repository layout does not directly expose the generated SVGs at the assumed paths, so no assets imported in this pass.
4. **[BGS API Documentation](https://github.com/BritishGeologicalSurvey/BGS-API-Documentation)** — official recent-earthquakes GeoJSON/OGC API with documented magnitude and depth filters. Test as a structured alternative to our RSS parser; deduplicate source IDs and avoid presenting historical events as new.
5. **[EA Rivers](https://github.com/DavidASmith/ea-rivers)** — study retrieval and filtering of river gauge readings; useful for charts even on quiet flood-warning days. Prefer directly consuming [the official Environment Agency API](https://environment.data.gov.uk/flood-monitoring/doc/reference) in our existing Python backend, and extend separately for Wales, Scotland and Northern Ireland. Do not claim nationwide coverage from this one provider.

All candidates beyond the implemented wind/marker changes are research findings, not integrated or verified production dependencies. None require a new paid subscription merely to inspect the source. Data feeds have their own terms, independent of the software licence.
