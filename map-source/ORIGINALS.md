# Original coastline source datasets

The two original GSHHG intermediate-resolution binary datasets are stored in numbered binary parts to accommodate the transfer size limit. Every part was verified against its original Git blob hash. To reconstruct the exact original files, run `python map-source/restore_originals.py` from the repository root. The script verifies SHA-256 before writing each restored file.

These are optional map-rebuild source assets, not required to build or run the application. The derived `public/map.json` and static `public/terrain.jpg` are included in their original form. See NOTICE.txt for attribution and licences and the main README for Railway deployment.
