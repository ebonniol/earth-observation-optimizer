"""Read-only inspection of a manually supplied single-platform GP CSV."""

import argparse
from pathlib import Path

from . import cache, orbits


def inspect_archive(body: bytes, meta: dict) -> dict:
    rows, _ = orbits.records(body)
    if not 1 <= len(rows) <= 20000:
        raise ValueError("Expect 1 to 20000 epochs")
    epochs = set()
    for r in rows:
        if any(
            r.get(k, "").strip() != meta[v]
            for k, v in [
                ("NORAD_CAT_ID", "norad"),
                ("OBJECT_ID", "designator"),
                ("OBJECT_NAME", "source_name"),
            ]
        ):
            raise ValueError("Archive identity mismatch")
        t = orbits.utc(r["EPOCH"] + "Z")
        if t in epochs:
            raise ValueError("Duplicate epoch")
        orbits.EarthSatellite.from_omm(orbits.TS, r)
        epochs.add(t)
    return {
        "norad": meta["norad"],
        "count": len(rows),
        "source_range": [min(epochs).isoformat(), max(epochs).isoformat()],
        "bytes": len(body),
        "sha256": cache.digest(body),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    catalog = {r["satellite_id"]: r for r in orbits.catalog()}
    parser.add_argument("satellite", choices=catalog)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    path = args.file.resolve()
    if (
        not path.is_relative_to((cache.ROOT / "data/raw/history").resolve())
        or path.suffix.lower() != ".csv"
    ):
        parser.error("Use a CSV in data/raw/history")
    try:
        with path.open("rb") as f:
            b = f.read(10000001)
        if len(b) > 10000000:
            parser.error("Archive exceeds 10 MB")
        print(inspect_archive(b, catalog[args.satellite]))
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
