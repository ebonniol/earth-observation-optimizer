# Codex implementation prompt — Phase 1: Data acquisition and initial satellite globe

Copy the contents of this file into Codex in VS Code, with the newly created project repository open as the workspace. If PROJECT_SPEC.md has been placed in the repository, read it first and preserve it. If absent, initialize it using the approved requirements below, then record Phase 0 as approved and Phase 1 in progress.

---

You are implementing Phase 1 of **Earth Observation Mission Planner**, an independent civilian Earth observation operations research portfolio project for Eloy Bonniol (UC Berkeley Master of Analytics, Purdue Industrial Engineering). Work inside the current dedicated repository, proposed name `earth-observation-optimizer`. The portfolio website is a separate repository: do not access or modify it. Do not create an unrelated project or attempt later phases.

## 1. Approved decisions and project boundaries

These design decisions are approved and must not be changed without explicit permission:

1. Operational scheduling plus strategic constellation optimization; advanced AI is optional.
2. Hybrid: actual civilian reference satellites with published element sets and documented instruments, plus clearly hypothetical operational fleets with modeled constraints.
3. Initial candidate families: Sentinel-1/2, Landsat 8/9, NOAA-20/21; confirm identities and date-specific operational status rather than assume any aircraft/spacecraft in a catalog is imaging-capable.
4. Combined real-event-derived, user-defined and synthetic requirements.
5. Global architecture; bounded geographic/time experiments.
6. Sensor-specific geometry: fixed swaths/systematic acquisition for reference missions; configurable pointing for hypothetical taskable spacecraft.
7. Configurable planning horizon, default seven days.
8. Discrete observation opportunity MILP primary, alternative formulation/heuristics later.
9. Scheduling constraints, imaging resource budgets, storage and downlink, introduced incrementally.
10. Deterministic planning, simulation and rolling-horizon replanning.
11. Priority-weighted mission value baseline, configurable multiobjective trade-offs.
12. Gurobi for development and HiGHS for open-source MILP reproducibility.
13. Strategic expansion by selecting from discrete physically plausible candidate configurations.
14. CesiumJS + FastAPI, lightweight TypeScript/Vite frontend.
15. AI assistant optional only after the core analytical pipeline is validated.
16. Static fallback with optional live backend, no visitor credentials or solver license.

The product is a simulator, not a spacecraft control interface. Actual source data, propagated orbital estimates, modeled assumptions, and synthetic data must be separately labeled. Do not claim real operator schedules, real telemetry, accurate sensor accessibility or completed missions from orbital position alone. Real systematic satellites do not accept arbitrary tasking in this model. No unrestricted changes to real orbits.

## 2. Phase 1 objective

Build a reproducible foundation: initialize the repository and documentation, obtain a small real reference satellite catalog, acquire current GP orbital elements from CelesTrak, implement a data provenance/cache mechanism, acquire geographic context and a pilot environmental-event dataset when access permits, and demonstrate the selected satellites on a genuine interactive CesiumJS globe using estimated positions derived from their source epochs.

This is a pilot and foundation. Phase 2 will rigorously clean and validate the orbital/geospatial engine; Phase 3 will develop actual sensor-specific observation opportunities. Do NOT implement imaging swath/visibility logic, observation scheduling, MILP, CP-SAT, downlink optimization, resource simulation, expansion optimization, LLM assistant, full mission builder or production hosting now. Do not install Gurobi merely for Phase 1. It is acceptable to use a synthetic test fixture only if it is prominent and independently separated from real data.

## 3. Preflight and repository setup

