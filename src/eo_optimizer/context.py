import io
import json
import zipfile

import shapefile
import shapely
from shapely.geometry import mapping, shape

from . import cache
from .orbits import utc

NE = "ne_110m_admin_0_countries"
TERMS = "https://www.naturalearthdata.com/about/terms-of-use/"
STAC = "https://stac.dataspace.copernicus.eu/v1/"
BOX = [-122.6, 37.5, -122.1, 38.0]


def countries(b):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        if sum(i.file_size for i in z.infolist()) > 10000000:
            raise ValueError("oversized archive")
        if b"WGS_1984" not in z.read(NE + ".prj"):
            raise ValueError("unexpected CRS")
        if z.read(NE + ".VERSION.txt").strip() != b"5.1.1":
            raise ValueError("review new version")
        parts = {k: io.BytesIO(z.read(NE + "." + k)) for k in ("shp", "shx", "dbf")}
    result = []
    with shapefile.Reader(**parts, encoding="utf8") as reader:
        for i, r in enumerate(reader.iterShapeRecords()):
            g = shape(r.shape.__geo_interface__)
            g = shapely.set_precision(g, 1e-9)
            x, y, X, Y = g.bounds
            if not (
                g.geom_type in ("Polygon", "MultiPolygon")
                and g.is_valid
                and -180 <= x < X <= 180
                and -90 <= y < Y <= 90
            ):
                raise ValueError("invalid country " + r.record.ADMIN)
            code = r.record.ISO_A3
            result.append(
                {
                    "type": "Feature",
                    "id": str(i),
                    "properties": {
                        "name": r.record.ADMIN,
                        "iso": None if code == "-99" else code,
                    },
                    "geometry": mapping(g),
                }
            )
    if len(result) < 150:
        raise ValueError("incomplete boundary set")
    return result, []


def geography(refresh=False):
    def archive(b):
        features, _ = countries(b)
        return features, []

    key = "admin0-zip"
    _, m = cache.fetch(
        key,
        "NaturalEarthArchive",
        "https://naturalearth.s3.amazonaws.com/110m_cultural/" + NE + ".zip",
        "zip",
        TERMS,
        archive,
        refresh,
        2000000,
        [-180, -90, 180, 90],
        "allowed",
    )
    features, _ = countries(cache.read(key)[0])
    path = "frontend/public/countries.geojson"
    data = (
        json.dumps(
            {"type": "FeatureCollection", "features": features}, separators=(",", ":")
        ).encode()
        + b"\n"
    )
    cache.atomic(cache.ROOT / path, data)
    cache.atomic(
        cache.ROOT / "data/manifests/countries.json",
        dict(
            m,
            path=path,
            format="geojson",
            dataset_id="countries",
            schema="Natural Earth 5.1.1 / GeoJSON 1",
            bounds=[-180, -90, 180, 90],
            count=len(features),
            bytes=len(data),
            sha256=cache.digest(data),
            parent_sha256=m["sha256"],
            notes="Derived WGS84 Admin 0; feature index unique within snapshot",
        ),
    )
    print(len(features), len(data))


def collections(b):
    return json.loads(b)["collections"], []


def stac(refresh=False):
    ids = []
    for offset in range(0, 600, 100):
        key = "cdse-list" if offset == 0 else "cdse-list-" + str(offset)
        url = (
            STAC
            + "collections?limit=100"
            + ("&offset=" + str(offset) if offset else "")
        )
        page, _ = cache.fetch(
            key, "CDSEDiscovery", url, "json", STAC, collections, refresh, 15000000
        )
        ids = [
            v["id"]
            for v in page
            if v["id"].startswith("sentinel-2-") and "l2a" in v["id"]
        ]
        if ids or len(page) < 100:
            break
    if not ids:
        raise ValueError("no Sentinel-2 L2A collection discovered")
    collection = min(ids, key=len)

    def items(b):
        rows = json.loads(b)["features"]
        if len({r["id"] for r in rows}) != len(rows):
            raise ValueError("duplicate STAC id")
        if len(rows) > 3:
            raise ValueError("unexpected result size")
        dates = []
        for item in rows:
            if item["collection"] != collection or not shape(item["geometry"]).is_valid:
                raise ValueError("bad item")
            when = utc(item["properties"]["datetime"])
            if not "2025-01-07" <= when.date().isoformat() <= "2025-01-12" or not shape(
                item["geometry"]
            ).intersects(shapely.box(*BOX)):
                raise ValueError("out of scope STAC result")
            if item["properties"].get("published"):
                utc(item["properties"]["published"])
            dates.append(when.isoformat())
        return rows, dates

    url = (
        STAC
        + "search?collections="
        + collection
        + "&bbox="
        + ",".join(map(str, BOX))
        + "&datetime=2025-01-07T00:00:00Z/2025-01-12T23:59:59Z&limit=3"
    )
    rows, m = cache.fetch(
        "stac-" + collection,
        "CDSEItems",
        url,
        "json",
        STAC,
        items,
        refresh,
        2000000,
        BOX,
    )
    print(
        collection,
        m["count"],
        [(r["properties"]["datetime"], r["properties"].get("published")) for r in rows],
    )
