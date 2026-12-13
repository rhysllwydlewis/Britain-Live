# V0.7 — visual and functional gap analysis

Benchmark: [clean-dashboard-original](../renders/clean-dashboard-original.png); the other three original renders remain supporting references. The benchmark is minimum visual quality, not a pixel-for-pixel reproduction of fictional metrics or YouTube player chrome. V0.6 baseline was inspected in Chromium at 1920 × 1080 with labelled fixtures.

| Gap in V0.6 | V0.7 implementation | Acceptance status |
|---|---|---|
| Map occupies 56% of the screen; single repetitive right-hand stack | Three-column composition (490 / 820 / 610 px), left weather/flood/seismic panels, central map, right air/overflow panels and regional weather strip | Implemented and checked at 1080p |
| Sparse repetitive summaries and small charts | Large numeric hierarchy, pollutant rows, EA warning breakdown, per-company overflow counts, seismic magnitude/latest report, historical graphs and city readings | Implemented; fixtures and unavailable values displayed distinctly |
| Map terrain looks soft and overlays obscure it | Bundled shaded-relief luminance detail combined with NASA imagery, sharper coastline strokes, less intrusive model rain opacity, larger city labels and smaller map furniture | Improved; map detail still limited by source resolution |
| Reference uses observed radar rather than broad model cells | Existing animated RainViewer adapter preserved, with explicit model fallback and attribution; fixture tile sequence and fallback tested | Live radar not verified on host; fallback visibly less detailed than reference |
| Need motion and incident-driven coverage | Existing 30-second scene rotation, 24-second incident interruption, independent regional tours, wind particles, radar frames, ticker and animated transitions preserved | Fixture browser checks passed; extended live soak outstanding |
| Poor resilience to partial feeds or missing values | Left and right panels use availability checks, scoped labels, per-company status and no fictional totals | Fixture stale-data checks passed; live API response and full geographic coverage outstanding |
| TV safe areas and clipping | Fixed 16:9 layout and regression assertions for internal rail/panel clipping and detail/source collision | All six scenes and incident fixture fit at 1080p |
| Full UK data coverage | Existing England EA warning feed, four-company overflow coverage, sampled UK weather and air model, UK BGS reports | Partial coverage remains explicitly labelled; no new provider claims |

## Verification

- `python -m unittest -q`: 16 backend tests passed.
- `node --check public/app.js`: passed.
- `python checks/browser_smoke.py <output-directory>`: all six scenes, rail/panel fitting, incident spotlight/recovery, existing-event map tour, stale data, simulated radar tile loading/frame switching/fallback, no browser exceptions.
- Compare unedited screenshots from the running application to the original renders. Fixtures are labelled TEST DATA — NOT LIVE. Do not treat screenshots as live conditions.

## Release gate

The composition and panel hierarchy now track the primary reference much more closely. Do not mark visual acceptance or production readiness complete solely on this pass: the observed radar and upstream feeds must be tested on the intended Railway deployment, terrain detail should be reviewed with real radar active, missing regional coverage must be addressed or explicitly scoped, and a continuous OBS-style soak should be run. No paid API or hosting changes in this pass. See [mandatory acceptance requirements](VISUAL-ACCEPTANCE.md).
