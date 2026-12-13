# V2.3 production readiness

Baseline V2.2 (5df014f) completed browser integration 49180683287; actual fixture renders inspected. V2.1 live launch 49180462234 failed core readiness because Open-Meteo returned HTTP 429 for weather and weather_grid; Wessex Water was stale and NI traffic did not match its expected feed contract. The old check discarded HTTP 503 readiness bodies, producing an empty diagnostic. V2.3 reads /health readiness fields without relaxing the gate.

## Operational controls
- Bounded HTTP server: 48 concurrent requests, 15-second socket inactivity timeout, explicit 503 at saturation. Shared one-second snapshot reduces repeated source-expiry scans; no stale observation is relabelled available. Direct snapshot tests remain uncached.
- Provider 429 backoff increases with consecutive failures, honours bounded Retry-After and adds positive jitter. Other retries retain the earlier bounded policy. No provider-limit bypass.
- Poll diagnostics expose next poll time, slow and overdue workers; failed providers do not cause a container restart loop. JSON cache writes at most once a minute, SQLite retention sweep at most hourly. SQLite stays bounded to 30 days. DATA_DIR or Railway mount path supported. Process runs unprivileged in Docker; any future mount must be writable by that UID.
- Browser watchdog checks completed frames rather than draw entry; retries unexpected rendering errors with bounded delay and reloads a stalled visible source no more than once per five minutes. This does not restart OBS or a crashed host.
- Token auth unchanged; restricted CSP, referrer policy, JSON-only control writes, no directory listing. No credentials in source.
- No paid storage provisioned: the current SQLite journal and history are container-local until a writable Railway volume is attached. The operator UI explicitly says so. Confirm plan/cost and ownership before mounting, and back up the database first.

## Launch gates
1. Exact-commit integration and actual 1080p screenshot inspection.
2. Real provider and full live-motion acceptance (all ten scenes, six energy panels).
3. Continuous 24–72h target-host soak; a shorter GitHub runner check is not equivalent.
4. OBS 1920×1080, 30fps Browser Source, monitor dropped frames and encoder overload, disable shutdown/refresh-on-scene-change if continuous operation desired. Test disconnect/reconnect and restart, verify private/unlisted YouTube preview and audio rights before public launch. Actual OBS/YouTube host not accessible here.
5. Check redistribution rights and remaining provider scope before monetisation or public rebroadcast.

All new work stays inside the ten existing categories. No new paid service or external data source.

Soak tool records exact deployed revision, browser reloads/crashes, completed frame rates, frame gaps, heap medians, per-feed unavailable sample counts, all scenes/energy panels and clipping sampled every second. Captures first failure. Automatic 12-minute check runs when this soak workflow is updated on main; manual runs up to 5 hours are supported; 24–72-hour target-host run remains mandatory. Provider unavailability is recorded separately from renderer failures. No short run certifies 24-hour reliability.

The initial CSP-enabled browser run revealed that Playwright's wait_for_function internally uses page-world eval. The test harness now polls through DevTools page.evaluate without bypassing CSP or enabling unsafe-eval in production.
