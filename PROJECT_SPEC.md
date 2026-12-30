# Earth Observation Mission Planner
## Approved project specification — v1.0

**Owner:** Eloy Bonniol  
**Status:** Phase 0 approved; Phase 1 authorized for implementation only.  
**Repository:** `earth-observation-optimizer` (proposed GitHub repository under `ebonniol`).  
**Purpose:** an independent civilian Earth observation decision-support simulator for the Spring 2027 engineering portfolio. It is not an operational spacecraft command system.

## 1. Objective and success criteria

Build a reproducible, interactive operations research application that uses real satellite orbital elements and documented sensor capabilities to estimate observation opportunities, then schedules hypothetical monitoring activities in a constrained fleet. Compare optimized results with fair scheduling baselines, assess uncertainty, and evaluate the marginal value of additional fleet or communication capacity.

The finished project should demonstrate:
- scientific data acquisition and provenance;
- orbital propagation and geospatial analysis;
- resource-constrained mixed-integer scheduling;
- baseline comparisons, feasibility checks, optimality gaps and scalability;
- scenario simulation, rolling-horizon replanning and sensitivity analysis;
- discrete strategic fleet expansion and cost-performance trade-offs;
- an accessible globe-first interactive demo with reproducible technical documentation.

The primary contribution is applied optimization, not unrestricted orbit design, remote sensing algorithm development, or AI chat.

## 2. Approved design decisions (binding)

| # | Decision | Approved choice |
|---|---|---|
| 1 | Overall scope | C — Operational and strategic optimization |
| 2 | Fleet realism | C — Hybrid real reference and hypothetical operational fleets |
| 3 | Initial families | B — Sentinel-1/2, Landsat 8/9, NOAA-20/21 |
| 4 | Requests | C — Real-event-derived, user-defined and synthetic |
| 5 | Geography | C — Global-capable, bounded study scenarios |
| 6 | Geometry | D — Sensor-specific fixed swath for systematic missions; configurable pointing for hypothetical taskable satellites |
| 7 | Planning horizon | D — Configurable, default seven days |
| 8 | Formulation | D — Discrete opportunity MILP first; benchmark alternatives |
| 9 | Resources | C — Scheduling, imaging budgets, storage and downlink constraints, staged implementation |
| 10 | Uncertainty | D — Deterministic benchmark, simulation and rolling-horizon replanning |
| 11 | Objectives | D — Priority-weighted mission value benchmark; configurable trade-offs |
| 12 | Solvers | C — Gurobi primary; HiGHS open-source alternative |
| 13 | Expansion | C — Discrete candidate configurations |
| 14 | Interface | C — CesiumJS + FastAPI, lightweight TypeScript frontend |
| 15 | AI assistant | B — Optional extension after validated core |
| 16 | Deployment | C — Static fallback plus optional hosted backend |

Changes to these decisions must be recorded in DECISIONS.md and explicitly approved by Eloy before implementation.

## 3. Scientific and operational framing

### Real reference fleet
Initial catalog candidates: Sentinel-1C and 1D; Sentinel-2B and 2C (and Sentinel-2A only where separately verified relevant to the selected date); Landsat 8 and 9; NOAA-20 and 21. These are candidate names, not assertions of operational status on every date. Verify each platform identity, catalog ID, launch/commissioning/retirement dates or current status from appropriate public sources. A platform in an orbital catalog is not necessarily imaging-capable or operational. Retain unknown status honestly.

Represent reference satellites using published GP/OMM-compatible orbital elements and documented instrument parameters. A real mission's systematic acquisition plan is not an arbitrary user-tasking interface. Display geometrically predicted opportunities separately from documented acquisition plans and archived actual products.

### Hypothetical operational fleet
Create configurable civilian reference-inspired optical, radar and thermal platforms. Explicitly label modeled sensor pointing, activity durations, transition times, energy budgets, storage and downlink constraints. Do not assign real proprietary capabilities or resource states to actual spacecraft. Hypothetical schedules are simulated decisions, not actual operator orders.

### Demand
- Real-event-derived: regional NOAA-20/21 VIIRS fire detections via NASA FIRMS, later public flood event polygons via Copernicus EMS.
- User-defined: AOI point, country or polygon, monitoring objective, dates, priority, coverage, resolution, revisit and delay requirements.
- Synthetic: reproducible controlled instances, independent of event pipeline, fixed seeds and explicit distributions.
A fire detection point is not a wildfire perimeter or an actual tasking order. Real observation time, ingestion/publication time, hypothetical request release, and planning cutoff must remain separate. If historical availability is unknown, label retrospective analyses as such; never claim a leakage-free operational backtest on that basis.

