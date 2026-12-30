"""Exercise a checkout without private data or working network."""

import json
import shutil
from datetime import timedelta

import pytest
import requests
from fastapi.testclient import TestClient

from eo_optimizer import api, cache, orbits
from eo_optimizer.__main__ import fixture, offline


def test_clean_fixture_checkout(monkeypatch, tmp_path):
    root = cache.ROOT
    for path in ("config", "tests/fixtures"):
        shutil.copytree(root / path, tmp_path / path)
    monkeypatch.setattr(cache, "ROOT", tmp_path)
    monkeypatch.setattr(cache, "LOCAL", tmp_path / "data/manifests/local")
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("network access"))
    for _ in range(2):
        fixture()
        offline()
        for path in (
            "frontend/public/synthetic.json",
            "tests/fixtures/environmental_events.json",
        ):
            assert json.loads((tmp_path / path).read_bytes()) == json.loads(
                (root / path).read_bytes()
            )


def test_frozen_and_invalid_cache(monkeypatch, tmp_path):
    api.current.cache_clear()
    api.snapshot.cache_clear()
    try:
        b = b"\n".join(
            (cache.ROOT / "tests/fixtures/synthetic_gp.csv")
            .read_bytes()
            .splitlines()[:2]
        )
        m = {
            "norad": "99001",
            "source_name": "DEMO A",
            "designator": "2099-001A",
            "name": "Example",
            "satellite_id": "demo",
        }
        monkeypatch.setattr(orbits, "catalog", lambda: [m])
        monkeypatch.setattr(cache, "ROOT", tmp_path)
        monkeypatch.setattr(cache, "LOCAL", tmp_path / "index")
        monkeypatch.setattr(cache, "download", lambda *args: b)
        _, manifest = cache.fetch(
            "gp-demo",
            "mock",
            "test",
            "csv",
            "fixture",
            lambda data: orbits.parse(data, m),
        )
        t = orbits.utc(manifest["source_range"][0])
        monkeypatch.setattr(cache, "now", lambda: t + timedelta(days=20))
        client = TestClient(api.app)
        assert client.get("/api/preview").json()["mode"] == "Frozen GP estimate"
        assert client.get("/api/track/demo?at=9999-12-31T23:59Z").status_code == 422
        (tmp_path / manifest["path"]).write_bytes(b"corrupt")
        api.current.cache_clear()
        assert client.get("/api/health").status_code == 503
    finally:
        api.current.cache_clear()
        api.snapshot.cache_clear()