- Inspect the current directory, git status, remotes, existing files and any AGENTS.md. Preserve existing work. Do not delete or overwrite unrelated files. If root is ambiguous or the repo is not the intended project, stop and ask. Never initialize Git in a parent Git repository.
- Use a supported Python version (prefer 3.11 or 3.12 after checking compatible dependencies), a virtual environment, and a currently supported Node.js LTS version after checking Cesium/Vite requirements. Record exact tested versions. Use `pyproject.toml` with installable src package and dev extras, and a reproducible dependency lock or pinned requirements. Use npm with committed package-lock.json, and npm ci for clean frontend installations.
- Use UTF-8 without BOM, LF line endings, .gitattributes, and relative project paths via pathlib. Avoid hard-coded Windows or Unix paths. Ensure all Markdown, CSV/JSON/GeoJSON and HTML files can be opened normally in VS Code and ordinary browsers.
- Set up the minimal directory structure below. Do not populate later analytical modules with pretend implementation. Omit empty directories or document them in the architecture if not needed.
- Add README setup and run commands for Windows PowerShell and POSIX shell, .env.example (placeholder variable names only), .gitignore and .gitattributes. Ignore .env files except .env.example, credentials, caches, .venv, __pycache__, node_modules, frontend dist unless intentionally packaged later, raw/restricted data, generated bulky outputs. Set repository scope and egress/secret boundaries. Do not write secrets to logs or include keys in manifest URLs.
- Maintained root documentation: AGENTS.md, PROJECT_SPEC.md, PROGRESS.md, DECISIONS.md, LIMITATIONS.md, README.md. AGENTS.md must explicitly require review after each phase and no automatic phase advancement. Project specification and decision register must preserve the 16 approved choices. Include source links and known limitations. No claims of completed future phases.
- Keep scripts modular, typed where practical, use logging and validation, avoid notebook-only pipelines. Use Pytest. Record any dependencies that cannot install and reasons; no fabricated tests.

Suggested layout (adapt only with rationale):
```text
AGENTS.md
PROJECT_SPEC.md
PROGRESS.md
DECISIONS.md
LIMITATIONS.md
README.md
pyproject.toml
.gitignore
.gitattributes
.env.example
config/
  satellites/reference_catalog.csv
  sensors/sensor_catalog.csv
  scenarios/
data/
  raw/
  processed/
  snapshots/
  manifests/
scripts/
  acquisition/
  preparation/
src/eo_optimizer/
  data/
  orbital/
  geospatial/
  sensors/
  api/
frontend/
tests/
  unit/
  integration/
  fixtures/
outputs/
  reports/
  figures/
docs/
  methodology/
```

## 4. Source registry, data contracts and satellite identification

Create a source registry in `docs/methodology/source_registry.md` (or equivalent machine-readable companion) and provenance manifests. Research only the selected providers using official current docs and record access date, endpoint, formats, coverage, fees/quotas/authentication, caching/refresh policy, attribution, and redistribution restrictions. Do not treat a public API as automatic permission to redistribute data. If documentation or access is not available inside this environment, mark unverified and report the missing access.

Primary sources:
- CelesTrak GP formats: https://celestrak.org/NORAD/documentation/gp-data-formats.php
- CelesTrak policy: https://celestrak.org/usage-policy.php
- Historical GP request: https://celestrak.org/NORAD/archives/request.php?FORMAT=csv
- ESA operations/mission/instrument documentation: https://www.esa.int/ and https://esoc.esa.int/
- USGS Landsat: https://www.usgs.gov/landsat-missions
- NASA FIRMS: https://firms.modaps.eosdis.nasa.gov/api/ and https://firms.modaps.eosdis.nasa.gov/download/
- NASA Earthdata VIIRS product documentation: https://www.earthdata.nasa.gov/
- Natural Earth and its public-domain terms: https://www.naturalearthdata.com/ and https://www.naturalearthdata.com/about/terms-of-use/
- Copernicus STAC: https://documentation.dataspace.copernicus.eu/APIs/STAC.html and https://stac.dataspace.copernicus.eu/v1/
- Landsat STAC: https://landsatlook.usgs.gov/stac-browser/
- NASA CMR: https://cmr.earthdata.nasa.gov/search/site/docs/search/api.html
- Optional later weather: https://open-meteo.com/en/docs/historical-forecast-api
- Optional later flood events: https://mapping.emergency.copernicus.eu/
- Optional later benchmark: https://github.com/yurerocha/IAEOSSP

Note CelesTrak's historical archive manual request workflow; do not send email, create accounts, agree to new terms on the user's behalf or require credentials for simple local tests. Space-Track is optional, local/private only without confirmed authorization for redistribution (including derived analyses). Do not use Space-Track as the public demo data dependency. Do not query or include unrelated space objects.

### Satellite reference catalog
Curate named candidate spacecraft: Sentinel-1C and 1D, Sentinel-2B and 2C (consider 2A only if verified relevant to chosen date), Landsat 8 and 9, NOAA-20 and 21. Use official operational status references, verify NORAD catalog number and international designator via catalog matches, and separate mission family and instrument IDs. Do not invent IDs, status, sensor properties or dates. If ambiguous, record unknown and exclude from the active fleet until resolved.

