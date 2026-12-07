// Preview scene (inlined after kit.js by build-preview.js; STATIONS is injected).
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const q = new URLSearchParams(location.search);
if (q.get('ui') === '0') document.body.classList.add('noui');
const state = { slug: q.get('station') || 'zeytinburnu', night: q.get('night') === '1', lod: q.get('lod') === '1' ? 1 : 0, view: q.get('view') || 'overview' };
const all = [...STATIONS.stations, { ...STATIONS.generic, slug: 'generic', name: 'Generic (modular)' }];

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Math.min(2, devicePixelRatio));
renderer.setSize(innerWidth, innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
// image-based light standing in for the app's city_environment.hdr
const envMap = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
scene.environment = envMap;
const camera = new THREE.PerspectiveCamera(42, innerWidth / innerHeight, 0.3, 3000);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true; controls.maxPolarAngle = Math.PI * 0.495;
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(innerWidth, innerHeight), 0.32, 0.4, 0.9);
composer.addPass(bloom); composer.addPass(new OutputPass());

// ---- lights
const hemi = new THREE.HemisphereLight(0xfff6ec, 0xd8cfc2, 1.6); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff2e0, 2.4);
sun.position.set(-60, 90, -40); sun.castShadow = true;
Object.assign(sun.shadow.camera, { left: -110, right: 110, top: 110, bottom: -110, near: 1, far: 300 });
sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03;
scene.add(sun, sun.target);
const nightLights = new THREE.Group(); scene.add(nightLights);

// ---- context: Mapbox-Standard-like road corridor
const ctx = new THREE.Group(); scene.add(ctx);
const flat = (c, r = 0.95) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: 0 });
const C = { land: flat(0xF5E8D7), asphalt: flat(0x6C6D72), busway: flat(0x64656B), side: flat(0xD9D1C9), green: flat(0x9ACB7E), line: flat(0xF4F1EA), yellow: flat(0xE5C96C), bldg: flat(0xF7EDE4, 0.9), barrier: flat(0xC9C3B8) };
function strip(mat, x0, x1, y, z0, z1) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), mat);
  m.rotation.x = -Math.PI / 2; m.position.set((x0 + x1) / 2, y, (z0 + z1) / 2); m.receiveShadow = true; ctx.add(m); return m;
}
function block(mat, x, y, z, sx, sy, sz) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), mat); m.position.set(x, y + sy / 2, z); m.castShadow = m.receiveShadow = true; ctx.add(m); return m;
}
function buildContext(P) {
  ctx.clear();
  const W = P.width, hw = W / 2, Z = 260, oL = P.outerLeft, oR = P.outerRight;
  strip(C.land, -400, 400, -0.02, -400, 400);
  const edgeL = -(oL - 3.6), edgeR = oR - 3.6;                 // carriageway outer edges (tower stand-off 3.6 m)
  strip(C.asphalt, edgeL, edgeR, 0, -Z, Z);
  for (const s of [-1, 1]) {
    strip(C.busway, s > 0 ? hw : -hw - 3.7, s > 0 ? hw + 3.7 : -hw, 0.004, -Z, Z);
    block(C.barrier, s * (hw + 3.95), 0, 0, 0.35, 0.8, 2 * Z);   // busway separator barrier
    // dashed lane lines in the general carriageway
    const a = s > 0 ? hw + 4.2 : edgeL, b = s > 0 ? edgeR : -hw - 4.2;
    for (let x = a + 3.5; x < b - 1.5; x += 3.5) for (let z = -Z; z < Z; z += 12) strip(C.line, x - 0.08, x + 0.08, 0.006, z, z + 5);
    // sidewalks + verge beyond the towers
    const sx0 = s > 0 ? edgeR : -400, sx1 = s > 0 ? 400 : edgeL;
    block(C.side, (s > 0 ? edgeR + 4.5 : edgeL - 4.5), 0, 0, 9, 0.15, 2 * Z);
    strip(C.green, s > 0 ? edgeR + 9 : sx0, s > 0 ? sx1 : edgeL - 9, 0.01, -Z, Z);
    for (let k = 0; k < 7; k++) {
      const x = s * (Math.max(oL, oR) + 26 + (k % 3) * 22), z = -150 + k * 48;
      block(C.bldg, x, 0, z, 16 + (k % 2) * 8, 10 + ((k * 7) % 4) * 6, 22);
    }
  }
  strip(C.line, edgeL + 0.3, edgeL + 0.45, 0.006, -Z, Z); strip(C.line, edgeR - 0.45, edgeR - 0.3, 0.006, -Z, Z);
  // an articulated metrobus at the right-hand platform edge, for scale
  const bus = new THREE.Group(), white = flat(0xF4F4F2, 0.5), glass = flat(0x2C3440, 0.3), red = flat(0xC8453B, 0.6);
  for (const [z0, len] of [[0, 11.6], [12.2, 6.2]]) {
    const body = new THREE.Mesh(new THREE.BoxGeometry(2.55, 2.75, len), white); body.position.set(0, 0.35 + 1.375, z0 + len / 2);
    const win = new THREE.Mesh(new THREE.BoxGeometry(2.57, 1.05, len - 0.6), glass); win.position.set(0, 1.95, z0 + len / 2);
    const band = new THREE.Mesh(new THREE.BoxGeometry(2.57, 0.18, len), red); band.position.set(0, 1.1, z0 + len / 2);
    [body, win, band].forEach((m) => { m.castShadow = true; bus.add(m); });
  }
  bus.position.set(hw + 1.75, 0, 6); ctx.add(bus);
}

