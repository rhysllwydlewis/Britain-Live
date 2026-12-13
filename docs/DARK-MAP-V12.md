# V1.2 — bespoke dark broadcast basemap

The user's Britain’s Power reference is the visual direction for the map: dark navy water, restrained dark land, crisp geography, subtle administrative lines and readable live overlays. The dashboard and previous graphic asset library remain intact. The original full broadcast renders still govern the wider project.

## Implementation

- `public/assets/dark-map.js` caches geographic `Path2D` objects and renders with the existing Mercator camera at the actual canvas resolution. The same vector renderer is used for the regional inset.
- `public/map.json` is the existing GSHHG coastline/land/lake dataset. `public/assets/uk-boundaries-2022.json` is the ONSvisual bundled 2022 UK topology. The `UTLA` collection includes 217 upper-tier administrative areas: England 152, Wales 22, Scotland 32, Northern Ireland 11. Shared arcs are stroked only once; country-level arcs are drawn separately. The Northern Ireland country outline includes coastal segments because the Republic of Ireland is not part of the ONS topology. Administrative lines represent the 2022 snapshot, not current, historic or ceremonial counties.
- All geographic layers are loaded locally; no NASA satellite or other basemap tile requests are made. RainViewer observed radar, modelled precipitation, wind particles, incident markers, zoom, rotation and the source-status logic remain separate. There is a clear credit if administrative data fails to load.
- The original static terrain image remains in the repository for provenance and rollback but is not rendered by the current map.

## Attribution and source

Source: Office for National Statistics licensed under the Open Government Licence v.3.0. Contains OS data © Crown copyright and database right 2022.

- ONSvisual topology: https://github.com/ONSvisual/topojson_boundaries/blob/master/geogALL2022UK.json
- ONS licensing: https://www.ons.gov.uk/methodology/geography/licences
- OGL v3: https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/
- GSHHG coastline provenance and terms: `map-source/NOTICE.txt`.

## Acceptance and testing

Run `python -m unittest -q test_server`, `node --check public/app.js`, `node --check public/assets/dark-map.js`, and `python checks/browser_smoke.py output/` from the repository root. The browser smoke test loads the committed topology, asserts counts for all four nations, exercises the six scenes, regional camera, incident spotlight, rotation, unavailable feeds and radar frames. An explicitly labelled, small fixture may be supplied with `BOUNDARY_FIXTURE` for offline tests; such screenshots cannot demonstrate full administrative coverage or live conditions.

Live upstream connectivity and extended Railway/OBS testing remain outstanding. The original render is still the visual acceptance criterion; the reference for this map is the user's newer dark map example. No automatic claim of visual sign-off is made.
