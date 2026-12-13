# V1.6 — pre-deployment release record (13 December 2026)

## Release decisions
Keep the working 1080p Canvas architecture and the dark vector map, all six scenes, observed radar with clearly labelled model fallback, animated weather icons, incident interruptions and automatic recovery. Do not expand the release with untested APIs or paid services. No Railway project, hosting or public stream was provisioned in this pass.

### Code
- `c2cfbdba13c3eea0876fb190447518b994cdf001`: eight licensed Stream overflow sources, dynamic coverage, current provider chart on startup, unavailable values withheld, more readable radar layer and compact eight-company table. The flood panel is named flood warnings because the current feed does not provide river gauge readings.
- `d31009562425e46191e0a173f55bf8927e395a03`: compact `/api/broadcast` endpoint, exact monitor totals (active + stopped + unknown = all records), latest report time preserved, full `/api/live` diagnostic endpoint retained. This is the application-code release candidate.

## Evidence
| Gate | Evidence |
| --- | --- |
| 18 backend tests, JS logic/syntax, asset audit, six 1080p scenes, real HTTP recovery, compact counts, startup charts, unavailable state | [Successful run 49144381401](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49144381401) ([artifact](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49144381401/artifacts/16689295700)) |
| Actual provider connectivity | [Successful run 49144229554](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49144229554) ([artifact](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49144229554/artifacts/16688997133)); repeated on the final application code in [run 49144381334](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49144381334) |
| Actual eight-provider Docker natural rotation before compact endpoint change | [Successful run 49144229238](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49144229238) ([live screenshots and report](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49144229238/artifacts/16689345940)); 34.3 FPS sampled, six scenes, actual radar, no browser errors, all seven feed categories, 13,209 monitors. |
| Final compact-endpoint production rotation | **Passed** [run 49144381379](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49144381379) ([live screenshots and report](https://github.com/rhysllwydlewis/Britain-Live/actions/runs/49144381379/artifacts/16688474781)); six scenes, 33.4 FPS sample, actual radar, zero browser errors, all seven feeds, all eight companies, exact totals and a 13,477-byte compressed OBS payload. |

## Final acceptance — passed for the defined pre-deployment scope

The final application checkout `d31009562425e46191e0a173f55bf8927e395a03` passed all three workflows. Actual launch snapshot: 13,209 monitors = 54 active + 11,345 stopped + 1,810 unknown. Full uncompressed JSON 3,359,853 bytes; full gzip 486,239 bytes; compact OBS gzip 13,477 bytes (97.23% smaller than full gzip). At 15-second polling, this corresponds to approximately 77.6 MB/day for this single-client snapshot payload alone, versus 2.80 GB/day before compacting, excluding headers, radar tiles, static files, history growth and changing data. The final build is suitable for Railway deployment and private/unlisted OBS acceptance; full national flood/overflow coverage, radar rebroadcast permission and target-host extended soak remain as stated below.

All screenshots from the integration run use labelled fixtures; the production launch captures use live data and do not contain synthetic values. The earlier V1.5 genuine overview was visually inspected: dark map outlines, real weather and data panels render; an initial empty history chart was the most obvious weakness and is addressed by the current provider breakdown. The eight-provider fixture scene was inspected and fits without clipping. Final target OBS visual approval remains a distinct gate. A roughly 195-second real browser rotation is not a 24-hour soak or an OBS performance benchmark.

## Published water-company sources (CC BY 4.0)
All eight official ArcGIS catalogue items publish CC BY 4.0; the four newly added layer schemas expose the documented Start=1, Stop=0 and Offline=-1 status codes. Anglian uses ObjectId, others use OBJECTID except South West. Status mappings are indicative, subject to monitor freshness, not confirmed pollution. Unknown or stale monitor records do not count as stopped or active. Data coverage at 18:02 UTC:
| Company | Monitors returned | Published dataset |
| --- | ---: | --- |
| Anglian | 1,439 | [Stream](https://www.arcgis.com/home/item.html?id=333c5c0600f94757b134b276ac4ad8b0) |
| Northumbrian | 1,578 | [Stream](https://www.arcgis.com/home/item.html?id=2d91e4a41b884c9a9dd58dec4ee49b75) |
| Severn Trent | 2,417 | [Stream](https://www.arcgis.com/home/item.html?id=9c5edb37e19044738373137ac76feea2) |
| South West | 1,342 | [Stream](https://www.arcgis.com/home/item.html?id=cabfce76b72a4a278a33d737c0708d42) |
| Thames | 573 | [Stream](https://www.arcgis.com/home/item.html?id=216f455c4435450693cf1d0d0ecf6023) |
| United Utilities | 2,255 | [Stream](https://www.arcgis.com/home/item.html?id=8225548a267f4a408c36a91b6e0f5a1c) |
| Wessex | 1,427 | [Stream](https://www.arcgis.com/home/item.html?id=632885799ff946cd86200f07b7f175fb) |
| Yorkshire | 2,178 | [Stream](https://www.arcgis.com/home/item.html?id=7f575862a2254a4aaba62573e1012731) |
| **Total** | **13,209** | Reporting company regions only, not UK total. |

Source licence: https://creativecommons.org/licenses/by/4.0/. Attribute the respective companies and Stream in the video description as well as the visible source caption.

## Remaining coverage and permissions
- Southern Water, Dŵr Cymru, Scottish Water and Northern Ireland are not claimed as covered. Scottish Water [publishes an open API](https://www.scottishwater.co.uk/help-and-resources/open-data/overflow-map-data) with different status semantics and attribution; the public endpoint timed out in this investigation. Do not silently treat it as zero or add an unverified adapter. Southern's published release-history product is not yet validated as a current all-monitor status feed. Dŵr Cymru has a public [map](https://corporate.dwrcymru.com/en/community/environment/storm-overflow-map) but a licensed machine-readable current status source has not been validated in this pass.
- EA flood warnings cover England. NRW's [official API portal](https://api-portal.naturalresources.wales/) requires registration for a key. SEPA publishes warnings on its own site, but a documented machine-readable current-warning adapter has not been validated. Northern Ireland uses separate services. Direct river telemetry is not implemented. UK-wide weather, air and seismic sampling do not imply UK-wide flood/overflow coverage.
- Open-Meteo's [terms](https://open-meteo.com/en/terms) permit non-commercial free usage below 10,000 weighted calls/day, with hourly/minute limits and CC BY 4.0 attribution. Estimated 5,256 location-equivalent requests per day before weighting, for a single instance; monitor actual limits and keep non-commercial. RainViewer's [API transition](https://www.rainviewer.com/api/transition-faq.html) sets 100 requests/IP/minute and one palette. Current initial radar load: at most 84 tiles (7 x 12), then cache/refresh; avoid multiple OBS instances. [Free API terms](https://www.rainviewer.com/api.html) target personal, educational and small community use; explicit continuous public rebroadcast permission is not established. Obtain confirmation or disable radar with ENABLE_RAINVIEWER=0 (clearly labelled model fallback). No guaranteed provider uptime.
- Pre-deployment code and data evidence do not prove Railway or OBS uptime. Next step is a single Railway service, then private/unlisted OBS test, target hardware 30 FPS, sustained soak, and public broadcast only after data permissions and visual approval.

See [launch runbook](LAUNCH-RUNBOOK.md).
