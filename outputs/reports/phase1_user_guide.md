# Phase 1 user guide

Use the dedicated repository root. Python 3.12 via uv and Node 24 LTS with npm are required for development. Allow package downloads during setup. The development installation is editable. No Gurobi, database, Cesium token or API key is needed for the globe.

## Windows PowerShell

```powershell
# This checkout has a local Node 24 binary. Skip this line with Node 24 on PATH.
if (Test-Path .tools\node_modules\node-win-x64\bin\node.exe) { $env:Path="$PWD\.tools\node_modules\node-win-x64\bin;$env:Path" }
node -v
uv sync --locked --extra dev
npm.cmd --prefix frontend ci
$py = ".\.venv\Scripts\python.exe"
& $py -m pytest -q
& $py -m eo_optimizer offline
& $py -m eo_optimizer fixture
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run preview
```

Open http://127.0.0.1:4173 and stop with Ctrl+C. For real references, run in the first terminal

```powershell
& $py -m eo_optimizer orbits
& $py -m uvicorn eo_optimizer.api:app --host 127.0.0.1 --port 8000
```

In another PowerShell at the root, select Node 24 as above and run `npm.cmd --prefix frontend run dev`. Open http://127.0.0.1:5173. On this machine the existing real cache is usable without acquisition. Skip the orbits command to guarantee no provider requests.

## POSIX shell

```sh
uv sync --locked --extra dev
. .venv/bin/activate
npm --prefix frontend ci
python -m pytest -q
python -m eo_optimizer offline
python -m eo_optimizer fixture
npm --prefix frontend run build
npm --prefix frontend run preview
# Ctrl+C, then real reference mode
python -m eo_optimizer orbits
python -m uvicorn eo_optimizer.api:app --host 127.0.0.1 --port 8000
# Separate terminal at root
npm --prefix frontend run dev
```

Use the same ports as Windows. Run preview from the HTTP server at its root, not file://. The built frontend/dist needs no Python process. Both preview and http://127.0.0.1:5173/?offline use frontend/public/synthetic.json, fixed at 2026-01-01T00:00Z, plus countries.geojson. The fallback never imports local GP or FIRMS data.

## Operate the globe

Drag the globe and use the wheel or pinch to zoom. Click a country, satellite or label. The spacecraft selector also centers hidden far-side objects. Family checkboxes match marker colors. Center returns to the selection. Collapse Satellite layers on small screens. Toggle the surface line to hide the ±60 minute preview. It marks subpoints, not coverage. Scrub using the slider or keyboard. Play advances approximately one simulated minute per second, stops at the end and restarts from the left on the next play. UTC reference and age remain visible. The map and controls are local.

Read element epoch, GP retrieval time, wall-clock age and simulated offset separately. Cached GP estimate is a fixed preview near backend startup or first request. When all records are too far from the present it falls back to a frozen GP estimate around the latest epoch. Entries outside the allowed interval are excluded. A synthetic banner means invented spacecraft. No mode represents live telemetry.

## Acquire or reuse

Examples below use an activated environment. On Windows replace python with `& $py` in the configured session.

```sh
python -m eo_optimizer offline
python -m eo_optimizer orbits
python -m eo_optimizer orbits --refresh
python -m eo_optimizer countries
python -m eo_optimizer stac
python -m eo_optimizer firms
```

Offline verifies saved checksums and propagates cached GP at source epoch. Fixture regenerates only project examples and manifests. Provider commands acquire missing keys and otherwise reuse existing valid files. Explicit --refresh rechecks only after two hours. Do not loop. Restart FastAPI and reload the page after changes. Countries rebuilds the public map, so rebuild the frontend after a map or fixture change.

Inspect data/manifests/local/{key}.json and data/raw/{key}/. HTTP and schema failures retain the last good version and stop the provider. Inspect the corresponding .stop record, fix the cause, respect provider instructions and wait for the minimum interval. Only after human review archive the relevant stop file outside the active path in ignored storage. Never clear a block to bypass a provider restriction. Do not retry a 403 or redirect without resolving it. Leave .attempt files intact. The initial NaturalEarth.stop and CDSE.stop concern superseded validation steps documented in the audit.

