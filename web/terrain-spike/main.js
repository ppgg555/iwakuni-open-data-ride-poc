import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

const DATA = {
  geo: "/data/derived/shiroyama-dem5a-merged.geo.json",
  heights: "/web/terrain-spike/heights.bin",
  routes: [
    {
      url: "/data/derived/route-candidate-01-summit-wide-road.geojson",
      color: 0xff8844,
      name: "候補1",
    },
    {
      url: "/data/derived/route-candidate-02-east-slope-climb-path.geojson",
      color: 0x44ccff,
      name: "候補2",
    },
  ],
};

const statusEl = document.getElementById("status");
const container = document.getElementById("app");

const M_PER_DEG_LAT = 111_320;

function setStatus(text) {
  statusEl.textContent = text;
}

function latLonToLocal(lat, lon, origin) {
  const x = (lon - origin.lon) * M_PER_DEG_LAT * Math.cos((origin.lat * Math.PI) / 180);
  const z = -(lat - origin.lat) * M_PER_DEG_LAT;
  return { x, z };
}

function sampleElevation(heights, geo, lat, lon, nodata) {
  const { south, west, north } = geo.bbox;
  const plat = Math.abs(geo.pixel_size_deg.lat);
  const plon = geo.pixel_size_deg.lon;
  const w = geo.size.width;
  const h = geo.size.height;
  const r = Math.floor((north - lat) / plat);
  const c = Math.floor((lon - west) / plon);
  if (r < 0 || c < 0 || r >= h || c >= w) return null;
  const v = heights[r * w + c];
  if (v == null || v <= nodata + 1) return null;
  return v;
}

function elevationColor(t, minE, maxE) {
  const u = Math.max(0, Math.min(1, (t - minE) / (maxE - minE || 1)));
  const low = new THREE.Color(0x2d5a3d);
  const mid = new THREE.Color(0x8b7355);
  const high = new THREE.Color(0xf0f0e8);
  const color = low.clone();
  if (u < 0.5) color.lerp(mid, u * 2);
  else color.lerp(high, (u - 0.5) * 2);
  return color;
}

function minMax(heights, nodata) {
  let minE = Infinity;
  let maxE = -Infinity;
  for (let i = 0; i < heights.length; i++) {
    const v = heights[i];
    if (v == null || v <= nodata + 1) continue;
    if (v < minE) minE = v;
    if (v > maxE) maxE = v;
  }
  return { minE, maxE };
}

async function loadDem() {
  const geo = await fetch(DATA.geo).then((r) => {
    if (!r.ok) throw new Error(`geo.json: ${r.status}`);
    return r.json();
  });
  const buf = await fetch(DATA.heights).then((r) => {
    if (!r.ok) throw new Error(`heights.bin: ${r.status}（python で再生成が必要）`);
    return r.arrayBuffer();
  });
  const heights = new Float32Array(buf);
  const expected = geo.size.width * geo.size.height;
  if (heights.length !== expected) {
    throw new Error(`heights.bin サイズ不一致: ${heights.length} !== ${expected}`);
  }
  const nodata = geo.nodata ?? -9999;
  return { geo, heights, nodata };
}

function buildTerrain(geo, heights, nodata) {
  const w = geo.size.width;
  const h = geo.size.height;
  const { south, west, north, east } = geo.bbox;
  const origin = { lat: (south + north) / 2, lon: (west + east) / 2 };

  const positions = [];
  const colors = [];
  const indices = [];
  const valid = [];

  for (let r = 0; r < h; r++) {
    for (let c = 0; c < w; c++) {
      const i = r * w + c;
      const v = heights[i];
      const ok = v != null && v > nodata + 1;
      valid.push(ok);
      const lat = north - (r + 0.5) * Math.abs(geo.pixel_size_deg.lat);
      const lon = west + (c + 0.5) * geo.pixel_size_deg.lon;
      const { x, z } = latLonToLocal(lat, lon, origin);
      positions.push(x, ok ? v : 0, z);
    }
  }

  const { minE, maxE } = minMax(heights, nodata);

  for (let r = 0; r < h; r++) {
    for (let c = 0; c < w; c++) {
      const i = r * w + c;
      const v = heights[i];
      const col = valid[i] ? elevationColor(v, minE, maxE) : new THREE.Color(0x222222);
      colors.push(col.r, col.g, col.b);
    }
  }

  for (let r = 0; r < h - 1; r++) {
    for (let c = 0; c < w - 1; c++) {
      const a = r * w + c;
      const b = a + 1;
      const d = a + w;
      const e = d + 1;
      if (!valid[a] || !valid[b] || !valid[d] || !valid[e]) continue;
      indices.push(a, d, b, b, d, e);
    }
  }

  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geometry.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();

  const material = new THREE.MeshStandardMaterial({
    vertexColors: true,
    flatShading: false,
    roughness: 0.92,
    metalness: 0.02,
  });
  const mesh = new THREE.Mesh(geometry, material);
  mesh.receiveShadow = true;
  return { mesh, origin, minE, maxE, geo, heights, nodata };
}