Required catalog fields (or equivalent documented schema):
- internal stable satellite_id, source name, display name, NORAD catalog ID stored as identifier not fixed-length integer, international designator, mission family, operator, instrument IDs;
- source status, status_as_of UTC/date, status evidence URL, inclusion status, acquisition strategy (systematic/reference or documented other), notes;
- source references and access date.

Curate documented sensor parameters for each applicable initial instrument: sensor type, product/application, native spatial resolution (bands/modes and units, distinguish pixel spacing from resolution), swath definition and units where documented, illumination/cloud considerations, observation strategy, official source URL, evidence note. Unknown values must remain null or unknown, not guessed. Do not calculate swaths yet or assign arbitrary symmetric footprints to radar sensors. Distinguish family-level documentation from platform-specific confirmation. Sensor catalog is reference metadata, not a validated requirements engine.

### Manifest and data contracts
Define and test a consistent manifest schema for each acquisition: dataset_id, provider, sanitized request (no credentials), retrieval time UTC, acquisition/epoch range, spatial bounds if relevant, source/schema version, file format, local relative path, byte size, SHA-256 hash, license/attribution URL, redistribution classification (allowed / restricted / unresolved), source response status, record count if known, freshness/cache status, notes. Keep immutable raw snapshots with bounded sizes, use atomic writes, retain last known valid snapshot, and write structured records. Separate retrieval and source timestamps.

Define data dictionaries with units, date formats, missingness rules and source-vs-derived status. Parse timezone-aware UTC explicitly, preserve original source values, reject malformed records without silently substituting values. Record repository data inclusion policies. Prefer small, permitted derived artifacts and manifests in Git; raw data locally by default. Do not expose restricted or unresolved datasets in public static assets.

## 5. Current orbital data acquisition (essential)

Use supported CelesTrak GP CSV, which contains OMM-compatible fields. Reverify current provider documentation and implement only needed catalog-ID queries or an explicitly supported small query. Do not depend on legacy TLE. Example documented URL pattern:
```text
https://celestrak.org/NORAD/elements/gp.php?CATNR=<VERIFIED_ID>&FORMAT=CSV
```

Implement an executable acquisition script and underlying module. Requirements:
1. Fetch only manually curated and verified individual satellites (or an equivalent supported bounded query), request gzip compression, use bounded timeout and explicit HTTP status handling.
2. Cache by dataset/request key, with a minimum refresh cadence compliant with current usage policy (Phase 0 documentation said two hours for GP, not per UI visitor; do not query more often). Prefer reuse of valid cache. No aggressive retries, no repeated failed requests; stop automatic querying on any non-200 and report it, respecting any provider stop/backoff instructions; never attempt bypass. Avoid repeated re-downloads of identical data. UI animation and refresh never call provider per frame.
3. Validate fields required by selected Skyfield/SGP4 parsing method, record identity matching, epoch, orbital element values and units, missing/invalid records, duplicates and parse errors. Do not transform mean elements into simple Keplerian elements incorrectly.
4. Produce timestamped raw snapshots and an atomic validated latest cache/index. Use a safe deterministic offline mode, including fixtures for tests, and preserve last valid source cache on network or schema errors. If no real data can be fetched, the UI may use clearly labeled test fixtures but must not present synthetic or stale data as current.
5. Mark access, element epoch and age separately. Display last retrieved timestamp, element epoch and freshness. Document an initial configurable stale-warning policy (a project policy, not a guaranteed accuracy threshold), and warn about epoch separation and planning uncertainty. Avoid inaccurate numerical accuracy claims.
6. Provide a single documented command for acquisition (e.g. `python -m eo_optimizer.data.acquire_orbits` or a script wrapper); document offline/cache flag and manual refresh behavior. Verify the actual chosen commands against the project tree.

Historical acquisition: Document exact manual steps for the CelesTrak history form (verified IDs/date range, CSV, request email, save response into ignored raw directory and record provenance). Do not submit forms or send email. Implement a local importer or validation entry point only if small and useful, using a fixture; historical propagation validation belongs in Phase 2. Report historical data as pending if no actual archive is supplied. Do NOT use current elements to pretend a historical replay is valid.

## 6. Geographic context and environmental event acquisition

