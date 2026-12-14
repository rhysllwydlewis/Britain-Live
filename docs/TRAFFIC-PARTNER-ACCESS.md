# Transport coverage and zero-cost partner access — 14 December 2026

The Transport category stays within the ten-category broadcast. The existing Traffic Wales, TrafficWatchNI and TfL adapters are not replaced.

## Waze — implemented, disabled by default

Apply via https://www.waze.com/wazeforcities/ and the Partner Hub. Request UK coverage polygons and explicitly describe an independent 24/7 public web and YouTube/OBS broadcaster. Approval must cover our intended display, broadcast and any derived use; general permission to broadcast is not the Waze data licence.

After approval, configure Railway variables on the existing service:
- `WAZE_PARTNER_FEED_URL`: exact JSON feed URL from Partner Hub; treat it as a secret.
- `WAZE_PUBLIC_BROADCAST_APPROVED=1`: only after written approval of the intended uses.

The adapter requests documented crowdsourced alerts only (not jams, not partner-imported alerts), filters by country and publication age, uses supplied coordinates, de-duplicates alert UUIDs, removes contributor identifiers and free-text reports, and redacts secret-bearing fetch exceptions. Waze reports are presented as unconfirmed and never interrupt normal broadcast. They are not summed into a UK total or presented as independent corroboration without incident matching. Provider confidence scores do not mean verification by Britain Live. Only the approved polygon is covered. Confirm required attribution before activation. No new paid service.

Official schema: https://support.google.com/waze/partners/answer/13458165
Application: https://support.google.com/waze/partners/answer/10453062

## Remaining coverage/access

| Source | Next action | Coverage |
|---|---|---|
| National Highways Digital Lab | Register for free v2.0 closure data and confirm applicable licence; no v1 endpoint | England strategic road network |
| NTIS | Verify current subscription availability and event feed agreement | England live motorway/trunk road incidents |
| Traffic Scotland DATEX II | Apply for subscriber approval and receiver specification; request video permissions | Scotland trunk roads |
| Scottish Road Works Register | Download and inspect actual ZIP and specification at https://downloads.srwr.scot/disruptions-export | Daily registered works, not live collisions |
| DfT Street Manager | Register for push-only data; build durable consumer with restart/replay semantics before any claim of complete local-road coverage | England local roadworks |
| TrafficWatchNI | Existing adapter; inspect real RSS payload and confirm link compliance and video rights | NI motorway/trunk roads |
| Traffic Wales DATEX II | Request access if machine-readable coverage beyond existing RSS is needed | Wales strategic roads |

Official sources: https://developer.data.nationalhighways.co.uk/ ; https://trafficengland.info/ ; https://www.traffic.gov.scot/traffic-scotland-developer-hub ; https://roadworks.scot/publications/scottish-road-works-register-open-data ; https://www.gov.uk/guidance/find-and-use-roadworks-data ; https://traffic.wales/developers ; https://trafficwatchni.com/twni/terms-and-conditions .

SRWR's Disruptions Export is a promising keyless OGL v3 source introduced August 2026; the download host was not accessible from this development session, so no guessed schema or fabricated adapter has been enabled. Separate registered roadworks from live incident reports.

Third-party Live Roads and UK Traffic Updates APIs have paid tiers after trial; do not subscribe. Do not scrape undocumented Waze or Google Maps endpoints.

## Acceptance

Fixture tests and CI wiring included. Real approved Waze payload, actual 1080p screenshots of configured Waze, and target-host broadcast testing remain required before activation. Existing traffic sources have separate status and no all-roads coverage claim.
