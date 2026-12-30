# Earth Observation Mission Planner

Earth observation mission scheduling, resource allocation and satellite constellation optimization are the long-term goals of this civilian project. Phase 1 provides a local orbit explorer. No spacecraft control, coverage prediction or scheduling.

## Windows PowerShell

From the repository root with uv and Node 24 LTS on PATH, run

```powershell
uv sync --locked --extra dev
npm.cmd --prefix frontend ci
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m eo_optimizer offline
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run preview
```

Open http://127.0.0.1:4173 for the standalone synthetic demonstration. For real GP estimates run

```powershell
.\.venv\Scripts\python.exe -m eo_optimizer orbits
.\.venv\Scripts\python.exe -m uvicorn eo_optimizer.api:app --host 127.0.0.1 --port 8000
# In a second terminal at the repository root
npm.cmd --prefix frontend run dev
```

## POSIX shell

```sh
uv sync --locked --extra dev
. .venv/bin/activate
npm --prefix frontend ci
python -m pytest -q
python -m eo_optimizer offline
npm --prefix frontend run build
npm --prefix frontend run preview
# Stop preview with Ctrl+C before continuing
python -m eo_optimizer orbits
python -m uvicorn eo_optimizer.api:app --host 127.0.0.1 --port 8000
# In a second terminal at the repository root
npm --prefix frontend run dev
```

The [local explorer](http://127.0.0.1:5173) uses a fixed series computed from local GP data. Missing backend or empty cache triggers an explicit synthetic fallback. Use `?offline` to force it. All builds use synthetic spacecraft plus [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) boundaries. Install dependencies before disconnecting. Never publish private caches.

The [user guide](outputs/reports/phase1_user_guide.md) covers refresh limits, API, keys and historical requests. See [validation](outputs/reports/phase1_validation_report.md), [audit](outputs/reports/phase1_data_audit.md), [implementation](outputs/reports/phase1_implementation_report.md), [handoff](outputs/reports/phase1_handoff.md), [sources](docs/methodology/source_registry.md) and [limitations](LIMITATIONS.md).
