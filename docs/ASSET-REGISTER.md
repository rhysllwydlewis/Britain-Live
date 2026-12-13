# Britain Live — render-master asset register

Primary design: [`clean-dashboard-original.png`](../renders/clean-dashboard-original.png). The original remains the mandatory minimum visual standard; see [VISUAL-ACCEPTANCE.md](VISUAL-ACCEPTANCE.md). The render's sample data and YouTube chrome must never be copied into the broadcast.

## Fixed assets

| Asset | Source | Implementation and quality requirement |
|---|---|---|
| Blue panel title band | `public/assets/panel-header.svg` | Scalable shaded blue vector, edge highlight and divider; weather, floods, earthquakes, overflows. |
| Green panel title band | `public/assets/panel-header-air.svg` | Same vector geometry with green/blue treatment for air quality. |
| Panel body | `public/assets/panel-shell.svg` | Restrained navy vector shading; independent of data and text. |
| Topic icons | `public/assets/broadcast-icons.svg` | Eight bespoke outline symbols: weather, flooding, seismic, air, overflow, info, wind, water. |
| Forecast icons | same SVG sprite | Ten distinct shaded symbols: sun, partly cloudy, cloud, drizzle, rain, freezing precipitation, snow, fog, storm and unknown; selected using explicit WMO code groups. Unknown codes never imply cloudy conditions. |
| Master layout, typography, separators, legend and ticker | `public/assets/broadcast.css` | 1920×1080, 96px header, 48px ticker, three columns 585/770/565px. No website navigation. |
| Flood severity symbols | `bl-warning` in the SVG sprite | Shared warning artwork, red/amber/yellow variants; the same symbol is used in map, panel and legend. |
| Map symbols | `bl-marker-quake`, `bl-marker-overflow`, `bl-marker-air`, `bl-marker-city` | Contrast-stroked scalable shapes, cached at 2× on the live canvas; colours and shapes match the map legend. |
| Source information | `bl-info` | Used in the source-card heading. |
| Asset catalogue and checks | `checks/asset_audit.py` | Renders every actual symbol and the three panel SVGs in Chromium; checks IDs, glyph bounds, asset references and sprite synchronisation. |
| Dark vector basemap | `public/assets/dark-map.js`, `public/assets/uk-boundaries-2022.json`, `public/map.json` | GSHHG coastline, ONS 2022 upper-tier and nation boundaries. The old terrain JPEG is retained but not rendered. |

All SVGs are original vector reconstructions. The icon sprite is inlined once in `public/index.html` to prevent duplicated gradient IDs and external asset load races; the separate SVG is its editable master. If the sprite changes, update the inline copy using `checks/sync_assets.py`.

## Dynamic elements — no flattened assets

| Element | Data / implementation |
|---|---|
| Weather values, forecast and wind | Open-Meteo; Canvas particles, live forecast icon selection; model estimates labelled. |
| Observed precipitation | RainViewer past radar tiles, with current opaque frame paths; model interpolation is explicitly labelled fallback. |
| Map base and camera | Bundled vector paths and geographic projection; regional pan and zoom, real coordinates. No base-map tile requests. |
| Flood counts and warning markers | Environment Agency; coverage is England only unless separately verified. |
| Earthquake points and magnitude chart | BGS; time and magnitude plotted from reports. |
| Air quality bars and status | CAMS/Open-Meteo European AQI; not UK DAQI. |
| Overflow counts and chart | Reporting water companies; coverage and unavailable feeds labelled. |
| Scene logic | Existing six-topic rotation, map tours, incident interruptions, recovery, ticker, data freshness. |

## Acceptance evidence and remaining blockers

V1.1 includes 23 unique symbols and three independent panel SVGs, plus the existing CSS design system and geographical fallback assets. See [V1.1 asset audit](ASSET-AUDIT-V11.md). The new vector graphics are actually consumed by the application, not a separate mock-up. Use the local fixture browser smoke test to capture every scene and compare screenshots against the original reference. Fixture data is labelled. The map still relies on real external imagery and observed radar for its best appearance; fixture tests deliberately simulate the external tiles. Live upstream availability, coverage, permission for public rebroadcast and sustained performance on Railway remain deployment acceptance checks. Do not declare visual parity merely from a passing fixture test.

## V1.3

`public/assets/atmosphere.js`: interpolated live wind trails, label collision placement and national overflow grouping. Static assets and existing boundary data remain unchanged. See [open-source audit](OPEN-SOURCE-AUDIT-V13.md) and [third-party notices](THIRD-PARTY.md).

## V1.4

Twelve locally hosted animated Meteocons SVGs (day/night clear and partly cloudy; overcast, fog, drizzle, sleet, rain, snow, thunderstorms, unavailable) are used in the forecast strip. See the MIT licence bundled alongside them. The existing SVG symbol set remains for topic and map markers. `atmosphere.js` also supplies sampled model cloud coverage and recent-complete radar frame selection; no new tile service.