### Geographic boundaries and basemap (essential)
Use an appropriately simplified Natural Earth country boundary dataset for global visualization, e.g. 1:110m or 1:50m as appropriate. Verify download source, license and files. Normalize GeoJSON geographic coordinates to WGS84 (longitude, latitude order); preserve ISO identifiers where available, handle missing or duplicate identifiers and multipart geometries; avoid claims that boundaries resolve disputes. Record source and attribution. Verify geometries and resulting size; use local permitted data as a demo fallback. For the globe imagery, use independently permitted local/bundled Natural Earth or a simple ellipsoid without relying on mandatory Cesium ion credentials, restricted map tiles or a paid external service.

### NASA FIRMS regional pilot (required attempt, authentication may be blocked)
Preferred pilot: NOAA-20/21 VIIRS active-fire product, a bounded western US/California study region and one small date interval (e.g. 1–7 days). Choose deterministic scenario dates after inspecting source/date availability. Do not repeatedly query world-scale data. Confirm source names and actual API request syntax from official current docs. Free map key requires the user's own registration:
https://firms.modaps.eosdis.nasa.gov/api/map_key

Use env var `FIRMS_MAP_KEY`. If absent, don't create accounts, guess credentials or wait indefinitely. Provide a documented manual key step and an offline synthetic fixture labeled explicitly; optionally use a verified public permitted downloadable data product that needs no key. API availability is not proof of successful real acquisition. NASA's published area API uses CSV request forms such as `/api/area/csv/[MAP_KEY]/[SOURCE]/[WEST,SOUTH,EAST,NORTH]/[DAY_RANGE]/[DATE]`; verify current terms, source names and date semantics before use. Do not print the key or full URL containing it. Implement graceful timeout, validated response schema, cache and redacted logs. Respect provider quotas. Bound data size, parse coordinates, acquired time UTC, source/platform/instrument, confidence/quality fields, fire radiative power when available with documented units and missingness. Preserve data freshness and actual ingestion/publication timestamps where available. Detections are not fire perimeters or customer requests.

Produce `environmental_events` canonical data or test fixture plus data dictionary and manifest. An initial later-facing hypothetical request schema may be documented, but no clustering/priority optimization or sophisticated demand generator is required now.

### Actual acquisition metadata (limited feasibility pilot, not hard gate)
Using official STAC docs, investigate a small query of one selected Sentinel or Landsat collection for a bounded bbox/date, e.g. 1–5 items; discover collection IDs from API rather than guessing; use `pystac-client` or requests as appropriate. Save permitted metadata/footprints only, not bulk imagery. Include dataset attribution and service restrictions; distinguish acquisition timestamp from product publication. If inaccessible or blocked, list the exact blocker and documented reproducible next steps. Copernicus announced STAC backend transition for January 2027 during Phase 0; follow the actual present official docs rather than a deprecated endpoint. All historical forecasts, flood demand, ground stations and additional datasets belong in future phases; list planned work in source registry without falsely claiming downloads.

## 7. Minimal orbital tracker and FastAPI prototype

Implement a deliberately limited Phase 1 path from validated cached orbital records to approximate satellite positions. Use Skyfield's SGP4-compatible support (e.g. EarthSatellite.from_omm with parsed element dictionaries if appropriate; confirm current API). Use explicit UTC and proper WGS84 geodetic transformation, not the raw inertial coordinates as latitude/longitude. Maintain identity, epoch and validity status for each computed position. Do not implement observation feasibility, swaths, actual acquisition plans, or tasking logic.

- Calculate positions at requested UTC for the selected reference fleet, subject to conservative configurable time limits and descriptive epoch warning.
- Generate a bounded short ground-track preview, e.g. one approximate orbital period before/after a reference time, with documented sample spacing and limits. Expose the ground track as surface track, not orbit or image coverage. Handle antimeridian crossing with split or appropriate globe representation; explicitly display altitude in km with units. Validate finite positions, latitude/longitude bounds and plausible altitude/period ranges, with errors rather than silent clipping.
- Offer local FastAPI routes such as health/status, satellites (metadata), positions (at bounded UTC), and short track. Use Pydantic/validated params and bounded list/sample sizes, informative errors, no provider call per request, explicit cache state. Document actual chosen endpoint paths and sample responses. No credentials in API outputs; don't bind unneeded public interfaces or require internet for local cached demo.
- For smooth movement use short precomputed position series/interpolation or bounded low-rate local API refresh; make clear interpolated/propagated positions are estimates. No arbitrary historical queries with mismatched orbital epochs. Phase 2 will establish stricter numerical cross-validation and historical handling.

