# V1.1 fixed-artwork audit

Primary benchmark: `renders/clean-dashboard-original.png`. The original remains the minimum visual standard. This audit distinguishes the fixed production graphics from dynamic geographic and data layers.

| Area | Result |
|---|---|
| Section and information symbols | Eight original scalable SVGs; consistent strokes and colour. |
| Forecast symbols | Ten distinct SVGs; explicit weather-code mapping, including drizzle, freezing precipitation and unknown conditions. |
| Map symbols | Five original vector masters; warning severity variants, earthquake, overflow, air quality and city glyphs. Shared by the map and appropriate legends/panels. |
| Panel artwork | Blue and green title bands plus shared body shell; all three original SVG assets retained. |
| Composition | Existing render-matched 1920×1080 layout, typography, gradients, separators, data source card, tickers and legends; no image of sample data embedded. |
| Geographic layers | Existing real coastline, local satellite-derived terrain, live NASA tile integration and observed radar adapter retained. Live imagery is not verified in the local offline environment. |
| Asset maintenance | `checks/sync_assets.py` synchronises the editable sprite; `checks/asset_audit.py` validates XML, exact inline parity, expected symbols, references, and visible glyph bounds, then renders a contact sheet. |

## Corrections from this pass

- Replaced the remaining ad hoc map and flood warning shapes with a shared vector library. Contrasting outlines improve legibility over radar. Marker shape and colour are carried into the scene legend.
- Revised the weather glyph geometry and distinct weather-code variants. The first automated audit identified an out-of-bounds partly cloudy sun; this was corrected before the final test.
- Added the information glyph to the data-source card. Moved the regional map locator away from the legend.
- Corrected the synthetic flood fixture to use English locations only. These remain labelled test data, not reports of actual conditions.

## Reproducible checks

```sh
python checks/sync_assets.py
python checks/asset_audit.py asset-catalogue.png
node --check public/app.js
python -m unittest -q test_server
python checks/browser_smoke.py previews
```

The asset audit passes for all 23 symbols, three panel SVGs and the colour variants (25 displayed glyphs). The actual Chromium contact sheet and overview were inspected. All 17 backend tests and all six 1080p fixture scene checks pass, including icon selection, cached marker loading, map tours, incident interruption and recovery, and simulated radar/satellite loading and fallback. No browser errors were reported.

## Unresolved release acceptance

The local screenshot uses synthetic data and modelled rainfall; it does not establish actual satellite/radar quality or upstream coverage. The map is still visibly less detailed than the original render when using its local fallback. Genuine imagery and data need testing on Railway. This fixed-artwork pass is not a declaration of full visual parity, complete national data coverage, or production readiness.