### Sensor requirements
Separate active-fire detection (e.g. VIIRS documented product), burn-area assessment (appropriate multispectral products), flood extent (SAR where suitable, optical when appropriate), agriculture and surface temperature. Compatibility requires relevant data product, bands/mode, resolution and environmental limitations, not just sensor class. Initial examples focus on wildfire and flood; scientific requirements engine and footprint calculation mature in later phases.

## 4. Data and provenance policy

| Source | Role | Official documentation |
|---|---|---|
| CelesTrak GP CSV | Current orbital element sets | https://celestrak.org/NORAD/documentation/gp-data-formats.php |
| CelesTrak usage policy | Caching, refresh and error handling | https://celestrak.org/usage-policy.php |
| CelesTrak history | Historical GP archives (manual email request if required) | https://celestrak.org/NORAD/archives/request.php?FORMAT=csv |
| Space-Track | Optional historical alternative; restricted sharing, not public default | https://www.space-track.org/documentation |
| ESA and USGS mission documents | Sensor properties and acquisition strategy | https://www.esa.int/ ; https://www.usgs.gov/landsat-missions |
| NASA FIRMS | Active fire detection events | https://firms.modaps.eosdis.nasa.gov/api/ ; https://firms.modaps.eosdis.nasa.gov/download/ |
| Natural Earth | Country boundaries and permitted basemap data | https://www.naturalearthdata.com/ |
| Copernicus Data Space STAC | Sentinel acquisition metadata | https://documentation.dataspace.copernicus.eu/APIs/STAC.html |
| USGS Landsat STAC | Acquisition metadata | https://landsatlook.usgs.gov/stac-browser/ |
| NASA Earthdata CMR | Scientific metadata when needed | https://cmr.earthdata.nasa.gov/search/site/docs/search/api.html |
| Open-Meteo | Cloud cover forecasts and archived runs | https://open-meteo.com/en/docs/historical-forecast-api |
| Copernicus EMS | Flood/disaster events | https://mapping.emergency.copernicus.eu/ |
| ESA ground-station directory | Reference for later modeled downlink scenarios | https://esoc.esa.int/explore-our-ground-stations |
| IAEOSSP | Optional independent scheduling benchmark | https://github.com/yurerocha/IAEOSSP |

Use provider-specific attribution, redistribution conditions and current access policies. Reverify endpoints and terms when implementing. Prefer metadata, small regional snapshots and thumbnails over bulk imagery. CelesTrak GP CSV is preferred over legacy TLE; fetch only needed records, no more frequently than provider update cycle (documented as two hours during Phase 0), use compression, and stop automatic requests on non-200 with visible error, retain last valid local snapshot. Never hammer endpoints. Space-Track data/derived material must remain private unless authorized. Never expose credentials, private files or unapproved data publicly. If a source fails or requires user action, document the blocker and preserve a clearly labeled fallback rather than fabricating real data.

Each ingested artifact has a manifest with source/provider, sanitized query, retrieval timestamp UTC, relevant epoch/acquisition timestamps, coverage, schema/version, file path, byte count, checksum, license/attribution, redistribution disposition and status. Store raw data immutably, processed data with reproducible scripts, and frozen scenario manifests for experiments. Distinguish measured/source data, propagated estimates, modeled assumptions and synthetic samples in outputs and interface.

## 5. Analytical design

### Operational optimizer
Precompute feasible observation opportunities outside the solver using geometry, sensor requirements and time constraints. Model fixed candidate time intervals first; optional scheduling alternatives are later experiments. Define binary selection variables; represent request fulfillment without double-counting, coverage/revisit requirements, deadlines, conflicting intervals including transitions, imaging budgets, storage balance and downlink availability. Maximize priority-weighted mission value, with normalized configurable delay/resource trade-offs and optional epsilon-constraint/Pareto experiments. Do not introduce unsupported science or resource parameters as facts. Separate acquisition time from delivery time.

Use Gurobi on the development machine when licensed and HiGHS for open-source reproducibility and deployment. Compare equivalent instances and constraints. Test with hand-solvable instances, independent feasibility validator, solver status, objective bound/gap, runtime and scalability. Baselines: first-come first-served, priority-first, earliest-deadline-first and greedy marginal value (earliest feasible tie-break as appropriate). Clearly report infeasibility and nonoptimal time-limited results.

