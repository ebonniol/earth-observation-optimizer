# Phase 1 implementation · 2026-12-29

**Ready for user review including real FIRMS data.** This is a civilian reference orbit explorer. Phase 0 decisions remain unchanged. Phase 2 was not started.

## Working tree

| Path | Purpose |
|---|---|
| AGENTS.md, DECISIONS.md, PROGRESS.md, LIMITATIONS.md, README.md | Review rules, approved choices and provisional rationale, status, limits and setup. Original spec and prompt preserved. |
| pyproject.toml, uv.lock | Editable eo_optimizer package and locked dev extra. |
| config/satellites/reference_catalog.csv and config/sensors/sensor_catalog.csv | Eight verified reference identities, seven instrument IDs and dated evidence. |
| src/eo_optimizer/cache.py | Per-provider file lock, attempt hold, HTTP status stop, bounded gzip transfer, checksums and atomic pointers. |
| src/eo_optimizer/orbits.py, context.py, events.py, history.py, __main__.py | GP validation and WGS84 estimates, geographic and product pilots, FIRMS parsing and a shared CLI. |
| src/eo_optimizer/api.py | Loopback FastAPI, read-only process cache and capped series. |
| data/raw, data/manifests/local, data/processed | Private snapshots, history and generated local results. Processed events created only after successful acquisition. |
| data/manifests, tests/fixtures, frontend/public | Permitted map and independently authored fixtures with provenance. |
| frontend/src, frontend/vite.config.ts, frontend/package-lock.json | CesiumJS, TypeScript, same-origin dev proxy, local worker assets, country texture and fixed replay. |
| docs/methodology, tests, outputs | Registry, data dictionary, offline tests, screenshots and five reports. |

Package commands replace separate script wrappers. Empty directories for future systems were omitted. The data path is provider → validation → immutable bytes and dated manifest → latest pointer → local API → interpolated display. Source times are separate from retrieval. Public build inputs are isolated from the private cache.

## Work performed

- Verified main, origin and README-only tracked tree before edits. No pre-existing AGENTS.md. Git 2.56.0.windows.2. Python absent on PATH and py reported no installations. Used uv 0.12.13 to provision CPython 3.12.14. Host Node 26.15.1 and npm 11.21.3 were available. Used local Node 24.24.0 LTS for clean installation, build and browser runs. Ignored .tools contains local tooling and diagnostics.
- Checked provider docs and identity evidence in the [registry](../../docs/methodology/source_registry.md). Retrieved all eight GP records via the acquisition module. Replayed the CLI using cache. Normalized all 177 Natural Earth countries and discovered three historical Sentinel-2A STAC items. No imagery. The authenticated FIRMS pilot now includes 1,485 NOAA-21 VIIRS detections. The CSV parser accepts unpadded HHMM and checks the platform against the requested product. Real records remain local. No historical form submitted. See [audit](phase1_data_audit.md).
- Tested uv sync, uv pip check, pytest, npm ci, npm run build, local servers and browser interactions. Commands, corrections and caveats are in the [matrix](phase1_validation_report.md) and [guide](phase1_user_guide.md).
- Visual evidence includes [standalone desktop](../figures/static.png) and [mobile viewport](../figures/mobile.png). Real reference screenshot outputs/figures/local-review.png is intentionally ignored and stays on this machine.

## Scope

Default epoch warning 24 h, window ±72 h, two-hour preview and fixed pilot regions are provisional. See DECISIONS.md. No science-grade validation, accessibility windows, tasking, scheduling, optimization, simulation, assistant, deployment or portfolio integration. No Git staging, commit or push.
