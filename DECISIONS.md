# Decisions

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


The hybrid design supports comparison while separating published evidence from hypothetical decisions. Offline operation and bounded scenarios make results reviewable without control access or a solver license.

## Provisional implementation decisions for review · 2026-12-29

- Python 3.12 with uv.lock and Node 24 LTS with npm lock cover the tested dependency set. A flat set of small package modules replaces empty later-phase directories. Editable installation keeps data paths relative to the checkout.
- A 24 h warning and ±72 h epoch window bound demonstration use. Configure EO_WARN_HOURS and EO_WINDOW_HOURS as integers, with warning smaller than window and window at most 168 h. These are presentation safeguards, not accuracy guarantees. Use 121 samples at 60 s spacing to limit payloads.
- Use timestamped UTC files by request key, content reuse on identical payload and atomic JSON pointers. Default reuse conserves quota. Two hours is the minimum even for explicit refresh. Manual investigation follows a provider failure.
- Public fallback uses invented elements only to avoid unclear redistribution rights. A single map texture from Natural Earth 110m simplifies offline display. Nine decimal places remove floating-point boundary overshoot.
- A one-day southern California FIRMS sample (8 January 2025) uses NOAA-21 standard data after the NOAA-20 CSV failed validation. The API display limit was raised from 500 to 2,000 to include the complete 1,485-point pilot. A separate Bay Area STAC query (7–12 January 2025) checks time fields with a three-item cap. Neither pilot is a replay.
- All eight verified candidates are reference-only. Plan or constellation evidence does not establish daily operational readiness. No status assumption for Sentinel-2A on the cache date.
