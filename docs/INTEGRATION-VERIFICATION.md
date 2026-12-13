# V1.4 integration verification

This pass adds repeatable evidence from the exact Git checkout. The browser harness now serves the real HTML, JS, CSS, geographical data and weather icons through the production Python HTTP handler. Only upstream feed responses and observed radar tiles are simulated. It asserts status codes, MIME types, full ONS area counts, visible/loaded weather icons, changing pixels from animated rain icons, scene layout, wind trails, incident camera movement and recovery, radar frame playback, and unavailable-feed fallback.

The GitHub Actions workflow records the commit SHA and file blob hashes, runs Python and JS tests, renders the asset catalogue and saves 1080p scene screenshots and logs as an artifact. See the [Actions tab](https://github.com/rhysllwydlewis/Britain-Live/actions/workflows/broadcast-verification.yml). A workflow definition alone is not evidence of a successful run; check the conclusion and actual artifacts.

Fixture screenshots are marked TEST DATA — NOT LIVE. This does not establish upstream API availability, live data accuracy or sustained OBS performance. Those require testing a deployed instance and a continuous broadcast soak.
