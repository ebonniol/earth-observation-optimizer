import math
import os
import re

from . import cache
from .orbits import records, utc

BOX = [-119, 33, -117, 35]
DAY = "2025-01-08"


def parse(b, number=20):
    rows, names = records(b)
    if not {
        "latitude",
        "longitude",
        "acq_date",
        "acq_time",
        "satellite",
        "instrument",
        "confidence",
    } <= set(names):
        raise ValueError("invalid FIRMS CSV")
    result = []
    seen = set()
    for r in rows:
        x, y = float(r["longitude"]), float(r["latitude"])
        if not (BOX[0] <= x <= BOX[2] and BOX[1] <= y <= BOX[3]):
            raise ValueError("outside pilot")
        hhmm = r["acq_time"]
        if r["acq_date"] != DAY or not re.fullmatch("[0-9]{1,4}", hhmm):
            raise ValueError("bad acquisition time")
        hhmm = hhmm.zfill(4)
        t = utc(DAY + "T" + hhmm[:2] + ":" + hhmm[2:] + ":00Z").isoformat()
        if (
            r["satellite"]
            not in (str(number - 19), f"N{number}", f"NOAA-{number}", f"J{number - 19}")
            or r["instrument"] != "VIIRS"
            or r["confidence"] not in ("l", "n", "h")
        ):
            raise ValueError("bad product")
        frp = float(r["frp"]) if r.get("frp") else None
        if frp is not None and not 0 <= frp < math.inf:
            raise ValueError("invalid FRP")
        if (x, y, t) in seen:
            raise ValueError("duplicate detection")
        seen.add((x, y, t))
        result.append(
            {
                "lon": x,
                "lat": y,
                "acquired": t,
                "source": f"VIIRS_NOAA{number}_SP",
                "platform": f"NOAA-{number}",
                "instrument": "VIIRS",
                "confidence": r["confidence"],
                "frp_mw": frp,
                "published": None,
                "ingested": None,
            }
        )
    return result, [v["acquired"] for v in result]


def acquire(refresh=False, number=21):
    if number not in (20, 21):
        raise ValueError("Unknown VIIRS platform")
    key = os.getenv("FIRMS_MAP_KEY", "")
    if not key:
        raise ValueError("FIRMS_MAP_KEY absent")
    if not re.fullmatch("[a-zA-Z0-9_-]+", key):
        raise ValueError("invalid key format")
    url = (
        "https://firms.modaps.eosdis.nasa.gov/api/area/csv/"
        + key
        + "/"
        + f"VIIRS_NOAA{number}_SP"
        + "/"
        + ",".join(map(str, BOX))
        + "/1/"
        + DAY
    )
    rows, m = cache.fetch(
        f"firms-n{number}-" + DAY,
        "FIRMS",
        url,
        "csv",
        "https://firms.modaps.eosdis.nasa.gov/download/",
        lambda b: parse(b, number),
        refresh,
        2000000,
        BOX,
        secret=key,
    )
    save(rows, m)


def save(rows, m):
    path = "data/processed/environmental_events.json"
    cache.atomic(cache.ROOT / path, {"retrieved": m["retrieved"], "events": rows})
    b = (cache.ROOT / path).read_bytes()
    cache.atomic(
        cache.LOCAL / "environmental_events.json",
        dict(
            m,
            path=path,
            dataset_id="environmental_events",
            schema="environmental_events/1",
            format="json",
            bytes=len(b),
            sha256=cache.digest(b),
            parent_sha256=m["sha256"],
        ),
    )
    print(len(rows), "detections")
