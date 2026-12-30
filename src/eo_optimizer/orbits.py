import csv
import io
import math
import os
from datetime import UTC, datetime, timedelta

from skyfield.api import EarthSatellite, load, wgs84

from . import cache

TS = load.timescale(builtin=True)
WINDOW = int(os.getenv("EO_WINDOW_HOURS", "72"))
WARN = int(os.getenv("EO_WARN_HOURS", "24"))
if not 0 < WARN < WINDOW <= 168:
    raise ValueError("Invalid epoch limits")


def catalog():
    with (cache.ROOT / "config/satellites/reference_catalog.csv").open(
        encoding="utf8"
    ) as f:
        rows = list(csv.DictReader(f))
    if len(rows) > 8 or len({r["norad"] for r in rows}) != len(rows):
        raise ValueError("Invalid catalog size or duplicate ID")
    return [r for r in rows if r["inclusion"] == "reference" and r["norad"].isdigit()]


def utc(value):
    t = datetime.fromisoformat(value)
    if t.utcoffset() != timedelta(0):
        raise ValueError("explicit UTC required")
    return t.astimezone(UTC)


def records(b):
    reader = csv.DictReader(io.StringIO(b.decode("utf-8-sig")), strict=True)
    names = reader.fieldnames or []
    if not names or len(set(names)) != len(names):
        raise ValueError("invalid header")
    rows = list(reader)
    if any(None in r or None in r.values() for r in rows):
        raise ValueError("invalid row width")
    return rows, names


def parse(b, meta):
    rows, names = records(b)
    required = {
        "OBJECT_NAME",
        "OBJECT_ID",
        "EPOCH",
        "MEAN_MOTION",
        "ECCENTRICITY",
        "INCLINATION",
        "RA_OF_ASC_NODE",
        "ARG_OF_PERICENTER",
        "MEAN_ANOMALY",
        "EPHEMERIS_TYPE",
        "CLASSIFICATION_TYPE",
        "NORAD_CAT_ID",
        "ELEMENT_SET_NO",
        "REV_AT_EPOCH",
        "BSTAR",
        "MEAN_MOTION_DOT",
        "MEAN_MOTION_DDOT",
    }
    if not required.issubset(names):
        raise ValueError("missing GP fields")
    if len(rows) != 1:
        raise ValueError("expected one GP record")
    r = rows[0]
    for field, k in [
        ("NORAD_CAT_ID", "norad"),
        ("OBJECT_ID", "designator"),
        ("OBJECT_NAME", "source_name"),
    ]:
        if r.get(field, "").strip() != meta[k]:
            raise ValueError("identity mismatch " + field)
    epoch = utc(r["EPOCH"] + "Z")
    for key, low, high in [
        ("INCLINATION", 0, 181),
        ("ECCENTRICITY", 0, 0.1),
        ("MEAN_MOTION", 13, 16),
        *((k, 0, 360) for k in ["RA_OF_ASC_NODE", "ARG_OF_PERICENTER", "MEAN_ANOMALY"]),
    ]:
        if not low <= float(r[key]) < high:
            raise ValueError("invalid " + key)
    if float(r["INCLINATION"]) > 180 or r["CLASSIFICATION_TYPE"] != "U":
        raise ValueError("unsupported GP")
    for key in ["BSTAR", "MEAN_MOTION_DOT", "MEAN_MOTION_DDOT"]:
        if not math.isfinite(float(r[key])):
            raise ValueError("invalid " + key)
    for key in ["ELEMENT_SET_NO", "REV_AT_EPOCH", "EPHEMERIS_TYPE"]:
        if not r[key].isdigit():
            raise ValueError("invalid " + key)
    sat = EarthSatellite.from_omm(TS, r)
    positions(sat, epoch, [epoch])
    return [(sat, epoch)], [epoch.isoformat()]


def positions(sat, epoch, times):
    if any(
        t.utcoffset() != timedelta(0) or abs(t - epoch) > timedelta(hours=WINDOW)
        for t in times
    ):
        raise ValueError("outside epoch window")
    state = sat.at(TS.from_datetimes(times))
    if any(state.message):
        raise ValueError("SGP4 error")
    p = wgs84.geographic_position_of(state)
    points = []
    for lon, lat, h in zip(p.longitude.degrees, p.latitude.degrees, p.elevation.km):
        if not (-180 <= lon <= 180 and -90 <= lat <= 90 and 300 < h < 1500):
            raise ValueError("implausible position")
        points.append([round(float(v), 6) for v in (lon, lat, h)])
    return points


def fleet():
    result = []
    for m in catalog():
        try:
            b, manifest = cache.read("gp-" + m["satellite_id"])
            ((sat, epoch),) = parse(b, m)[0]
            result.append(
                (
                    dict(m, retrieved=manifest["retrieved"], epoch=epoch.isoformat()),
                    sat,
                    epoch,
                )
            )
        except FileNotFoundError:
            continue
    return result


def acquire(refresh=False):
    for m in catalog():
        key = "gp-" + m["satellite_id"]
        url = (
            "https://celestrak.org/NORAD/elements/gp.php?CATNR="
            + m["norad"]
            + "&FORMAT=CSV"
        )
        rows, manifest = cache.fetch(
            key,
            "CelesTrak",
            url,
            "csv",
            "https://celestrak.org/usage-policy.php",
            lambda b, meta=m: parse(b, meta),
            refresh,
        )
        print(key, manifest["retrieved"], rows[0][1].isoformat())
