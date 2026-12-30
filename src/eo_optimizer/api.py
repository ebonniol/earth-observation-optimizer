"""Read-only cached preview. Time series coordinates are lon, lat, km."""

from datetime import timedelta
from functools import lru_cache

from fastapi import FastAPI, HTTPException, Query

from . import cache, events, orbits

app = FastAPI(docs_url=None, redoc_url=None)
STEP = 60
HALF = 60


def split(points):
    parts = [[]]
    for p in points:
        if parts[-1] and abs(p[0] - parts[-1][-1][0]) > 180:
            parts.append([])
        parts[-1].append(p)
    return parts


def series(row, t):
    meta, sat, epoch = row
    times = [t + timedelta(seconds=STEP * i) for i in range(-HALF, HALF + 1)]
    return dict(
        meta, start=times[0].isoformat(), points=orbits.positions(sat, epoch, times)
    )


def preview(rows, t, mode):
    result = {
        "mode": mode,
        "reference": t.isoformat(),
        "step": STEP,
        "warn": orbits.WARN,
        "satellites": [],
        "excluded": [],
        "events": [],
    }
    for row in rows:
        try:
            result["satellites"].append(series(row, t))
        except ValueError:
            result["excluded"].append(row[0]["name"])
    return result


@lru_cache(maxsize=1)
def current():
    try:
        return orbits.fleet()
    except (ValueError, OSError, KeyError) as exc:
        raise HTTPException(503, "Invalid local cache") from exc


def available():
    rows = current()
    if not rows:
        raise HTTPException(503, "No cached elements")
    return rows


def when(at):
    try:
        t = orbits.utc(at)
        if not 1957 <= t.year <= 2100:
            raise ValueError("Unsupported year")
        return t
    except ValueError:
        raise HTTPException(422, "Use ISO UTC with Z or +00:00") from None


@app.get("/api/health")
def health():
    return {
        "cache": "local only",
        "count": len(current()),
        "window_hours": orbits.WINDOW,
        "warn_hours": orbits.WARN,
    }


@app.get("/api/satellites")
def satellites():
    return [m for m, _, _ in available()]


@app.get("/api/positions")
def positions(at: str = Query(max_length=40)):
    t = when(at)
    try:
        return [
            dict(
                m,
                at=t,
                point=orbits.positions(s, e, [t])[0],
                warning=abs(t - e) > timedelta(hours=orbits.WARN),
            )
            for m, s, e in available()
        ]
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None


@app.get("/api/track/{sid}")
def track(sid: str, at: str = Query(max_length=40)):
    for row in available():
        if row[0]["satellite_id"] == sid:
            try:
                data = series(row, when(at))
                data["segments"] = split(data.pop("points"))
                return data
            except ValueError as exc:
                raise HTTPException(422, str(exc)) from None
    raise HTTPException(404, "Unknown satellite")


@lru_cache(maxsize=1)
def snapshot():
    rows = available()
    result = preview(
        rows, cache.now().replace(second=0, microsecond=0), "Cached GP estimate"
    )
    if not result["satellites"]:
        result = preview(rows, max(e for _, _, e in rows), "Frozen GP estimate")
    try:
        b, m = cache.read("firms-n21-" + events.DAY)
        result["events"] = events.parse(b, 21)[0][:2000]
        result["event_count"] = m["count"]
        result["event_retrieved"] = m["retrieved"]
    except FileNotFoundError:
        pass
    except (OSError, ValueError, KeyError):
        result["event_error"] = "FIRMS cache failed validation"
    return result


@app.get("/api/preview")
def get_preview():
    return snapshot()
