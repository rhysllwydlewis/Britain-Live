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
