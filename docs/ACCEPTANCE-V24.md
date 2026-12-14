# V2.4 release candidate acceptance

## Verified baseline
V2.3 commit 94c2826eed50b17fa80062297bc57c9db7f35082 passed full controlled browser integration [49181342113](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49181342113). All ten categories and six energy panels visually inspected from artifact 16704157156. CSP was enforced; injected single-frame failure recovered. Main promoted only after this pass. Prior live launch 49181024541 failed readiness; previous reports were unable to read 503 bodies. V2.3 now reads /health for diagnostics. No claim of full national coverage.

## Manual code finding
A render exception inside the asynchronous scene-transition callback could leave changing=true forever while frames still completed. The frame watchdog would not notice a frozen rotation. V2.4 uses try/finally for fade/transition cleanup, requests a render retry and records a cumulative error count; injected transition failure is tested. Short transient errors are now counted by motion and soak audits rather than being erased by a subsequent successful frame. Fixture HTTP checks use the actual bounded HTTP server.

## Acceptance gates (not interchangeable)
- Controlled integration: provider fixtures only, actual production HTML/CSS/JS/HTTP, all ten categories, six energy panels, incident interruption, stale-data recovery, auth/CSP, injected failures. Inspect actual screenshots.
- Real provider probe: one real upstream cycle, independent source scope and availability. Existing strict nonzero exit for missing/partial feeds remains.
- Production image launch: strict core and all ten energy-feed readiness, exact configured power-cut providers; all-scene clipping checks, all natural scenes and energy panels, at least 25 sampled FPS. Real upstream calls; no fixtures. Not nationwide coverage.
- Deployed motion audit: run with --allow-degraded so rendering is observable even when weather provider fails. This is a separate presentation gate and not a substitute for strict readiness; records initial/final availability, exact commit, all ten normal scenes and six panels, no connection loss, errors or clipping. Source absence must remain visible.
- Extended soak: 12-minute automatic or up to 5h manual runner, 24–72h on target host. No reload/crash, clipping or cumulative render errors. Record heap and FPS.
- OBS/YouTube: host-side test required; see PRODUCTION-V23.md. No assertion that streaming works without host evidence.
- Persistent volume: not configured; only ephemeral history. Confirm billing, mount permissions and backup before provisioning.
- Public rebroadcast: confirm provider licences, particularly free Open-Meteo usage, RainViewer, road notice links and video rights. No bypass of credentials or rate limits. Power cuts 2/7 network groups; incomplete flood, storm overflow, transport and marine coverage.

## Decision
A deployed working web application and a passed fixture integration do not equal unrestricted public broadcast acceptance. Treat the above as independent gates. No category added, no paid resource provisioned, no source thresholds relaxed.

Latest V2.3 real upstream probe [49181588407](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49181588407) returned available core weather/energy feeds, 13,872 reporting-region overflow monitors with Wessex unavailable, and NI traffic rejected by its source schema/link checks. Official Wessex catalogue still points to the same Stream layer; no alternative verified current dataset was found. Independent NI RSS fetch was unreachable; preserve its existing link/identity validation and report rejected-record counts for troubleshooting. Do not infer an all-clear. Added controlled complete-provider-failure visual captures for every category and energy panel; this is distinct from the real degraded motion run.

## Follow-up manual audit
Reviewed runtime collection, expiry, rendering, scheduler, operator paths and verification code against commit 03f7cfd. Its completed browser run 49181899638 produced normal and complete-feed-failure captures (artifact 16704597750); actual contact sheets inspected. Corrected optional tide recovery discarding valid readings, Atom href/ID parsing, restored-but-unfetched company states, noncurrent count exposure, negative carbon readings, UI exceptions misclassified as network failure, inconsistent air-quality bands, 8-category status denominator, single-region road notice pagination, misleading wave legend, and auth revocation leaving operator information visible. All ten categories retained; no external licences or provider credentials bypassed. Latest fixes need independent exact-commit visual and provider evidence.