// ---- station
let current = null, matsDay = makeThreeMaterials(false);
function buildScene() {
  const P = all.find((s) => s.slug === state.slug) ?? all[0];
  if (current) scene.remove(current);
  const built = buildStation(P), lod1 = buildStationLOD1(P), st = stats(built, lod1);
  current = stationObject(built, matsDay, lod1);
  current.getObjectByName('lod0').visible = state.lod === 0;
  current.getObjectByName('lod1').visible = state.lod === 1;
  current.traverse((o) => { if (o.isMesh) { o.castShadow = !o.material.some?.((m) => m.transparent); o.receiveShadow = true; } });
  scene.add(current);
  buildContext(P);
  // night point lights: one per two canopy bays + bridge + stair feet (preview only; the app uses emissive + its own light rig)
  nightLights.clear();
  const m = built.meta, f = m.flip, pr = canopyProfile(P.canopy, P.width, P.height);
  for (let k = 0; k < m.bayN; k += 2) {
    const l = new THREE.PointLight(0xffe2b8, 22, 16, 2); l.position.set(0, pr.y(0) - 0.8, f * (m.roofStart + m.bayLength * (k + 0.5))); nightLights.add(l);
  }
  for (const x of [-P.outerLeft * 0.5, P.outerRight * 0.5, 0, -P.outerLeft, P.outerRight]) {
    const l = new THREE.PointLight(0xffe2b8, 22, 10, 2); l.position.set(x, m.D + 2.3, f * m.bridgeZ); nightLights.add(l);
  }
  document.getElementById('stats').textContent =
    `${P.name}\nL ${P.length} m · W ${P.width} m · ${P.canopy}\n` +
    `LOD0 ${st.lod0Triangles.toLocaleString()} tris · ${st.instances} inst · ${st.modules} meshes\n` +
    `LOD1 ${st.lod1Triangles} tris · materials ${st.materials.length}`;
  applyNight(); setView(state.view, P, m);
}
function applyNight() {
  const n = state.night;
  document.documentElement.dataset.night = n ? '1' : '0';
  scene.background = new THREE.Color(n ? 0x0f1526 : 0xeee3da);
  scene.fog = new THREE.Fog(n ? 0x0f1526 : 0xeee3da, 260, 900);
  hemi.intensity = n ? 0.18 : 0.9; scene.environmentIntensity = n ? 0.06 : 0.4; hemi.color.set(n ? 0x8ea0d8 : 0xfff6ec); hemi.groundColor.set(n ? 0x1a1e2a : 0xd8cfc2);
  sun.intensity = n ? 0.08 : 2.4; sun.color.set(n ? 0x9fb3ff : 0xfff2e0);
  renderer.toneMappingExposure = n ? 1.0 : 1.0;
  const L = MATERIALS.st_light; matsDay.st_light.emissiveIntensity = n ? L.emissiveNight : L.emissiveDay;
  nightLights.visible = n; bloom.enabled = n;
  document.getElementById('day').setAttribute('aria-pressed', String(!n));
  document.getElementById('night').setAttribute('aria-pressed', String(n));
}
function setView(v, P = all.find((s) => s.slug === state.slug), m) {
  state.view = v; m = m ?? buildStation(P).meta;
  const f = m.flip, zc = f * (m.roofStart + m.roofEnd) / 2, zb = f * m.bridgeZ;
  const views = {
    overview: [[-30, 21, zb - 26], [3, 2, zb + 30]],
    platform: [[Math.max(0.95, P.width / 2 - 1.75), 1.65 + m.top, f * (m.roofEnd - 4)], [-0.3, 2.2, f * (m.roofStart + 2)]],
    bridge: [[P.outerRight * 0.55, m.D + 9, zb + 22], [-P.outerLeft * 0.25, m.D - 1, zb]],
    far: [[-150, 120, zb - 170], [0, 0, zc]],
  };
  const [eye, at] = views[v] ?? views.overview;
  camera.position.set(...eye); controls.target.set(...at); controls.update();
}

// ---- UI
const sel = document.getElementById('station');
for (const s of all) sel.add(new Option(s.name, s.slug, false, s.slug === state.slug));
sel.onchange = () => { state.slug = sel.value; buildScene(); };
document.getElementById('day').onclick = () => { state.night = false; applyNight(); };
document.getElementById('night').onclick = () => { state.night = true; applyNight(); };
for (const k of [0, 1]) document.getElementById('lod' + k).onclick = () => {
  state.lod = k; current.getObjectByName('lod0').visible = k === 0; current.getObjectByName('lod1').visible = k === 1;
  document.getElementById('lod0').setAttribute('aria-pressed', String(k === 0)); document.getElementById('lod1').setAttribute('aria-pressed', String(k === 1));
};
document.querySelectorAll('[data-view]').forEach((b) => (b.onclick = () => setView(b.dataset.view)));
addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight); composer.setSize(innerWidth, innerHeight);
});

buildScene();
document.getElementById('lod' + state.lod).click();
let frames = 0;
renderer.setAnimationLoop(() => {
  controls.update(); composer.render();
  if (++frames === 4) window.__ready = true;
});
