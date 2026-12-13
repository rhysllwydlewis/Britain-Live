# V1 asset-led visual pass

The primary original render is unchanged. This pass changes the actual broadcast, not the reference or sample data.

| Gap | Fix | Validation |
|---|---|---|
| Generic icon and panel artwork | 15-symbol SVG sprite and three reusable SVG panel assets; separate broadcast design stylesheet | Browser fixture exercises asset-backed UI |
| Forecast symbols did not resemble shaded weather artwork | Shared vector gradients and dedicated WMO-driven forecast variants | Six icon slots rendered |
| Source information squeezed into a thin strip | Dedicated sources card; extra duplicated city strip removed | 1080p scene checks |
| Overflow chart labels crowded | More space for time plot and separate provider strip | 1080p fixture screenshot |
| Radar was failing before tile retrieval | Backend and frontend accepted only numeric path tokens; current public manifest has alphanumeric IDs. Strict safe token validation now handles both formats | Regression test using a real-format token, simulated tile loader |
| Satellite display was all-or-nothing | Render loaded valid tiles over bundled terrain even when adjacent tiles are unavailable | Simulated tile loading and fallback |
| Reference map style differed | National camera recentered, map aspect ratio matched to layout, geographic label treatment refined | Fixture map screenshot |

The real manifest schema was inspected at https://api.rainviewer.com/public/weather-maps.json. The development environment cannot resolve upstream hosts, so live tile retrieval and live API coverage are not verified by these tests. The snapshot still shows modelled rain when real radar is unavailable; do not add fake radar texture. The Canvas map is retained rather than replacing a functioning animation engine without live tile validation. Live imagery quality and full national flood/overflow coverage remain open. The original reference remains the acceptance standard.
