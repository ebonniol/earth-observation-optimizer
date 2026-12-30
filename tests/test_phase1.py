import csv
import itertools
import json
from datetime import timedelta
from pathlib import Path
from unittest.mock import MagicMock

import pytest
import requests
import sgp4
from fastapi.testclient import TestClient
from shapely.geometry import shape
from skyfield.api import EarthSatellite

from eo_optimizer import api, cache, events, history, orbits

ROOT = cache.ROOT
FIX = ROOT / "tests/fixtures"
GP = b"\n".join((FIX / "synthetic_gp.csv").read_bytes().splitlines()[:2])
META = {
    "norad": "99001",
    "source_name": "DEMO A",
    "designator": "2099-001A",
    "name": "Synthetic",
}
FIRE = (FIX / "synthetic_firms.csv").read_bytes()


@pytest.fixture(autouse=True)
def isolated(monkeypatch, tmp_path):
    monkeypatch.setattr(cache, "ROOT", tmp_path)
    monkeypatch.setattr(cache, "LOCAL", tmp_path / "index")
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("network"))
    api.current.cache_clear()
    api.snapshot.cache_clear()
    yield
    api.current.cache_clear()
    api.snapshot.cache_clear()


def test_catalog(monkeypatch):
    monkeypatch.setattr(cache, "ROOT", ROOT)
    rows = orbits.catalog()
    with (ROOT / "config/sensors/sensor_catalog.csv").open() as f:
        sensors = {s["id"]: s for s in csv.DictReader(f)}
    for key in ("satellite_id", "norad", "designator"):
        assert len({r[key] for r in rows}) == len(rows) == 8
    for r in rows:
        assert (
            r["family"]
            and r["status"]
            and r["evidence"].startswith("https://")
            and r["norad"].isdigit()
        )
        assert r["identity"].endswith(r["norad"])
        for sid in r["sensors"].split("|"):
            assert sensors[sid]["url"].startswith("https://")


@pytest.mark.parametrize(
    "b",
    [
        GP.replace(b"BSTAR", b"BAD"),
        GP.replace(b"99001", b"99999"),
        GP.replace(b"0.001", b"nan"),
        GP.replace(b"2026-", b"bad-"),
        GP + b"\n" + GP.splitlines()[1],
        GP.replace(b"14.5", b"1.5"),
        GP[:-3],
    ],
)
def test_bad_gp(b):
    with pytest.raises((KeyError, ValueError)):
        orbits.parse(b, META)


def test_orbit():
    ((sat, t),) = orbits.parse(GP, META)[0]
    times = [t + timedelta(minutes=i) for i in range(121)]
    a = orbits.positions(sat, t, times)
    assert a == orbits.positions(sat, t, times)
    assert all(-180 <= x <= 180 and -90 <= y <= 90 and 300 < h < 1500 for x, y, h in a)
    assert len(api.split(a)) > 1
    assert all(
        abs(p[0] - q[0]) <= 180
        for part in api.split(a)
        for p, q in itertools.pairwise(part)
    )
    for bad in [t.replace(tzinfo=None), t + timedelta(days=10)]:
        with pytest.raises(ValueError):
            orbits.positions(sat, t, [bad])


def test_published_sgp4_epoch():
    # Package verification case 5, test-only. Never ingested into fleet.
    base = Path(sgp4.__file__).parent
    lines = (base / "SGP4-VER.TLE").read_text().splitlines()
    sat = EarthSatellite(lines[2], lines[3][:69], ts=orbits.TS)
    expected = (base / "tcppver.out").read_text().splitlines()[1].split()
    err, r, _v = sat.model.sgp4(sat.model.jdsatepoch, sat.model.jdsatepochF)
    assert not err
    assert r == pytest.approx(list(map(float, expected[1:4])), abs=1e-6)


def fake_response(monkeypatch, b, status=200):
    response = MagicMock(status_code=status)
    response.__enter__.return_value = response
    response.iter_content.return_value = [b]
    get = MagicMock(return_value=response)
    monkeypatch.setattr(requests, "get", get)
    return get


@pytest.mark.parametrize("fail", [403, 503, "timeout", "schema"])
def test_cache(monkeypatch, fail):
    def fetch():
        return cache.fetch(
            "gp-test",
            "CelesTrak",
            "https://example.invalid",
            "csv",
            "test",
            lambda b: orbits.parse(b, META),
            True,
        )

    get = fake_response(monkeypatch, GP)
    _, m = fetch()
    assert m["sha256"] == cache.digest(GP) and m["bytes"] == len(GP) and m["count"] == 1
    fetch()
    assert get.call_count == 1 and not get.call_args.kwargs["allow_redirects"]
    later = cache.now() + timedelta(hours=3)
    monkeypatch.setattr(cache, "now", lambda: later)
    get = fake_response(monkeypatch, b"bad", 200 if fail == "schema" else fail)
    if fail == "timeout":
        get.side_effect = requests.Timeout()
    with pytest.raises(ValueError, match="Stopped"):
        fetch()
    with pytest.raises(ValueError, match="paused"):
        fetch()
    assert cache.read("gp-test") == (GP, m) and get.call_count == 1


