# Phase 1 validation · 29 December 2026

**PASS — ready for Eloy's Phase 1 review.** Mandatory real orbit and geographic gates passed. Authenticated NOAA-21 FIRMS pilot passed. The original NOAA-20 attempt was rejected by the parser and was not repeated. Historical GP is pending by design. No authorization to advance is implied.

## Matrix

| Check | Result | Evidence |
|---|---|---|
| Dedicated repository and scope | PASS | main tracks origin/main at ebonniol/earth-observation-optimizer. Original README tracked, supplied prompt and spec untracked. Preserved all 16 approved decisions. |
| Windows Python installation | PASS | CPython 3.12.14, uv 0.12.13, 35 compatible installed packages, import and locked sync succeeded. Skyfield 1.55, sgp4 2.27, FastAPI 0.170.2. |
| Frontend dependencies and build | PASS | Node 24.24.0 LTS, npm 11.21.3, Cesium 1.148.1, TypeScript 7.1.2, Vite 8.4.6. Clean npm ci and type-check/build. 342 local asset copies. Large chunk warning, main JS 4192.11 kB minified, 1123.77 kB gzip. |
| Catalog and real GP | PASS | 8/8 unique name/ID/designator matches and successful epoch propagation. Seven linked sensor IDs. Current imaging availability unknown. [Audit](phase1_data_audit.md) lists every ID and hash. |
| CSV, failures and cache | PASS | Offline tests cover wrong IDs, missing fields, nonfinite values, duplicate rows, bad time, HTTP 403/503, timeout, schema failure, persistent stop, retained prior cache, fresh reuse and checksum corruption. No live failure induced. |
| Time and geometry | PASS | Deterministic synthetic series, explicit UTC, time limits, WGS84 bounds, altitude, longitude split and malformed GP rejection. Real preview produced eight series of 121 points. |
| Reference regression | PASS | Packaged SGP4-VER.TLE case 5 at its own epoch versus tcppver.out TEME position, absolute tolerance 1e-6 km. Regression of installed propagation path only. No mission TLE acquisition. |
| Independent orbit and geodetic accuracy | NOT RUN | No independent truth or historical replay. Plausibility and library regression cannot certify physical accuracy. |
| Natural Earth | PASS | WGS84 projection checked during load. Nine-decimal normalization resolved initial floating-point overshoot. 177 valid features, complete load, 29 multipart, five null ISO values. |
| FIRMS real event pilot | PASS | 1,485 NOAA-21 VIIRS detections validated and rendered locally. Chromium toggle on/off and marker click returned 10:41 UTC, nominal confidence and FRP 2.09 MW. See ignored outputs/figures/local-firms.png. |
| FIRMS offline | PASS | Missing key, successful mocked CSV, invalid products/coordinates/time, duplicates, null FRP, failure redaction and synthetic canonical output. |
| STAC metadata | PASS | Paginated discovery, three unique intersecting Sentinel-2A items within time interval. Publication differs from acquisition. |
| Local API | PASS | Five actual cache GETs returned 200. Test client checks 404/422/503, no provider calls, frozen series and invalid cache. |
| Browser desktop | PASS | Chromium 161 via Playwright 1.66.1, software WebGL at 1280×820. Both loopback modes rendered. Selected DEMO C by canvas click and Algeria by map click. Dropdown, filters (3→2 and 8→6), scrub to endpoint, play and pause verified. No console error, nonlocal HTTP request or missing worker observed in final run. |
| Mobile viewport | PASS | 390×844 synthetic view, collapsed controls and recenter, screenshot inspected. Physical touch device not tested. |
| Static fallback | PASS | Built preview launched before backend. Fixed synthetic UTC and source visible. Dev empty API response triggered visible synthetic fallback. No token. |
| Offline repeat | PASS | Two runs each of fixture, offline, orbits, countries and stac returned identical command output from local files. Separate temp checkout test regenerates both fixtures twice with requests disabled. Synthetic JSON SHA-256 789d9d69826a436ca3aeb5a7533220672492c927793fde6d7e6d56be9f91cae0. |
| Historical CSV | NOT RUN | No supplied archive. Manual instructions in guide. |
| POSIX and other browsers | NOT RUN | Documented commands, Windows only tested. No cross-browser or performance certification. |
| Repository hygiene | PASS | Tracked file review, status including untracked and ignored paths, diff and candidate text checks. No staged changes. Raw data, local manifests, tools, real screenshot, dependencies and builds ignored. |

## Reproduction commands

From root in PowerShell with Node 24 selected as in the [guide](phase1_user_guide.md)

```powershell
uv sync --locked --extra dev
uv pip check
.\.venv\Scripts\ruff.exe check src tests
.\.venv\Scripts\ruff.exe format --check src tests
$py = ".\.venv\Scripts\python.exe"
& $py -m pytest -q
& $py -m eo_optimizer fixture
& $py -m eo_optimizer offline
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
git status --short --untracked-files=all
git status --short --ignored
git ls-files
git diff --check
git diff --cached --check
```

The browser harness used the Vite CLI (preview and dev) and python -m uvicorn eo_optimizer.api:app --host 127.0.0.1 --port 8000. On this machine the optional diagnostic command is node .tools/browser.cjs. It requires free ports 4173, 5173 and 8000 and local Playwright. It is not a project dependency. To repeat manually follow the guide, select DEMO C and a land area, toggle Radar, move the slider to its right end, play and pause, inspect Network and Console, then repeat selection and filtering on the cached fleet. See [desktop](../figures/static.png), [mobile](../figures/mobile.png) and the ignored local-review.png.

## Failures and corrections

- Default shell network access failed. Approved scoped network runs installed dependencies and acquired selected sources. No credentials supplied.
- Initial Natural Earth boundary check and first STAC discovery stopped. Reviewed the errors, normalized precision and followed pagination. Final data passed. No additional GP downloads for tests.
- The initial TypeScript credit property failed compilation. Switched to viewer.creditDisplay. The first built page requested missing assets because copy paths included node_modules. Stripping four path components fixed the blank canvas. Terrain clamping suppressed outlines, so local GeoJSON now supplies a single equirectangular texture and shared hit paths. An intermediate reload was interrupted during source edits. Full final rerun succeeded.
- **27 passed** including the synthetic two-epoch archive inspection, one Starlette TestClient httpx deprecation warning. One cross-account run encountered Windows permission errors creating pytest temporary directories. The normal workspace run passed. The separate account also passed the earlier 25-test suite with `& $py -m pytest -q -p no:cacheprovider --basetemp ".tools\review-$([guid]::NewGuid())"`. The follow-up used the private .tools/fires.cjs browser harness. NOAA-21 CSV validation initially rejected numeric 901. Added zero padding, checked platform identity and revalidated the retained bytes offline. No tests silently skipped. One ignored scratch directory under .tools from that separate account was unreadable to the sandbox during ignored-file enumeration. No candidate path was affected. Ruff findings corrected. Vite size warning remains.