Build offline/fallback data path: with no network or provider available the frontend can load a permitted frozen snapshot plus corresponding precomputed position samples from a local artifact (or an explicitly named synthetic demo fixture if permission or real data unavailable). A static fallback must show its fixed reference time and age rather than play it as live. Do not copy any unresolved or restricted data into frontend/public. Provide a documented command to build static assets conditionally or generate a synthetic-only example. The user needs an actual usable fallback even without all keys.

## 8. Initial globe — CesiumJS + TypeScript/Vite

Build a functional globe prototype, not full dashboard:
- Genuine interactive globe rotation, pan and zoom; use CesiumJS installed locally, correct Vite asset/Cesium worker handling and no required token/ion account. Prefer license-cleared local assets/simple terrain; support local dev and built static app. Ensure no broken external tiles, worker requests, or default token dependencies.
- Show available reference satellites as selectable markers, with family filters and intuitive colors. Each marker shows name, family, source status, latitude/longitude, altitude km, orbital element epoch, source retrieved UTC, estimate warning. Optional short ground track when selected; display legend and distinction from imaging footprint.
- Time display UTC, playback/pause and a bounded time scrub if feasible; if timeline falls outside cached validated range, disable or provide a clear warning. Show live estimate, cached historical/reference snapshot or synthetic fixture as distinctly separate modes. No false telemetry or actual spacecraft control.
- Show country outlines, hover or click selection and selected country label where practical (no full polygon editor needed). If pilot environmental events are available, show toggleable points with source/time/quality, distinguish synthetic markers. If no real events received, display missing-source state rather than inventing fire detections.
- A minimal collapsible left or side information panel: fleet filters, source freshness, cached/online state, selected satellite details, event layer. Avoid decorative metric cards and pretend optimization results.
- Handle network/backend errors visibly. Static fallback remains explorable without backend. No AI assistant, schedule timeline, future feature buttons that pretend functionality, or production deployment.
- Include an appropriate mobile/desktop layout and accessible labels. Test browser startup, marker selection, family filter, timeline/frozen view, offline path, build and console errors. If browser automation is unavailable, document manual steps and what could not be inspected; don't claim visual testing without it.

Document both ways to launch: local backend + Vite frontend and static fallback build/preview. Include ports and exact commands verified in the actual environment. Ensure dev proxy or explicit local CORS matches frontend config; do not use wildcard CORS with credentialed requests.

## 9. Validation and testing (must produce evidence)

Use offline deterministic fixtures for automated tests; live smoke checks are opt-in and must respect provider usage limits. Do not skip silently. Run what the environment permits, capture commands, results, and errors. Include at least these checks:
- Repository clean setup: Python package import, dependency consistency, frontend dependency install and build; no secrets committed, .gitignore checked, UTF-8/LF and relative paths.
- Catalog: verified IDs or clearly excluded unknowns, unique included IDs, consistent family/sensor references, official source URLs, missing values represented honestly.
- Acquisition: valid CSV parse; malformed/missing columns; unexpected ID; non-200/timeout stop; stale-cache fallback; fresh-cache prevents repeated upstream calls; manifest checksum and redacted secrets; offline reproducibility.
- Orbit prototype: known frozen fixture parses, timezone handling valid, repeat same inputs yields same output to numeric tolerance, all coordinates finite and bounds valid; basic plausible altitude checks documented, errors for malformed elements, bounded time range and antimeridian handling. Validate at least a small same-epoch reference check against trusted SGP4 test fixture/reference where feasible; identify what remains unvalidated for Phase 2. Do not mistake cross-checking two wrappers of the same library for independent physical validation.
- Geographic data: CRS, WGS84 coordinate order, valid geometries or documented repairs/exclusions, expected fields.
- FIRMS: key absent, mocked success/bad response, invalid coordinates/timestamps, duplicate policy, key redaction; report real pilot status precisely.
- API: expected response schema, input bounds, cache status, no network request during normal position queries, error states.
- Frontend: successful local launch/build, no mandatory ion token, visible data age/source and synthetic/frozen indicators; filters, selected marker, static fallback without backend. Inspect UI and capture screenshot if local browser available; otherwise mark manual test pending. Record what did and did not run.
- Reproducibility: run a second offline execution from frozen fixtures without new network calls; output consistency apart from deliberately variable retrieval/run metadata.

Use PASS/FAIL/BLOCKED/NOT RUN per check, not blanket claims. Distinguish a mandatory real-source gate from an optional credential-dependent deliverable.