## FIRMS key and event layer

The current checkout already has a validated cache. No key is needed to display it. For a new download register personally at [NASA FIRMS](https://firms.modaps.eosdis.nasa.gov/api/map_key). Do not send the key in chat. The code reads the process environment only. In PowerShell use

```powershell
$env:FIRMS_MAP_KEY = [Net.NetworkCredential]::new('',(Read-Host 'FIRMS key' -AsSecureString)).Password
try { & $py -m eo_optimizer firms } finally { Remove-Item Env:FIRMS_MAP_KEY }
```

In Bash use

```bash
read -rs -p 'FIRMS key: ' FIRMS_MAP_KEY
export FIRMS_MAP_KEY
python -m eo_optimizer firms
unset FIRMS_MAP_KEY
```

One NOAA-21 standard-processing day for southern California is requested. See [source registry](../../docs/methodology/source_registry.md) for exact bounds. Inspect data/processed/environmental_events.json locally. After backend restart a nonempty result enables up to 2,000 retrospective points. Select a point for time and confidence. Never infer perimeter or scheduling demand. tests/fixtures/environmental_events.json is synthetic and never loaded as a real layer.

## Manual historical GP request · pending

1. Open the [CelesTrak CSV form](https://celestrak.org/NORAD/archives/request.php?FORMAT=csv) yourself. Verify current limits and CSV selection. At review the combined GP/SupGP limit was 10 requests per 24 hours, at most 100 satellites and 20,000 records per request.
2. For a small matched-date example enter 39084 and 49260 on separate lines, start 2025-01-07 and stop 2025-01-12. Confirm the selected missions existed for the interval. Use the reference catalog for other verified IDs. Do not include Sentinel-1D in January 2025.
3. Enter your own email, submit only if you choose and check confirmation and spam. Preserve original CSV attachments under ignored data/raw/history/2025-01-07_2025-01-12/. Keep email and private headers out of the repository.
4. Record the sanitized request, IDs, time interval, receipt UTC, actual epoch range, count, bytes, SHA-256, attribution and unresolved rights in a private sidecar beside the file using the dictionary. Use Get-FileHash -Algorithm SHA256 or sha256sum. Do not overwrite current pointers. For an optional identity, parsing and epoch summary run `python -m eo_optimizer.history l8 data/raw/history/2025-01-07_2025-01-12/landsat8.csv` using your actual single-satellite filename. Inspect the reported range against the request. This read-only check accepts up to 10 MB and does not propagate or publish data. Historical ingestion and scientific validation are pending. Never use current GP for retrospective replay.

## Local HTTP examples

GET paths use http://127.0.0.1:8000. Dev proxies /api. No wildcard CORS. Examples are abbreviated.

| Path | Response |
|---|---|
| /api/health | {"cache":"local only","count":8,"window_hours":72,"warn_hours":24} |
| /api/satellites | Metadata array with satellite_id, name, norad, family, sensors, status, epoch and retrieved. |
| /api/positions?at=2026-12-29T15:31:00Z | One object per satellite with point [lon,lat,km], at, warning and metadata. |
| /api/track/s1c?at=2026-12-29T15:31:00Z | start and segments of 121 total triples at 60 s spacing, split at longitude jumps. |
| /api/preview | mode, reference, step, warn, satellites with points, excluded and events. |

For refreshed data replace the example time with /api/preview reference. Unknown ID gives 404, invalid or out-of-window time 422, missing or invalid orbital cache 503. Use Z or URL-encode a positive offset sign. Only UTC accepted.

If the map is blank check WebGL, local asset paths and port conflicts. For a synthetic banner in dev inspect /api/health, orbits output and stop records. If Windows pytest temp permissions conflict across accounts, use `& $py -m pytest -q -p no:cacheprovider --basetemp ".tools\review-$([guid]::NewGuid())"` with a fresh directory. Never point pytest basetemp at existing data.