async function loadRouteLine(url, color, ctx) {
  const fc = await fetch(url).then((r) => {
    if (!r.ok) throw new Error(`${url}: ${r.status}`);
    return r.json();
  });
  const feature = fc.features[0];
  const coords = feature.geometry.coordinates;
  const points = [];
  for (const [lon, lat] of coords) {
    const elev = sampleElevation(ctx.heights, ctx.geo, lat, lon, ctx.nodata);
    const { x, z } = latLonToLocal(lat, lon, ctx.origin);
    if (elev == null) continue;
    points.push(new THREE.Vector3(x, elev + 2, z));
  }
  if (points.length < 2) return null;
  const curve = new THREE.CatmullRomCurve3(points);
  const tube = new THREE.TubeGeometry(curve, Math.max(points.length * 2, 32), 4, 8, false);
  const mat = new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: 0.35 });
  return new THREE.Mesh(tube, mat);
}

function initScene(terrainMesh) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x87a8c4);
  scene.fog = new THREE.Fog(0x87a8c4, 800, 4500);

  const camera = new THREE.PerspectiveCamera(55, innerWidth / innerHeight, 1, 20000);
  camera.position.set(400, 380, 520);

  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.setSize(innerWidth, innerHeight);
  renderer.shadowMap.enabled = true;
  container.appendChild(renderer.domElement);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.target.set(0, 120, 0);
  controls.maxPolarAngle = Math.PI / 2.05;

  scene.add(new THREE.HemisphereLight(0xddeeff, 0x445533, 0.55));
  const sun = new THREE.DirectionalLight(0xfff5e0, 1.1);
  sun.position.set(600, 900, 400);
  sun.castShadow = true;
  scene.add(sun);
  scene.add(terrainMesh);

  const grid = new THREE.GridHelper(3000, 30, 0x334455, 0x223344);
  grid.position.y = ctxMinY(terrainMesh);
  scene.add(grid);

  window.addEventListener("resize", () => {
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(innerWidth, innerHeight);
  });

  function animate() {
    requestAnimationFrame(animate);
    controls.update();
    renderer.render(scene, camera);
  }
  animate();
  return { scene, camera, controls };
}

function ctxMinY(mesh) {
  mesh.geometry.computeBoundingBox();
  return mesh.geometry.boundingBox?.min.y ?? 0;
}

async function main() {
  try {
    setStatus("DEM を読み込み中…");
    const { geo, heights, nodata } = await loadDem();
    setStatus("地形メッシュを構築中…");
    const ctx = buildTerrain(geo, heights, nodata);
    const { mesh, origin, minE, maxE } = ctx;

    const sceneCtx = initScene(mesh);
    sceneCtx.controls.target.set(0, (minE + maxE) / 2, 0);

    for (const route of DATA.routes) {
      const line = await loadRouteLine(route.url, route.color, { ...ctx, origin, geo, heights, nodata });
      if (line) sceneCtx.scene.add(line);
    }

    const span =
      (geo.bbox.north - geo.bbox.south) * M_PER_DEG_LAT * 0.001 +
      (geo.bbox.east - geo.bbox.west) * M_PER_DEG_LAT * Math.cos((origin.lat * Math.PI) / 180) * 0.001;
    setStatus(
      `DEM5A ${geo.size.width}×${geo.size.height}px · 標高 ${minE.toFixed(0)}〜${maxE.toFixed(0)} m · 範囲おおよそ ${span.toFixed(1)} km`
    );
  } catch (err) {
    console.error(err);
    setStatus(`エラー: ${err.message}（リポジトリ直下で python -m http.server を起動してください）`);
  }
}

main();