### Simulation
Evaluate deterministic schedule under modeled cloud, disruption and new-request scenarios; use seed-controlled Monte Carlo and rolling-horizon replanning. Distinguish forecast as-of decision time versus realized weather. Report fulfillment, priority-weighted value, deadlines, latency, revisit compliance, resource utilization, robustness, runtime and solver gap.

### Strategic capacity
Select from bounded, physically plausible hypothetical candidate orbit/sensor configurations and infrastructure improvements. Evaluate configurations using the same inner scheduler. Establish marginal returns, capacity bottlenecks and Pareto trade-offs. Use hypothetical normalized cost assumptions if credible procurement costs are unavailable; never imply launch-ready design.

## 6. Architecture

- Python package `eo_optimizer`: data, orbital, geospatial, sensors, opportunities, scheduling, optimization, simulation, constellation, API.
- Data: CSV/JSON/GeoJSON, Parquet when useful; no database initially.
- Orbital engine: Skyfield with SGP4-compatible mean elements; use correct Earth-fixed/geodetic coordinates, UTC and explicit epoch. Estimated position, not telemetry.
- API: FastAPI + validated schemas, bounded inputs and cached analytical results; no actual spacecraft connections.
- Frontend: TypeScript + Vite + CesiumJS, with independently sourced permitted imagery or simple globe; no mandatory Cesium ion subscription. Plotly.js or appropriate timeline library later.
- Public deployment: static demonstration and permitted frozen scenarios; optional live backend with limits, safe cache and no exposed secrets. Demo must function without visitor accounts or solver license.
- Optional AI assistant only after stable API; schema-backed actions, bounded inputs, grounded calculations and deterministic fallback.

Public website integration is deferred until final QA; do not modify or depend on portfolio website.

## 7. Phase gates

| Phase | Objective and outputs | Acceptance / dependency |
|---|---|---|
| 0 | Define scope, data sources, architecture and decision register | Approved by Eloy; complete |
| 1 | Initialize repository, acquire and audit real sources, curate satellite catalog, minimal cached globe | Reproducible setup, actual source or documented blocker, correct labels and offline globe; Phase 0 |
| 2 | Rigorous orbital/geospatial models and data prep | Physical/reference validation, unit/coordinate/time tests; Phase 1 review |
| 3 | Observation opportunities, coverage EDA, compatibility | Validated footprints and windows; actual acquisition metadata comparison where available; Phase 2 |
| 4 | Mathematical formulation and baseline schedules | Hand-checkable instances and documented assumptions; Phase 3 |
| 5 | Gurobi/HiGHS optimization, alternatives, benchmarks | Feasibility audit, statuses/gaps, comparable baselines; Phase 4 |
| 6 | Simulation and uncertainty | Reproducibility, mass/resource accounting, scenario comparisons; Phase 5 |
| 7 | Strategic expansion | Consistent scenario/cost sensitivity and candidate validation; Phase 6 |
| 8 | Full mission planning dashboard | End-to-end synchronized workflows and responsive UI; Phases 3–7 |
| 9 | Optional AI assistant | Validated schema and no invented computations; Phase 8 |
| 10 | Final QA, deployment, portfolio assets | Independent setup, reliable demo, technical and recruiter docs; approved prior phases |

Do not advance automatically. Each phase ends with reports, validation, unresolved limitations, and explicit user review. A partial gate is not a pass.

## 8. Repository conventions

Maintain AGENTS.md (rules for Codex), this PROJECT_SPEC.md, PROGRESS.md (phase status and next steps), DECISIONS.md (approved decisions and rationale), LIMITATIONS.md (assumptions/blockers), README.md (setup and reproduction). Use src layout, config, scripts, data/raw, data/processed, data/snapshots, data/manifests, frontend, tests, benchmarks, outputs/reports, outputs/figures, outputs/scenarios, docs. Use UTF-8, LF, relative paths, testable modules, fixed seeds where needed and reproducible environment/lock files. Ignore credentials, virtual environments, node_modules, build outputs, restricted and oversized datasets. Commit only approved redistributable artifacts; use small named test fixtures. Keep secrets in local environment variables or ignored .env files; example file contains names only.

No actual data acquisition, repository creation, numerical results or solver implementation has been performed in Phase 0.