def test_n21_integer_hhmm():
    b = FIRE.replace(b"N20", b"N21").replace(b"0310", b"901")
    rows, _ = events.parse(b, 21)
    assert rows[0]["acquired"] == "2025-01-08T09:01:00+00:00"
    assert rows[0]["source"] == "VIIRS_NOAA21_SP"
    with pytest.raises(ValueError):
        events.parse(b, 20)


def test_firms(monkeypatch):
    monkeypatch.delenv("FIRMS_MAP_KEY", raising=False)
    with pytest.raises(ValueError, match="absent"):
        events.acquire()
    monkeypatch.setenv("FIRMS_MAP_KEY", "exampleOnlyToken")
    fake_response(monkeypatch, FIRE.replace(b"N20", b"N21"))
    events.acquire()
    assert cache.read("environmental_events")[1]["count"] == 1
    assert "exampleOnlyToken" not in str(
        [f.read_bytes() for f in cache.ROOT.rglob("*.json")]
    )
    rows, times = events.parse(FIRE)
    assert rows[0]["frp_mw"] == 4.2 and "03:10" in times[0]
    assert events.parse(FIRE.replace(b"4.2", b""))[0][0]["frp_mw"] is None


@pytest.mark.parametrize(
    "b",
    [
        b"error",
        FIRE.replace(b"34.1", b"91"),
        FIRE.replace(b"0310", b"2400"),
        FIRE + FIRE.splitlines()[1],
        FIRE.replace(b"VIIRS", b"FAULT"),
    ],
)
def test_bad_firms(b):
    with pytest.raises(ValueError):
        events.parse(b)


def test_firms_failure(monkeypatch):
    monkeypatch.setenv("FIRMS_MAP_KEY", "exampleOnlyToken")
    get = fake_response(monkeypatch, b"bad")
    get.side_effect = requests.Timeout("exampleOnlyToken")
    with pytest.raises(ValueError) as exc:
        events.acquire()
    assert (
        "exampleOnlyToken"
        not in str(exc.value) + (cache.LOCAL / "FIRMS.stop").read_text()
    )


def test_assets():
    for f in (ROOT / "data/manifests").glob("*.json"):
        m = json.loads(f.read_bytes())
        b = (ROOT / m["path"]).read_bytes()
        assert (
            m["sha256"] == cache.digest(b)
            and m["redistribution"] == "allowed"
            and len(b) == m["bytes"]
        )
    geo = json.loads((ROOT / "frontend/public/countries.geojson").read_bytes())[
        "features"
    ]
    assert len(geo) == len({f["id"] for f in geo}) == 177
    for f in geo:
        g = shape(f["geometry"])
        x, y, X, Y = g.bounds
        assert (
            g.is_valid
            and -180 <= x < X <= 180
            and -90 <= y < Y <= 90
            and "iso" in f["properties"]
        )
    assert (
        next(
            shape(f["geometry"])
            for f in geo
            if f["properties"]["iso"] == "FRA" or f["properties"]["name"] == "France"
        ).geom_type
        == "MultiPolygon"
    )


def test_api(monkeypatch):
    client = TestClient(api.app)
    monkeypatch.setattr(orbits, "fleet", list)
    assert client.get("/api/health").json()["count"] == 0
    assert client.get("/api/preview").status_code == 503
    sat, t = orbits.parse(GP, META)[0][0]
    api.current.cache_clear()
    monkeypatch.setattr(
        orbits,
        "fleet",
        lambda: [
            (
                dict(META, satellite_id="demo", epoch=t.isoformat(), retrieved=None),
                sat,
                t,
            )
        ],
    )
    monkeypatch.setattr(cache, "now", lambda: t)
    assert client.get("/api/health").json()["count"] == 1
    assert client.get("/api/satellites").json()[0]["norad"] == "99001"
    for bad in ["2026-01-01", "bad", "2001-01-01T00:00Z", "2026-01-01T03:00+03:00"]:
        assert client.get("/api/positions", params={"at": bad}).status_code == 422
    args = {"at": t.isoformat()}
    p = client.get("/api/positions", params=args).json()[0]
    assert (
        p["point"] == client.get("/api/preview").json()["satellites"][0]["points"][60]
    )
    assert client.get("/api/track/unknown", params=args).status_code == 404
    assert (
        sum(map(len, client.get("/api/track/demo", params=args).json()["segments"]))
        == 121
    )


def test_archive_inspection():
    second = GP.splitlines()[1].replace(b"2026-01-01", b"2026-01-02")
    result = history.inspect_archive(GP + b"\n" + second, META)
    assert result["count"] == 2 and result["source_range"][1].startswith("2026-01-02")
    for bad in (GP + b"\n" + GP.splitlines()[1], GP.replace(b"99001", b"99002")):
        with pytest.raises(ValueError):
            history.inspect_archive(bad, META)