## 10. Required outputs and phase review artifacts

Files in `outputs/reports/` must be small, UTF-8 LF, readable with ordinary Markdown in VS Code. Create:
1. `phase1_implementation_report.md` — architecture/tree; implemented vs deferred; actual data acquired, commands run, status; key technical decisions and changes; screenshots if available.
2. `phase1_data_audit.md` — per-source expected/actual data; record counts, IDs, field/schema results, missingness, duplicate checks, time coverage, retrieval vs epoch, geographic bounds, sizes, checksums/licenses, current vs historical access, raw vs processed vs fixture. Explicitly flag no real data when blocked.
3. `phase1_validation_report.md` — acceptance-criteria matrix with evidence, exact test commands and results; frontend build and manual/browser checks; limitations; reproducibility results; summarized test output (no credentials). Include readiness conclusion PASS / CONDITIONAL / BLOCKED with grounds.
4. `phase1_user_guide.md` — setup and run (Windows and POSIX), cache and offline mode, API key steps, manual historical request steps, data refresh, UI controls, offline mode differences, troubleshooting, exact filenames/routes.
5. `phase1_handoff.md` — what Phase 2 needs, unresolved scientific and data decisions, files/artifacts to review, remaining blockers and proposed next action. Do not implement Phase 2.

Also produce source registry, data dictionaries, data manifests, catalog CSVs, tests and small permitted snapshots or explicitly labeled fixtures. Include optional screenshots under outputs/figures if captured; no unverifiable render claim. Update root documentation and PROGRESS.md, DECISIONS.md and LIMITATIONS.md. Record any implementation choices not explicitly approved (e.g. stale warning policy, snapshot naming, geographic pilot region/date, dependency versions) as provisional decisions with rationale, not as user-approved decisions.

## 11. Phase 1 acceptance gate

Ready for Phase 2 review only if:
- Dedicated repo, project documentation and reproducible setup exist; all 16 decisions preserved.
- Selected reference satellite identities and relevant operational status evidence are validated or uncertain platforms explicitly excluded.
- At least one real, validated CelesTrak orbital record is acquired or locally supplied and propagated; preferred target is all verified initial candidates. Absent real orbital data means real-source gate remains blocked, even if fixture pipeline works. Record coverage and gaps; no fabrication.
- Natural Earth context or a clearly permitted equivalent is successfully obtained and validated; if unavailable, record blocker and permitted fallback, mark relevant gate accordingly.
- Source manifests, validation and cache protections work, and credential-free offline fixture workflow passes.
- NASA FIRMS pilot attempted or blocked explicitly, with precise user action and reproducible acquisition workflow. Missing FIRMS key is a conditional blocker for real event data, not necessarily for further orbital work.
- Initial CesiumJS globe renders selectable tracked reference markers with epoch/freshness and source labels; real data where available, synthetic clearly labeled otherwise. Offline fallback runs independently of backend.
- Python tests and frontend build run successfully or explicit failed/blocked checks are documented; no false pass or claim of visual verification if not inspected.
- Phase reports and user guide exist; no secrets or unapproved source data in Git. No later phase started.

If environment/network constraints make some requirements impossible, complete safe independent work, record exact blockers and what user must do, leave phase conditionally incomplete or blocked as appropriate. Do not change objectives, silently fabricate data, or proceed automatically.

## 12. Git and final handoff

Do not commit or push without Eloy's explicit authorization; leave reviewable changes and provide commands. Review `git status --short`, `git diff --check`, relevant diffs and ignored files. Confirm no secrets, large generated files, restricted data, credentials or unapproved redistribution. Check the status of actual tracked files, not just .gitignore patterns; avoid staging private/raw files. If the remote already exists, do not change it; if absent, give instructions to connect the user's repository without creating it automatically.

In your final Codex response:
- Summarize what actually worked, what was not tested, what was blocked, and whether the acceptance gate is ready for review.
- Provide exact local commands to run, refresh/cache/offline workflow, test and inspect the globe.
- List exact report paths, important implementation files, data prerequisites, and tests/results.
- State whether actual real orbital and real environmental data were acquired; list source coverage by satellite and any excluded identities.
- Give user review instructions, safe Git status/diff/staging/commit/push guidance after approval, and indicate which five reports to share back with ChatGPT for Phase 1 review.
- Stop. Do not start Phase 2.

BEGIN PHASE 1 ONLY.
