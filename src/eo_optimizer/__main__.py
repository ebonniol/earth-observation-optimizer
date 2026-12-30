"""Run from the editable checkout. No network unless a provider is named."""

import argparse
import json
from datetime import timedelta

from . import api, cache, context, events, orbits


def fixture():
    root = cache.ROOT
    original = root / "tests/fixtures/synthetic_gp.csv"
    header, *lines = original.read_bytes().splitlines()
    rows = []
    for line, family in zip(lines, ["Radar", "Optical", "Thermal"], strict=True):
        b = header + b"\n" + line
        r = orbits.records(b)[0][0]
        m = {
            "name": r["OBJECT_NAME"],
            "source_name": r["OBJECT_NAME"],
            "family": family,
            "norad": r["NORAD_CAT_ID"],
            "designator": r["OBJECT_ID"],
            "status": "Synthetic",
            "retrieved": None,
        }
        ((sat, t),) = orbits.parse(b, m)[0]
        rows.append((dict(m, epoch=t.isoformat()), sat, t))
    data = api.preview(rows, t, "Synthetic fixture")
    path = root / "frontend/public/synthetic.json"
    cache.atomic(path, data)
    detections, times = events.parse(
        (root / "tests/fixtures/synthetic_firms.csv").read_bytes()
    )
    event = root / "tests/fixtures/environmental_events.json"
    cache.atomic(
        event,
        [dict(r, source="Synthetic FIRMS format", synthetic=True) for r in detections],
    )
    for p, count, rng in [
        (original, len(rows), [t.isoformat()] * 2),
        (
            path,
            len(rows),
            [data["satellites"][0]["start"], (t + timedelta(hours=1)).isoformat()],
        ),
        (event, 1, times * 2),
        (root / "tests/fixtures/synthetic_firms.csv", 1, times * 2),
    ]:
        b = p.read_bytes()
        cache.atomic(
            root / "data/manifests" / (p.stem + ".json"),
            {
                "dataset_id": p.stem,
                "provider": "synthetic",
                "request": None,
                "retrieved": None,
                "source_range": rng,
                "bounds": events.BOX if count == 1 else None,
                "schema": p.stem + "/1",
                "format": p.suffix[1:],
                "path": p.relative_to(root).as_posix(),
                "bytes": len(b),
                "sha256": cache.digest(b),
                "attribution": "Project fixture",
                "redistribution": "allowed",
                "status": None,
                "count": count,
                "cache": "frozen",
                "notes": "Invented test values only",
            },
        )
    print(cache.digest(path.read_bytes()))


def offline():
    fleet = orbits.fleet()
    print(len(fleet), "cached GP records")
    for f in sorted(cache.LOCAL.glob("*.json")):
        cache.read(f.stem)
    for row in fleet:
        print(
            row[0]["name"],
            row[0]["epoch"],
            row[0]["retrieved"],
            orbits.positions(row[1], row[2], [row[2]])[0],
        )
    for file in sorted((cache.ROOT / "data/manifests").glob("*.json")):
        m = json.loads(file.read_bytes())
        if cache.digest((cache.ROOT / m["path"]).read_bytes()) != m["sha256"]:
            raise ValueError("checksum mismatch " + file.name)
        print(file.stem, m["sha256"])


def main():
    providers = {
        "orbits": orbits.acquire,
        "countries": context.geography,
        "firms": events.acquire,
        "stac": context.stac,
    }
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=[*providers, "offline", "fixture"])
    parser.add_argument("--refresh", action="store_true")
    a = parser.parse_args()
    try:
        if a.action in providers:
            providers[a.action](a.refresh)
        elif a.action == "fixture":
            fixture()
        else:
            offline()
    except (ValueError, OSError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
