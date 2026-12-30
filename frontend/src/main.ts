import { addCountries } from "./countries";
import * as C from "cesium";
import "cesium/Build/Cesium/Widgets/widgets.css";
import "./style.css";

type Point = [number, number, number];
type Sat = {
  name: string;
  family: string;
  status: string;
  status_as_of?: string;
  epoch: string;
  retrieved: string | null;
  points: Point[];
};
type Fire = {
  lon: number;
  lat: number;
  confidence: string;
  frp_mw: number | null;
  acquired: string;
  source: string;
};
type Preview = {
  mode: string;
  reference: string;
  warn: number;
  satellites: Sat[];
  events: Fire[];
  excluded: string[];
  event_error?: string;
  event_count: number;
  event_retrieved: string;
};
const el = (id: string) => document.getElementById(id)!;
const input = (id: string) => el(id) as HTMLInputElement;
const pick = el("pick") as HTMLSelectElement;
const slider = input("time");
const display = (ms: number) =>
  new Date(ms).toISOString().slice(0, 19).replace("T", " ") + " UTC";
const age = (ms: number) => ((Date.now() - ms) / 3600000).toFixed(1) + " h";
const notice = (s: string) => (el("notice").textContent += " " + s);
async function get(path: string): Promise<Preview> {
  const r = await fetch(path, { signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw Error("HTTP " + r.status);
  const data = await r.json();
  if (!data.satellites?.length) throw Error("Empty preview");
  return data;
}

async function start() {
  const offline = !import.meta.env.DEV || location.search.includes("offline");
  const data = offline
    ? await get("/synthetic.json")
    : await get("/api/preview").catch(() => {
        notice("Local API unavailable. Showing synthetic data.");
        return get("/synthetic.json");
      });
  const sats = data.satellites;
  const ref = Date.parse(data.reference);
  el("mode").textContent = data.mode + " · Local only";
  el("ref").textContent =
    "Reference " + display(ref).slice(0, 16) + "Z · " + age(ref) + " ago";
  if (data.mode !== "Synthetic fixture" && sats.length < 8)
    notice(sats.length + " of 8 catalog entries available.");
  if (data.excluded.length) notice("Excluded: " + data.excluded.join(", "));
  if (matchMedia("(max-width:820px)").matches)
    (el("panel") as HTMLDetailsElement).open = false;
  const viewer = new C.Viewer("map", {
    baseLayer: false,
    baseLayerPicker: false,
    geocoder: false,
    animation: false,
    timeline: false,
    homeButton: false,
    sceneModePicker: false,
    navigationHelpButton: false,
    infoBox: false,
    selectionIndicator: false,
    fullscreenButton: false,
    skyBox: false,
    requestRenderMode: true,
    maximumRenderTimeChange: Infinity,
  });
  const scene = viewer.scene;
  scene.backgroundColor = C.Color.fromCssColorString("#07101c");
  scene.globe.baseColor = C.Color.fromCssColorString("#10375a");
  scene.globe.showGroundAtmosphere = false;
  viewer.screenSpaceEventHandler.removeInputAction(
    C.ScreenSpaceEventType.LEFT_DOUBLE_CLICK,
  );
  let countryAt: (pos: C.Cartesian2) => string = () => "";
  addCountries(viewer)
    .then((fn) => (countryAt = fn))
    .catch(() => notice("Country layer unavailable."));
  viewer.creditDisplay.addStaticCredit(
    new C.Credit("Natural Earth · 1:110m", true),
  );
  const families = [...new Set(sats.map((s) => s.family))];
  const colors = ["#65e6d0", "#ffc36a", "#bcabff", "#7fceff"];
  const enabled = new Set(families);
  let index = 0;
  const markers = sats.map((s, i) => {
    const color = C.Color.fromCssColorString(
      colors[families.indexOf(s.family)],
    );
    return viewer.entities.add({
      id: "sat" + i,
      point: {
        pixelSize: 12,
        color,
        outlineColor: C.Color.BLACK,
        outlineWidth: 2,
      },
      label: {
        text: s.name,
        font: "600 14px sans-serif",
        style: C.LabelStyle.FILL_AND_OUTLINE,
        outlineWidth: 4,
        pixelOffset: new C.Cartesian2(0, -22),
        fillColor: color,
      },
    });
  });
  function point(s: Sat): Point {
    const t = +slider.value,
      i = Math.min(119, Math.floor(t)),
      a = s.points[i],
      b = s.points[i + 1];
    const delta = ((b[0] - a[0] + 540) % 360) - 180;
    return [
      ((a[0] + delta * (t - i) + 540) % 360) - 180,
      a[1] + (b[1] - a[1]) * (t - i),
      a[2] + (b[2] - a[2]) * (t - i),
    ];
  }
  function update() {
    const t = ref + (+slider.value - 60) * 60000;
    el("clock").textContent = display(t);
    sats.forEach((s, i) => {
      const [x, y, h] = point(s);
      markers[i].position = new C.ConstantPositionProperty(
        C.Cartesian3.fromDegrees(x, y, h * 1000),
      );
      if (i !== index) return;
      const epoch = Date.parse(s.epoch),
        gap = (t - epoch) / 3600000;
      el("details").textContent =
        y.toFixed(2) +
        "° lat   " +
        x.toFixed(2) +
        "° lon\n" +
        h.toFixed(1) +
        " km altitude";
      el("source").textContent =
        s.family +
        " · " +
        s.status +
        (s.status_as_of ? " (" + s.status_as_of + ")" : "") +
        "\nEpoch " +
        display(epoch) +
        "\n" +
        (s.retrieved
          ? "CelesTrak GP · retrieved\n" +
            display(Date.parse(s.retrieved)) +
            "\nEpoch age " +
            age(epoch)
          : "Synthetic · no source retrieval") +
        "\nEpoch offset " +
        gap.toFixed(1) +
        " h" +
        (Math.abs(gap) > data.warn ||
        (s.retrieved && Date.now() - epoch > data.warn * 3600000)
          ? " · STALE / distant epoch"
          : "");
    });
    scene.requestRender();
  }
  function center() {
    if (index < 0) return;
    const [x, y] = point(sats[index]);
    viewer.camera.setView({
      destination: C.Cartesian3.fromDegrees(
        x,
        y,
        viewer.canvas.clientWidth < 500 ? 16800000 : 14600000,
      ),
    });
  }
  let line: C.Entity | undefined;
  function select(i: number) {
    index = i;
    pick.value = String(i);
    if (line) viewer.entities.remove(line);
    if (i < 0) {
      el("details").textContent = "Enable a family to view satellites";
      el("source").textContent = "";
      return;
    }
    line = viewer.entities.add({
      show: input("track").checked,
      polyline: {
        positions: sats[i].points.map(([x, y]) =>
          C.Cartesian3.fromDegrees(x, y, 2500),
        ),
        width: 2,
        material: C.Color.fromCssColorString(
          colors[families.indexOf(sats[i].family)],
        ),
      },
    });
    update();
    center();
  }
  function filter() {
    pick.replaceChildren();
    markers.forEach((m, i) => {
      m.show = enabled.has(sats[i].family);
      if (m.show) pick.add(new Option(sats[i].name, String(i)));
    });
    pick.disabled = !pick.length;
    select(
      markers[index]?.show
        ? index
        : sats.findIndex((s) => enabled.has(s.family)),
    );
  }
  families.forEach((family, i) => {
    const l = document.createElement("label"),
      box = document.createElement("input");
    box.type = "checkbox";
    box.checked = true;
    box.onchange = () => {
      if (box.checked) enabled.add(family);
      else enabled.delete(family);
      filter();
    };
    l.style.color = box.style.accentColor = colors[i];
    l.append(box, " " + family);
    el("filters").append(l);
  });
  if (data.event_error) notice(data.event_error);
  if (data.events.length) {
    const l = document.createElement("label"),
      box = document.createElement("input");
    box.type = "checkbox";
    l.append(
      box,
      " FIRMS · NOAA-21 · 8 Jan 2025 · " +
        data.events.length +
        " of " +
        data.event_count +
        " retrospective detections · retrieved " +
        display(Date.parse(data.event_retrieved)),
    );
    el("events").replaceChildren(l);
    const fires = data.events.map((f, i) =>
      viewer.entities.add({
        id: "fire" + i,
        position: C.Cartesian3.fromDegrees(f.lon, f.lat, 2000),
        show: false,
        point: { color: C.Color.ORANGERED, pixelSize: 7 },
      }),
    );
    box.onchange = () => {
      fires.forEach((e) => (e.show = box.checked));
      if (box.checked)
        viewer.camera.setView({
          destination: C.Cartesian3.fromDegrees(-118, 34, 500000),
        });
    };
  }
  viewer.screenSpaceEventHandler.setInputAction(
    (event: { position: C.Cartesian2 }) => {
      const hits = scene
        .drillPick(event.position)
        .map((hit) => hit.id)
        .filter(Boolean);
      const id =
        hits.find(
          (hit) => hit.id.startsWith("sat") || hit.id.startsWith("fire"),
        ) ?? hits.find((hit) => hit.name);
      if (!id) {
        el("place").textContent = countryAt(event.position);
        return;
      }
      if (id.id.startsWith("sat")) select(+id.id.slice(3));
      else if (id.id.startsWith("fire")) {
        const f = data.events[+id.id.slice(4)];
        el("place").textContent =
          f.source +
          " · " +
          f.acquired +
          " · confidence " +
          ({ l: "low", n: "nominal", h: "high" }[f.confidence] ??
            f.confidence) +
          (f.frp_mw === null ? "" : " · FRP " + f.frp_mw + " MW");
      } else if (id.name) el("place").textContent = id.name;
    },
    C.ScreenSpaceEventType.LEFT_CLICK,
  );
  input("track").onchange = () => {
    if (line) line.show = input("track").checked;
  };
  pick.onchange = () => select(+pick.value);
  slider.oninput = update;
  el("reset").onclick = center;
  let timer: number | undefined;
  function stop() {
    clearInterval(timer);
    timer = undefined;
    el("play").textContent = "Play";
  }
  el("play").onclick = () => {
    if (timer) return stop();
    if (+slider.value >= 120) slider.value = "0";
    el("play").textContent = "Pause";
    timer = window.setInterval(() => {
      slider.value = String(+slider.value + 0.1);
      update();
      if (+slider.value >= 120) stop();
    }, 100);
  };
  filter();
}
start().catch((e) => {
  el("mode").textContent = "Preview failed · check WebGL and local assets";
  notice(String(e));
  console.error(e);
});
