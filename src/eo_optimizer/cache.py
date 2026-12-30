"""Single-writer local snapshots. Publish a pointer only after validation."""

import hashlib
import json
import os
import tempfile
from datetime import UTC, datetime
from pathlib import Path

import requests
from filelock import FileLock

ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "data/manifests/local"


def now():
    return datetime.now(UTC)


def atomic(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(data, bytes):
        data = (
            json.dumps(data, allow_nan=False, sort_keys=True, indent=2) + "\n"
        ).encode()
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data)
    os.replace(f.name, path)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def read(key):
    m = json.loads((LOCAL / (key + ".json")).read_bytes())
    path = (ROOT / m["path"]).resolve()
    if not path.is_relative_to((ROOT / "data").resolve()) or m["dataset_id"] != key:
        raise ValueError("invalid manifest")
    b = path.read_bytes()
    if digest(b) != m["sha256"] or len(b) != m["bytes"]:
        raise ValueError("checksum mismatch")
    return b, m


def download(url: str, limit: int) -> bytes:
    try:
        with requests.get(
            url,
            headers={"Accept-Encoding": "gzip"},
            timeout=(8, 20),
            stream=True,
            allow_redirects=False,
        ) as r:
            if r.status_code != 200:
                raise ValueError(f"HTTP {r.status_code}")
            body = bytearray()
            for chunk in r.iter_content(16384):
                if len(body) + len(chunk) > limit:
                    raise ValueError("size limit")
                body.extend(chunk)
            return bytes(body)
    except requests.RequestException as e:
        raise ValueError(type(e).__name__) from None


def fetch(
    key,
    provider,
    url,
    ext,
    license_url,
    validate,
    refresh=False,
    limit=100000,
    bounds=None,
    access="unresolved",
    secret=None,
):
    LOCAL.mkdir(parents=True, exist_ok=True)
    with FileLock(LOCAL / (provider + ".lock"), timeout=10):
        pointer = LOCAL / (key + ".json")
        if pointer.exists():
            b, m = read(key)
            if (
                not refresh
                or (now() - datetime.fromisoformat(m["retrieved"])).total_seconds()
                < 7200
            ):
                return validate(b)[0], m
        stop = LOCAL / (provider + ".stop")
        if stop.exists():
            raise ValueError("Provider paused. Inspect " + stop.name)
        attempt = LOCAL / (key + ".attempt")
        if (
            attempt.exists()
            and (
                now() - datetime.fromtimestamp(attempt.stat().st_mtime, UTC)
            ).total_seconds()
            < 7200
        ):
            raise ValueError("two hour hold")
        attempt.touch()
        safe = url.replace(secret, "REDACTED") if secret else url
        try:
            b = download(url, limit)
            if secret and secret.encode() in b:
                raise ValueError("credential echoed")
            t = now()
            rows, times = validate(b)
        except Exception as e:  # noqa: BLE001 - fail closed across provider parsers and redact request details
            reason = (
                str(e)
                if isinstance(e, ValueError)
                and (
                    not secret
                    or str(e)
                    in ("Timeout", "ReadTimeout", "ConnectTimeout", "ConnectionError")
                )
                else type(e).__name__
            )
            if secret and str(e).startswith("HTTP ") and str(e)[5:].isdigit():
                reason = str(e)
            atomic(
                stop,
                {
                    "dataset_id": key,
                    "request": safe,
                    "time": now().isoformat(),
                    "error": reason,
                },
            )
            raise ValueError(
                f"{key}: {reason}. Stopped; prior cache retained"
            ) from None
        stamp = t.strftime("%Y%m%dT%H%M%S%fZ")
        path = Path("data/raw") / key / (stamp + "." + ext)
        if pointer.exists() and digest(b) == m["sha256"]:
            path = Path(m["path"])
        else:
            atomic(ROOT / path, b)
        manifest = {
            "dataset_id": key,
            "provider": provider,
            "request": safe,
            "retrieved": t.isoformat(),
            "source_range": [min(times), max(times)] if times else None,
            "bounds": bounds,
            "schema": key + "/1",
            "format": ext,
            "path": path.as_posix(),
            "bytes": len(b),
            "sha256": digest(b),
            "attribution": license_url,
            "redistribution": access,
            "status": 200,
            "count": len(rows),
            "cache": "validated",
            "notes": "Source times UTC where supplied. Local snapshot.",
        }
        atomic(LOCAL / key / (stamp + ".json"), manifest)
        atomic(pointer, manifest)
        return rows, manifest
