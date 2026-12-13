# Visual acceptance standard — mandatory

**The original renders are the minimum acceptable visual quality. The actual running broadcast must match them or exceed them.** This is a release requirement, not optional inspiration. Passing tests or deploying successfully does not establish visual acceptance. V0.6 is not signed off.

## Reference images

The four original AI-generated concept renders are the visual benchmark, not live data or screenshots of the implemented application. The two cleaner broadcast concepts take precedence over the earlier, more heavily styled concepts. The original full-resolution PNGs are committed in this repository:

- [clean-dashboard-original.png](../renders/clean-dashboard-original.png) — primary design benchmark: central detailed UK map, restrained broadcast panels on both sides, data-rich charts, readable headlines.
- [clean-broadcast-original.png](../renders/clean-broadcast-original.png) — alternative layout: large map left, stacked data panels right, restrained styling.
- [control-room-original.png](../renders/control-room-original.png) — earlier composition and map detail reference.
- [weather-original.png](../renders/weather-original.png) — earlier radar and regional detail reference.

The four PNGs were transferred without resizing or recompression and their Git blob hashes match the originals. The surrounding YouTube chrome, sample counts and dates in the concepts are illustrative only. Never recreate YouTube player controls, engagement metrics, chat, branding, or sample statistics inside the actual broadcast.

![Primary visual benchmark — original design render](../renders/clean-dashboard-original.png)

## Non-negotiable broadcast requirements

- Full-screen 1920×1080 (16:9), OBS browser-source friendly, no scrolling, navigation menus, SEO content, or browser chrome.
- Professional television graphics: restrained dark palette, high-quality typography, disciplined alignment, clear hierarchy, legibility from a sofa. Avoid AI-style neon glows, excessive gradients, decorative cards and excessive labels.
- Geographically accurate, detailed terrain and coastlines; weather radar, animated wind and incident markers must be mapped accurately. Distinguish observed radar from modelled rainfall.
- The map and data panels both animate continuously. Ten coordinated scenes (overview, weather, floods, earthquakes, air quality, storm overflows, energy, outlook, coastal and transport) rotate automatically; map independently tours meaningful regions and existing points of interest on quiet days.
- New qualifying incidents interrupt the scheduled rotation, smoothly pan and zoom to the location, show meaningful event context, and return to normal coverage without getting stuck. Do not replay old events as new.
- Charts, counters, tickers and transitions should be smooth, purposeful and not distracting. Avoid blank panels and duplicated statistics.
- Use real free data feeds for the non-monetised project; provide attribution, accurate geographic scope, freshness timestamps and clear partial/unavailable states. Never silently substitute fictional data or label missing data as zero. Do not present England-only or four-company totals as UK-wide.
- Preserve GitHub → Railway → OBS → YouTube architecture and existing functionality. No paid API subscriptions or new paid infrastructure without approval.

## Required review before sign-off

1. Run the actual application in Chromium at 1920×1080 and capture unedited screenshots for every scene and at least one automatic incident spotlight. Label fixture/test data clearly.
2. Open screenshots alongside the reference images at the same display size. Assess map resolution, visual hierarchy, panel density, graph legibility, composition, typography, colours and broadcast polish. Record deficiencies and fix them rather than lowering the benchmark.
3. Inspect real-time animation over a complete rotation, including map pan/zoom, radar frames, chart transitions, event interruption and recovery. Static screenshots alone cannot establish motion quality.
4. Run backend and browser tests, validate live API responses on Railway, check partial and unavailable feeds, check refresh rates and conduct an extended continuous broadcast soak test.
5. Keep iterating until the actual working broadcast demonstrably matches or exceeds the reference quality. Do not describe the project as finished based on a subjective percentage, AI render, or passing code tests alone. Report any remaining gap explicitly.

Reference images are design assets, not production UI assets. Do not flatten the broadcast into a picture of the render. All displayed data and movement must be produced by the running application.
