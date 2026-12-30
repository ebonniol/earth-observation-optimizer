import * as C from "cesium";

type Polygon = [number, number][][];
type Country = {
  properties: { name: string };
  geometry:
    | { type: "Polygon"; coordinates: Polygon }
    | { type: "MultiPolygon"; coordinates: Polygon[] };
};

// One equirectangular texture and the same paths for point selection.
// This is a display layer only, not a geographic analysis engine.
export async function addCountries(viewer: C.Viewer) {
  const canvas = document.createElement("canvas");
  canvas.width = 4096;
  canvas.height = 2048;
  const ctx = canvas.getContext("2d")!;
  const scale = canvas.width / 360;
  const res = await fetch("/countries.geojson");
  if (!res.ok) throw Error("Map unavailable");
  const features: Country[] = (await res.json()).features;
  ctx.fillStyle = "#10375a";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = "#265862";
  ctx.strokeStyle = "#86b8b8";
  ctx.lineWidth = 1.55;
  const paths = features.map(({ geometry, properties }) => {
    const path = new Path2D();
    const polygons =
      geometry.type === "Polygon"
        ? [geometry.coordinates]
        : geometry.coordinates;
    for (const polygon of polygons)
      for (const ring of polygon) {
        ring.forEach(([lon, lat], i) => {
          const x = (lon + 180) * scale,
            y = (90 - lat) * scale;
          if (i === 0) path.moveTo(x, y);
          else path.lineTo(x, y);
        });
        path.closePath();
      }
    ctx.fill(path, "evenodd");
    ctx.stroke(path);
    return { path, name: properties.name };
  });
  const layer = await C.SingleTileImageryProvider.fromUrl(canvas.toDataURL());
  viewer.imageryLayers.addImageryProvider(layer);
  viewer.scene.requestRender();
  return (pos: C.Cartesian2) => {
    const xyz = viewer.camera.pickEllipsoid(pos);
    if (!xyz) return "";
    const p = C.Cartographic.fromCartesian(xyz);
    const x = (C.Math.toDegrees(p.longitude) + 180) * scale;
    const y = (90 - C.Math.toDegrees(p.latitude)) * scale;
    return (
      paths.find(({ path }) => ctx.isPointInPath(path, x, y, "evenodd"))
        ?.name ?? "Open water"
    );
  };
}
