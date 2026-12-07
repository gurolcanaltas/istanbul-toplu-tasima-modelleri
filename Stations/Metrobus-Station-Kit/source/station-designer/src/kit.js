// Metrobus station + footbridge kit v2 (parametric, three.js).
//
// Runs unchanged in Node (generate.js -> GLB) and in the browser (preview.html, inlined by build-preview.js).
// Local frame = the app's StationModel / StationBridgeLayout frame: metres, x = right of the route,
// y = up (road surface = 0), z = BACK along the route (station centre z = 0). The footbridge crosses
// along x at z = bridgeZ. Every repeated part is a separate module (one mesh, several material
// primitives) that is placed by an instance record {module, x, y, z, yaw} so SceneKit can share geometry.
import * as THREE from 'three';

// ---------------------------------------------------------------- palette / materials (max 6)

export const MATERIALS = {
  // name: [base colour, roughness, metalness, extra]
  st_concrete: { color: 0xD8D2C6, roughness: 0.92, metalness: 0.0 },          // platform, stair treads, piers
  st_steel:    { color: 0x4A4F55, roughness: 0.5, metalness: 0.35 },         // frame, columns, truss, rails
  st_finish:   { color: 0xEFE8DF, roughness: 0.6, metalness: 0.05 },          // fascias, gutters, slats, cabinets
  st_tactile:  { color: 0xE5C96C, roughness: 0.8, metalness: 0.0 },           // tactile edge strip, step nosing
  st_glass:    { color: 0x9DBFCE, roughness: 0.08, metalness: 0.0, opacity: 0.4, transparent: true, doubleSided: true },
  st_light:    { color: 0xFFF1D6, roughness: 0.5, metalness: 0.0, emissive: 0xFFE7BF, emissiveDay: 0.35, emissiveNight: 3.0 },
};
export const MATERIAL_ORDER = Object.keys(MATERIALS);

// ---------------------------------------------------------------- low-level mesh accumulator

const v3 = (x, y, z) => new THREE.Vector3(x, y, z);

class Parts {
  constructor() { this.m = {}; }
  bucket(mat) {
    if (!MATERIALS[mat]) throw new Error('unknown material ' + mat);
    return (this.m[mat] ??= { p: [], n: [], i: [] });
  }
  /** Flat quad a-b-c-d; flipped so its normal agrees with `facing` when given. */
  quad(mat, a, b, c, d, facing) {
    a = toV(a); b = toV(b); c = toV(c); d = toV(d);
    let n = new THREE.Vector3().crossVectors(b.clone().sub(a), c.clone().sub(a));
    if (n.lengthSq() < 1e-12) n = new THREE.Vector3().crossVectors(c.clone().sub(a), d.clone().sub(a));
    if (n.lengthSq() < 1e-12) return;
    n.normalize();
    if (facing && n.dot(toV(facing)) < 0) { [b, d] = [d, b]; n.negate(); }
    const B = this.bucket(mat), base = B.p.length / 3;
    for (const q of [a, b, c, d]) { B.p.push(q.x, q.y, q.z); B.n.push(n.x, n.y, n.z); }
    B.i.push(base, base + 1, base + 2, base, base + 2, base + 3);
  }
  /** Axis-aligned box; `skip` lists faces to drop: px nx py ny pz nz. */
  box(mat, x0, y0, z0, x1, y1, z1, skip = 'ny') {
    const f = (k) => !skip.includes(k);
    if (f('py')) this.quad(mat, [x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1], [0, 1, 0]);
    if (f('ny')) this.quad(mat, [x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [0, -1, 0]);
    if (f('pz')) this.quad(mat, [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], [0, 0, 1]);
    if (f('nz')) this.quad(mat, [x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [0, 0, -1]);
    if (f('px')) this.quad(mat, [x1, y0, z0], [x1, y0, z1], [x1, y1, z1], [x1, y1, z0], [1, 0, 0]);
    if (f('nx')) this.quad(mat, [x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], [-1, 0, 0]);
  }
  /** Rectangular bar from a to b (w across, h "up"), 4 sides, optional end caps. */
  bar(mat, a, b, w, h, caps = false) {
    a = toV(a); b = toV(b);
    const d = b.clone().sub(a); if (d.lengthSq() < 1e-10) return;
    const z = d.clone().normalize();
    const up = Math.abs(z.y) > 0.98 ? v3(1, 0, 0) : v3(0, 1, 0);
    const x = new THREE.Vector3().crossVectors(up, z).normalize().multiplyScalar(w / 2);
    const y = new THREE.Vector3().crossVectors(z, x).normalize().multiplyScalar(h / 2);
    const c = (p, sx, sy) => p.clone().addScaledVector(x, sx).addScaledVector(y, sy);
    const ring = [[1, 1], [-1, 1], [-1, -1], [1, -1]];
    for (let k = 0; k < 4; k++) {
      const [s0, t0] = ring[k], [s1, t1] = ring[(k + 1) % 4];
      const mid = x.clone().multiplyScalar((s0 + s1) / 2).add(y.clone().multiplyScalar((t0 + t1) / 2));
      this.quad(mat, c(a, s0, t0), c(a, s1, t1), c(b, s1, t1), c(b, s0, t0), mid);
    }
    if (caps) {
      this.quad(mat, ...ring.map(([s, t]) => c(a, s, t)), z.clone().negate());
      this.quad(mat, ...ring.map(([s, t]) => c(b, s, t)), z);
    }
  }
  /** Smooth cylinder from a to b. */
  cyl(mat, a, b, r, seg = 10, capTop = true) {
    a = toV(a); b = toV(b);
    const z = b.clone().sub(a).normalize();
    const up = Math.abs(z.y) > 0.98 ? v3(1, 0, 0) : v3(0, 1, 0);
    const x = new THREE.Vector3().crossVectors(up, z).normalize(), y = new THREE.Vector3().crossVectors(z, x);
    const B = this.bucket(mat), base = B.p.length / 3;
    for (let k = 0; k < seg; k++) {
      const t = (k / seg) * Math.PI * 2, n = x.clone().multiplyScalar(Math.cos(t)).addScaledVector(y, Math.sin(t));
      for (const p of [a, b]) { const q = p.clone().addScaledVector(n, r); B.p.push(q.x, q.y, q.z); B.n.push(n.x, n.y, n.z); }
    }
    for (let k = 0; k < seg; k++) {
      const i0 = base + 2 * k, i1 = base + 2 * ((k + 1) % seg);
      B.i.push(i0, i1, i1 + 1, i0, i1 + 1, i0 + 1);
    }
    if (capTop) {
      const cb = B.p.length / 3;
      for (let k = 0; k < seg; k++) {
        const t = (k / seg) * Math.PI * 2, q = b.clone().addScaledVector(x, r * Math.cos(t)).addScaledVector(y, r * Math.sin(t));
        B.p.push(q.x, q.y, q.z); B.n.push(z.x, z.y, z.z);
      }
      for (let k = 1; k < seg - 1; k++) B.i.push(cb, cb + k, cb + k + 1);
    }
  }
  /** Profile [[u, y], ...] swept straight along the axis from s0 to s1 with smooth profile normals.
   *  axis 'z': u = x, sweep along z.  axis 'x': u = z, sweep along x. */
  sheet(mat, profile, s0, s1, axis = 'z', lift = 0) {
    const B = this.bucket(mat), base = B.p.length / 3;
    const P = (u, y, s) => (axis === 'z' ? [u, y, s] : [s, y, u]);
    const nrm = profile.map((_, k) => {
      const a = profile[Math.max(0, k - 1)], b = profile[Math.min(profile.length - 1, k + 1)];
      let du = b[0] - a[0], dy = b[1] - a[1]; const l = Math.hypot(du, dy) || 1; du /= l; dy /= l;
      return P(-dy, du, 0); // left normal of the profile tangent = up for a profile drawn left->right
    });
    profile.forEach(([u, y], k) => {
      for (const s of [s0, s1]) { B.p.push(...P(u, y + lift, s)); B.n.push(...nrm[k]); }
    });
    for (let k = 0; k < profile.length - 1; k++) {
      const i0 = base + 2 * k, i1 = i0 + 2;
      // winding so the face normal is +y-ish for a left->right profile
      if (axis === 'z') B.i.push(i0, i0 + 1, i1 + 1, i0, i1 + 1, i1);
      else B.i.push(i0, i1, i1 + 1, i0, i1 + 1, i0 + 1);
    }
  }
  get triangles() { return Object.values(this.m).reduce((s, b) => s + b.i.length / 3, 0); }
  /** One BufferGeometry with a group per material (MATERIAL_ORDER), names in userData.materials. */
  geometry(name) {
    const mats = MATERIAL_ORDER.filter((k) => this.m[k]?.i.length);
    const P = [], N = [], I = [], groups = [];
    for (const k of mats) {
      const b = this.m[k], off = P.length / 3, start = I.length;
      P.push(...b.p); N.push(...b.n); for (const i of b.i) I.push(i + off);
      groups.push([start, b.i.length]);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
    g.setIndex(P.length / 3 > 65535 ? new THREE.Uint32BufferAttribute(I, 1) : new THREE.Uint16BufferAttribute(I, 1));
    groups.forEach(([s, c], k) => g.addGroup(s, c, k));
    g.userData = { materials: mats, name };
    g.name = name;
    g.computeBoundingBox();
    return g;
  }
}
function toV(p) { return p.isVector3 ? p.clone() : v3(p[0], p[1], p[2]); }
const lin = (a, b, n) => Array.from({ length: n + 1 }, (_, k) => a + ((b - a) * k) / n);

// ---------------------------------------------------------------- canopy profiles

/** Roof surface height (top of glazing) across x for each canopy type. */
export function canopyProfile(type, W, H) {
  if (type === 'arched') {
    const rw = W + 1.2, rise = 1.05, spring = H - rise;
    return { rw, y: (x) => spring + rise * (1 - (2 * x / rw) ** 2), cols: [-(W / 2 - 0.95), W / 2 - 0.95], segs: 12 };
  }
  if (type === 'butterfly') {
    const rw = W + 1.4;
    return { rw, y: (x) => H - 0.6 + 0.6 * Math.abs(2 * x / rw) ** 1.5, cols: [0], segs: 12 };
  }
  // flat / modular / open: 3 % cross-fall toward the -x gutter
  const rw = W + 0.9;
  return { rw, y: (x) => H - 0.12 + 0.12 * (x / (rw / 2)), cols: [-(W / 2 - 0.9), W / 2 - 0.9], segs: 2 };
}
function profilePts(pr, n = pr.segs) { return lin(-pr.rw / 2, pr.rw / 2, n).map((x) => [x, pr.y(x)]); }

// ---------------------------------------------------------------- station modules

const M = {}; // module builders: (params) => Parts

/** 4 m platform slab segment, z 0..B: concrete deck, white coping, yellow tactile strips. */
M.platform_seg = ({ W, B, top }) => {
  const p = new Parts(), h = W / 2, y = top;
  p.quad('st_concrete', [-h + 0.62, y, 0], [h - 0.62, y, 0], [h - 0.62, y, B], [-h + 0.62, y, B], [0, 1, 0]);
  for (const s of [-1, 1]) {
    const xa = s * (h - 0.62), xb = s * (h - 0.12), xc = s * h;
    p.quad('st_tactile', [xa, y + 0.004, 0], [xb, y + 0.004, 0], [xb, y + 0.004, B], [xa, y + 0.004, B], [0, 1, 0]);
    p.quad('st_finish', [xb, y, 0], [xc, y, 0], [xc, y, B], [xb, y, B], [0, 1, 0]);
    p.quad('st_concrete', [xc, 0, 0], [xc, y, 0], [xc, y, B], [xc, 0, B], [s, 0, 0]);
    // dark kerb shadow line under the coping (reads as the platform edge from far away)
    p.quad('st_steel', [xc + s * 0.01, y - 0.06, 0], [xc + s * 0.01, y - 0.02, 0], [xc + s * 0.01, y - 0.02, B], [xc + s * 0.01, y - 0.06, B], [s, 0, 0]);
  }
  return p;
};
M.platform_cap = ({ W, top }) => {
  const p = new Parts();
  p.quad('st_concrete', [-W / 2, 0, 0], [W / 2, 0, 0], [W / 2, top, 0], [-W / 2, top, 0], [0, 0, -1]);
  return p;
};

/** Transverse roof frame at a bay line (rib / arms / beam) for the canopy type. */
M.rib = ({ type, W, H }) => {
  const p = new Parts(), pr = canopyProfile(type, W, H);
  if (type === 'arched') {
    const pts = lin(-pr.rw / 2, pr.rw / 2, 10).map((x) => v3(x, pr.y(x) - 0.17, 0));
    for (let k = 0; k < pts.length - 1; k++) p.bar('st_steel', pts[k], pts[k + 1], 0.14, 0.26);
    // knee braces from the columns
    for (const cx of pr.cols) {
      const s = Math.sign(cx), yc = pr.y(cx) - 0.3;
      p.bar('st_steel', [cx, yc - 0.55, 0], [cx + s * 0.9, pr.y(cx + s * 0.9) - 0.3, 0], 0.08, 0.08);
      p.bar('st_steel', [cx, yc - 0.55, 0], [cx - s * 0.9, pr.y(cx - s * 0.9) - 0.3, 0], 0.08, 0.08);
    }
  } else if (type === 'butterfly') {
    const yc = H - 0.95;
    for (const s of [-1, 1]) {
      const tip = v3(s * pr.rw / 2, pr.y(pr.rw / 2) - 0.08, 0);
      p.bar('st_steel', [0, yc, 0], tip, 0.16, 0.2);                      // lower tapered arm
      const up = lin(0, s * pr.rw / 2, 4).map((x) => v3(x, pr.y(x) - 0.08, 0));
      for (let k = 0; k < up.length - 1; k++) p.bar('st_steel', up[k], up[k + 1], 0.1, 0.12);
      p.bar('st_steel', [s * pr.rw * 0.25, pr.y(pr.rw * 0.25) - 0.1, 0], [s * pr.rw * 0.18, yc + 0.12, 0], 0.06, 0.06);
    }
  } else {
    const y0 = pr.y(-pr.rw / 2) - 0.3, y1 = pr.y(pr.rw / 2) - 0.3;
    p.bar('st_steel', [-pr.rw / 2, y0, 0], [pr.rw / 2, y1, 0], 0.16, 0.32);
  }
  return p;
};

/** Roof bay z 0..B between two ribs: glazing, purlins, gutters / fascias. */
M.roof_bay = ({ type, W, H, B }) => {
  const p = new Parts(), pr = canopyProfile(type, W, H);
  const pts = profilePts(pr);
  if (type === 'modular') {
    // opaque centre third, glazed outer panels (the 2018 modular canopy detail)
    const third = pr.rw / 6;
    p.sheet('st_glass', pts.filter(([x]) => x <= -third + 1e-6).concat([[-third, pr.y(-third)]]), 0.08, B - 0.08);
    p.sheet('st_finish', [[-third, pr.y(-third) + 0.005], [third, pr.y(third) + 0.005]], 0, B);
    p.sheet('st_glass', [[third, pr.y(third)]].concat(pts.filter(([x]) => x >= third - 1e-6)), 0.08, B - 0.08);
  } else if (type !== 'open') {
    p.sheet('st_glass', pts, 0.04, B - 0.04);
  }
  const purl = type === 'arched' ? [-pr.rw / 4, 0, pr.rw / 4] : type === 'butterfly' ? [-pr.rw / 4, pr.rw / 4] : [-pr.rw / 6, pr.rw / 6];
  for (const x of purl) p.bar('st_steel', [x, pr.y(x) - 0.07, 0], [x, pr.y(x) - 0.07, B], 0.08, 0.1);
  for (const s of [-1, 1]) {           // edge gutters / fascia
    const x = s * pr.rw / 2, d = type === 'arched' ? 0.2 : 0.34;
    p.bar('st_finish', [x, pr.y(x) - d / 2 + 0.03, 0], [x, pr.y(x) - d / 2 + 0.03, B], 0.18, d);
  }
  if (type === 'butterfly') p.bar('st_finish', [0, pr.y(0) - 0.16, 0], [0, pr.y(0) - 0.16, B], 0.34, 0.3); // valley gutter/spine
  return p;
};

/** Columns at one bay line (1 for butterfly, 2 otherwise) incl. base plates. */
M.columns = ({ type, W, H, top }) => {
  const p = new Parts(), pr = canopyProfile(type, W, H);
  for (const x of pr.cols) {
    const yTop = type === 'butterfly' ? H - 0.95 : type === 'arched' ? pr.y(x) - 0.3 : pr.y(x) - 0.46;
    const r = type === 'butterfly' ? 0.17 : 0.12;
    p.cyl('st_steel', [x, top, 0], [x, yTop, 0], r, type === 'butterfly' ? 12 : 10, true);
    p.box('st_steel', x - r - 0.1, top, -r - 0.1, x + r + 0.1, top + 0.05, r + 0.1);
  }
  return p;
};

/** Linear LED luminaires under one bay (emissive only -> night hook can find them by material). */
M.led_bay = ({ type, W, H, B }) => {
  const p = new Parts(), pr = canopyProfile(type, W, H);
  const xs = type === 'butterfly' ? [-pr.rw * 0.27, pr.rw * 0.27] : W >= 5 ? [-W * 0.2, W * 0.2] : [0];
  const drop = type === 'arched' ? 0.36 : type === 'butterfly' ? 0.22 : 0.5;
  for (const x of xs) {
    const y = pr.y(x) - drop;
    p.box('st_steel', x - 0.07, y + 0.03, 0.4, x + 0.07, y + 0.07, B - 0.4, 'nx px'); // housing
    p.box('st_light', x - 0.05, y, 0.4, x + 0.05, y + 0.03, B - 0.4, 'py');
  }
  return p;
};

/** Bench (sitter faces +x), 1.8 m along z, steel frame + light slats. */
M.bench = () => {
  const p = new Parts();
  for (const z of [-0.72, 0.72]) {
    p.bar('st_steel', [0.2, 0, z], [0.2, 0.42, z], 0.05, 0.05);
    p.bar('st_steel', [-0.22, 0, z], [-0.3, 0.88, z], 0.05, 0.05);
    p.bar('st_steel', [-0.26, 0.42, z], [0.24, 0.42, z], 0.05, 0.04);
  }
  for (let k = 0; k < 4; k++) { const x = -0.2 + k * 0.11; p.box('st_finish', x, 0.44, -0.9, x + 0.09, 0.47, 0.9, ''); }
  for (const y of [0.6, 0.76]) p.bar('st_finish', [-0.27 + (0.6 - y) * 0.05, y, -0.9], [-0.27 + (0.6 - y) * 0.05, y, 0.9], 0.03, 0.1, true);
  return p;
};

/** Centre windbreak: glass pane in the x = 0 plane with a steel frame, 2.2 m along z. */
M.windbreak = () => {
  const p = new Parts(), h = 2.1, z = 1.1;
  p.quad('st_glass', [0, 0.08, -z], [0, 0.08, z], [0, h, z], [0, h, -z], [1, 0, 0]);
  for (const s of [-1, 1]) p.bar('st_steel', [0, 0, s * z], [0, h + 0.05, s * z], 0.07, 0.07, true);
  p.bar('st_steel', [0, h + 0.03, -z], [0, h + 0.03, z], 0.07, 0.06, false);
  return p;
};

/** Waste bin. */
M.bin = () => {
  const p = new Parts();
  p.cyl('st_steel', [0, 0, 0], [0, 0.82, 0], 0.21, 10, false);
  p.cyl('st_finish', [0, 0.82, 0], [0, 0.9, 0], 0.23, 10, true);
  return p;
};

/** Double-sided passenger information display hanging from the roof (panel centre at y = 0). */
M.info_display = ({ hang = 1.0 }) => {
  const p = new Parts();
  p.box('st_steel', -0.85, -0.22, -0.07, 0.85, 0.22, 0.07, '');
  for (const s of [-1, 1]) for (const y of [0.05, -0.07]) {
    const z = s * 0.072;
    p.quad('st_light', [-0.72, y, z], [0.72, y, z], [0.72, y + 0.06, z], [-0.72, y + 0.06, z], [0, 0, s]);
  }
  for (const x of [-0.6, 0.6]) p.bar('st_steel', [x, 0.22, 0], [x, 0.22 + hang, 0], 0.035, 0.035);
  return p;
};

/** Station name board (text is drawn by the app on the +-z faces), panel centre y = 0. */
M.name_sign = ({ W, hang = 0.6 }) => {
  const p = new Parts(), w = Math.min(3.8, W - 0.9) / 2;
  p.box('st_steel', -w, -0.3, -0.06, w, 0.3, 0.06, '');
  p.box('st_finish', -w - 0.03, -0.34, -0.07, w + 0.03, -0.3, 0.07, '');
  p.box('st_light', -w + 0.08, -0.29, -0.065, -w + 0.4, -0.27, 0.065, 'px nx'); // small logo light bar
  for (const x of [-w * 0.7, w * 0.7]) p.bar('st_steel', [x, 0.3, 0], [x, 0.3 + hang, 0], 0.04, 0.04);
  return p;
};

/** Turnstile cabinet (pass direction z) with glass flap to +x. */
M.turnstile = () => {
  const p = new Parts();
  p.box('st_finish', -0.13, 0, -0.65, 0.13, 1.0, 0.65);
  p.box('st_steel', -0.15, 1.0, -0.67, 0.15, 1.04, 0.67);
  p.quad('st_light', [-0.06, 1.045, -0.5], [0.06, 1.045, -0.5], [0.06, 1.045, -0.36], [-0.06, 1.045, -0.36], [0, 1, 0]);
  p.quad('st_glass', [0.13, 0.45, 0], [0.42, 0.45, 0], [0.42, 1.0, 0], [0.13, 1.0, 0], [0, 0, 1]);
  return p;
};

/** Ticket / card top-up machine, screen facing +x. */
M.ticket_machine = () => {
  const p = new Parts();
  p.box('st_finish', -0.25, 0, -0.42, 0.25, 1.85, 0.42);
  p.box('st_steel', -0.27, 0, -0.44, 0.27, 0.12, 0.44);
  p.quad('st_light', [0.252, 1.15, -0.28], [0.252, 1.15, 0.28], [0.252, 1.55, 0.28], [0.252, 1.55, -0.28], [1, 0, 0]);
  return p;
};

/** Glass balustrade panel 2 m along z in the x = 0 plane (edge fence for the unpaid zone). */
M.fence_panel = () => {
  const p = new Parts();
  p.quad('st_glass', [0, 0.06, -0.98], [0, 0.06, 0.98], [0, 1.05, 0.98], [0, 1.05, -0.98], [1, 0, 0]);
  p.bar('st_steel', [0, 1.08, -1], [0, 1.08, 1], 0.06, 0.05);
  p.bar('st_steel', [0, 0, -1], [0, 1.1, -1], 0.06, 0.06);
  return p;
};

// ---------------------------------------------------------------- footbridge modules (deck along x)

const BW = 3.2;   // bridge outer width (z)
const BH = 2.75;  // clear height to the top chord

/** Deck segment x 0..S: slab, box girders, top chords, barrel glazing roof, roof rib at x = 0. */
M.bridge_seg = ({ S }) => {
  const p = new Parts(), z = BW / 2;
  p.box('st_concrete', 0, -0.28, -z + 0.12, S, 0, z - 0.12, 'px nx');
  for (const s of [-1, 1]) {
    p.bar('st_steel', [0, -0.3, s * (z - 0.06)], [S, -0.3, s * (z - 0.06)], 0.22, 0.62);   // side box girder
    p.bar('st_steel', [0, BH, s * (z - 0.06)], [S, BH, s * (z - 0.06)], 0.14, 0.16);         // top chord
  }
  const roof = lin(-z - 0.1, z + 0.1, 6).map((u) => [u, BH + 0.1 + 0.45 * (1 - (u / (z + 0.1)) ** 2)]);
  p.sheet('st_glass', roof, 0.02, S - 0.02, 'x');
  const rib = roof.map(([u, y]) => v3(0, y - 0.07, u));
  for (let k = 0; k < rib.length - 1; k++) p.bar('st_steel', rib[k], rib[k + 1], 0.1, 0.12);
  return p;
};
/** One side (+z) of a deck segment x 0..S: vertical post at x = 0, diagonal, glazing, handrail. */
M.bridge_side = ({ S }) => {
  const p = new Parts(), z = BW / 2 - 0.06;
  p.bar('st_steel', [0, 0, z], [0, BH, z], 0.14, 0.14);
  p.bar('st_steel', [0, 0.05, z], [S, BH - 0.05, z], 0.1, 0.1);
  p.quad('st_glass', [0, 0.02, z - 0.08], [S, 0.02, z - 0.08], [S, BH - 0.08, z - 0.08], [0, BH - 0.08, z - 0.08], [0, 0, 1]);
  p.bar('st_steel', [0, 0.95, z - 0.18], [S, 0.95, z - 0.18], 0.05, 0.05);
  return p;
};
/** Closing frame (posts both sides + roof rib) and end glazing at a deck end, in the x = 0 plane. */
M.bridge_end = () => {
  const p = new Parts(), z = BW / 2 - 0.06;
  for (const s of [-1, 1]) p.bar('st_steel', [0, 0, s * z], [0, BH, s * z], 0.14, 0.14);
  const roof = lin(-z - 0.16, z + 0.16, 6).map((u) => v3(0, BH + 0.03 + 0.45 * (1 - (u / (z + 0.16)) ** 2), u));
  for (let k = 0; k < roof.length - 1; k++) p.bar('st_steel', roof[k], roof[k + 1], 0.1, 0.12);
  p.quad('st_glass', [0, 0.02, -z], [0, 0.02, z], [0, BH, z], [0, BH, -z], [1, 0, 0]);
  return p;
};
M.bridge_led = ({ S }) => {
  const p = new Parts();
  p.box('st_light', 0.2, BH + 0.02, -0.06, S - 0.2, BH + 0.06, 0.06, 'py');
  return p;
};

/** Stair flight descending from the origin (top walking surface) toward +z: `rise` m over `run` m,
 *  with a mid landing when rise > 3.4 m, glass balustrades, handrails and a glazed cover with LEDs. */
M.stair = ({ rise, run, width, cover = true }) => {
  const p = new Parts(), hw = width / 2, n = Math.max(2, Math.ceil(rise / 0.17)), landing = rise > 3.4 ? 1.6 : 0;
  const n1 = landing ? Math.floor(n / 2) : n, n2 = n - n1, riser = rise / n, going = (run - landing) / n;
  // walking line samples: z/y of each step nose
  const flights = [];
  let z = 0, y = 0;
  const flight = (count) => {
    const z0 = z, y0 = y;
    for (let k = 0; k < count; k++) {
      // tread (horizontal) then riser (vertical, facing -z toward the top)
      p.quad('st_concrete', [-hw, y, z], [hw, y, z], [hw, y, z + going], [-hw, y, z + going], [0, 1, 0]);
      p.quad('st_tactile', [-hw, y + 0.003, z + going - 0.05], [hw, y + 0.003, z + going - 0.05], [hw, y + 0.003, z + going], [-hw, y + 0.003, z + going], [0, 1, 0]);
      z += going;
      p.quad('st_concrete', [-hw, y, z], [hw, y, z], [hw, y - riser, z], [-hw, y - riser, z], [0, 0, 1]);
      y -= riser;
    }
    flights.push([z0, y0, z, y]);
  };
  flight(n1);
  if (landing) { p.box('st_concrete', -hw, y - 0.25, z, hw, y, z + landing, 'nx px'); z += landing; }
  if (n2) flight(n2);
  // soffit + side cheeks (closed concrete flight look), stringers, balustrades, handrails
  for (const [za, ya, zb, yb] of flights) {
    const t = 0.32;
    p.quad('st_concrete', [-hw, ya - t, za], [hw, ya - t, za], [hw, yb - t, zb], [-hw, yb - t, zb], [0, -1, 0]);
    for (const s of [-1, 1]) {
      const x = s * hw;
      p.quad('st_steel', [x, ya + 0.06, za], [x, yb + 0.06 + 0.05, zb], [x, yb - t, zb], [x, ya - t, za], [s, 0, 0]);
      p.quad('st_glass', [x - s * 0.04, ya + 0.08, za], [x - s * 0.04, yb + 0.08, zb], [x - s * 0.04, yb + 1.05, zb], [x - s * 0.04, ya + 1.05, za], [s, 0, 0]);
      p.bar('st_steel', [x - s * 0.05, ya + 1.06, za], [x - s * 0.05, yb + 1.06, zb], 0.05, 0.05);
    }
  }
  if (cover) {
    const ch = 2.55, segs = flights.map(([za, ya, zb, yb]) => [za, ya + ch, zb, yb + ch]);
    const pts = [[segs[0][0] - 0.4, segs[0][1]]];
    for (const [za, ya, zb, yb] of segs) { pts.push([za, ya], [zb, yb]); }
    pts.push([segs.at(-1)[2] + 0.6, segs.at(-1)[3]]);
    for (let k = 0; k < pts.length - 1; k++) {
      const [za, ya] = pts[k], [zb, yb] = pts[k + 1];
      if (zb - za < 1e-3) continue;
      p.quad('st_glass', [-hw - 0.25, ya, za], [hw + 0.25, ya, za], [hw + 0.25, yb, zb], [-hw - 0.25, yb, zb], [0, 1, 0]);
      for (const s of [-1, 1]) p.bar('st_steel', [s * (hw + 0.25), ya - 0.08, za], [s * (hw + 0.25), yb - 0.08, zb], 0.1, 0.16);
    }
    // posts at the landing and the foot (the top end hangs from the bridge)
    const posts = [];
    if (landing) posts.push([flights[0][2], flights[0][3]], [flights[0][2] + landing, flights[0][3]]);
    posts.push([flights.at(-1)[2] + 0.4, flights.at(-1)[3]]);
    for (const [pz, py] of posts) for (const s of [-1, 1]) p.bar('st_steel', [s * (hw + 0.25), -rise, pz], [s * (hw + 0.25), py + ch - 0.1, pz], 0.12, 0.12);
  }
  p.meta = { n, riser, going, landing, end: [z, y] };
  return p;
};
M.stair_led = ({ rise, run, width }) => {
  const p = new Parts(), landing = rise > 3.4 ? 1.6 : 0, ch = 2.55 - 0.12;
  const half = (run - landing) / 2, mid = rise / 2;
  const segs = landing ? [[0, 0, half, -mid], [half + landing, -mid, run, -rise]] : [[0, 0, run, -rise]];
  for (const [za, ya, zb, yb] of segs) p.bar('st_light', [0, ya + ch, za + 0.3], [0, yb + ch, zb - 0.3], 0.1, 0.04);
  return p;
};

/** Glass lift shaft, origin = bottom floor centre, doors on +z. h = travel height (bottom to top floor). */
M.lift = ({ h, w, d = 2.1 }) => {
  const p = new Parts(), x = w / 2, z = d / 2, H = h + 2.6;
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) p.bar('st_steel', [sx * x, 0, sz * z], [sx * x, H, sz * z], 0.12, 0.12);
  p.quad('st_glass', [-x, 0, -z], [x, 0, -z], [x, H, -z], [-x, H, -z], [0, 0, -1]);
  p.quad('st_glass', [-x, 0, z], [x, 0, z], [x, H, z], [-x, H, z], [0, 0, 1]);
  for (const s of [-1, 1]) p.quad('st_glass', [s * x, 0, -z], [s * x, 0, z], [s * x, H, z], [s * x, H, -z], [s, 0, 0]);
  p.box('st_finish', -x - 0.08, H, -z - 0.08, x + 0.08, H + 0.35, z + 0.08, '');
  for (const lvl of [0, h]) {
    p.box('st_finish', -x - 0.06, lvl - 0.05, -z - 0.06, x + 0.06, lvl + 0.12, z + 0.06, 'py ny');
    p.quad('st_finish', [-0.5, lvl + 0.12, z + 0.01], [0.5, lvl + 0.12, z + 0.01], [0.5, lvl + 2.15, z + 0.01], [-0.5, lvl + 2.15, z + 0.01], [0, 0, 1]);
  }
  p.box('st_light', -x + 0.1, H - 0.06, -z + 0.1, x - 0.1, H - 0.02, z - 0.1, 'py');
  return p;
};

/** Round steel pier from y = 0 to y = h with a cap plate. */
M.pier = ({ h, r = 0.3 }) => {
  const p = new Parts();
  p.cyl('st_steel', [0, 0, 0], [0, h, 0], r, 12, false);
  p.box('st_steel', -r - 0.15, h, -r - 0.15, r + 0.15, h + 0.12, r + 0.15, '');
  return p;
};
M.landing_slab = ({ w = 4.2, d = 4.8, t = 0.26 }) => {
  const p = new Parts();
  p.box('st_concrete', -w / 2, -t, -d / 2, w / 2, 0, d / 2);
  return p;
};

export const MODULE_BUILDERS = M;

// ---------------------------------------------------------------- station layout (instances)

export const DEFAULTS = {
  top: 0.44,          // StationModel.platformTop
  deckHeight: 6.7,    // StationBridgeLayout: maxRoad + 6.7 (walking surface above road)
  sidewalk: 0.15,
  bayTarget: { arched: 8.0, butterfly: 7.2, flat: 7.5, modular: 7.5, open: 7.5 },
};

/** Same placement rule as StationBridgeLayout (shift 0): bridge z, stair run, canopy start. */
export function accessLayout(P) {
  const top = P.top ?? DEFAULTS.top, D = P.deckHeight ?? DEFAULTS.deckHeight, L = P.length;
  const bridgeZ = P.bridgeZ ?? -Math.min(L * 0.28, L / 2 - 9);
  const stairW = Math.min(2.35, P.width - 1.5);
  const run = Math.max(14, (D - top) * 2.1);
  const stairBottom = bridgeZ + 1.6 + run;
  return { top, D, bridgeZ, stairW, run, stairBottom, turnstileZ: stairBottom + 2.0, canopyStart: stairBottom + 3.2 };
}

/**
 * Builds the module geometry set and the instance list for one station + footbridge.
 * P = {id, name, length, width, canopy, height, entrance (-1 = bridge toward -z like the app, +1 = mirrored),
 *      outerLeft, outerRight, deckHeight, top}
 */
export function buildStation(P) {
  const W = P.width, L = P.length, H = P.height, type = P.canopy;
  const A = accessLayout(P), { top, D } = A;
  const flip = P.entrance === 1 ? -1 : 1;
  const modules = new Map(), inst = [];
  const mod = (key, builder, args) => { if (!modules.has(key)) modules.set(key, M[builder](args).geometry(key)); return key; };
  // place: z is mirrored for entrance = +1; z-asymmetric parts also turn by pi.
  const place = (module, x, y, z, yaw = 0, zsym = false) =>
    inst.push({ module, x, y, z: z * flip, yaw: flip < 0 && !zsym ? yaw + Math.PI : yaw });

  // platform slab in ~4 m segments (bend-friendly, same spacing as StationModel.sampleSpacing)
  const segN = Math.max(1, Math.ceil(L / 4)), segB = L / segN;
  const seg = mod(`platform_seg_w${W}_b${segB.toFixed(2)}`, 'platform_seg', { W, B: segB, top });
  for (let k = 0; k < segN; k++) place(seg, 0, 0, -L / 2 + k * segB, 0, false);
  const cap = mod(`platform_cap_w${W}`, 'platform_cap', { W, top });
  place(cap, 0, 0, -L / 2, 0, false); place(cap, 0, 0, L / 2, Math.PI, false);

  // canopy bays
  const roofStart = A.canopyStart, roofEnd = L / 2 - 1.2;
  const bayN = Math.max(1, Math.round((roofEnd - roofStart) / DEFAULTS.bayTarget[type])), B = (roofEnd - roofStart) / bayN;
  const tag = `${type}_w${W}_h${H}`;
  const rib = mod(`rib_${tag}`, 'rib', { type, W, H });
  const cols = mod(`columns_${tag}`, 'columns', { type, W, H, top });
  const bay = mod(`roof_bay_${tag}_b${B.toFixed(2)}`, 'roof_bay', { type, W, H, B });
  const led = mod(`led_bay_${tag}_b${B.toFixed(2)}`, 'led_bay', { type, W, H, B });
  for (let k = 0; k <= bayN; k++) {
    const z = roofStart + k * B;
    place(rib, 0, 0, z, 0, true); place(cols, 0, 0, z, 0, true);
    if (k < bayN) { place(bay, 0, 0, z); place(led, 0, 0, z); }
  }
  const pr = canopyProfile(type, W, H);
  const underCentre = type === 'butterfly' ? H - 0.95 : type === 'arched' ? pr.y(0) - 0.3 : pr.y(0) - 0.46;

  // furniture in the paid zone: back-to-back bench pairs with a glass windbreak, bins, info displays
  const bench = mod('bench', 'bench', {}), wind = mod('windbreak', 'windbreak', {}), bin = mod('bin', 'bin', {});
  const benchX = 0.36, mid = (k) => roofStart + B * (k + 0.5);
  // benches + windbreak mid-bay on even bays (clear of the bay-line columns), bins mid-bay on odd bays
  for (let k = 0; k < bayN; k++) {
    if (k % 2 === 0) { place(bench, benchX, top, mid(k), 0, true); place(bench, -benchX, top, mid(k), Math.PI, true); place(wind, 0, top, mid(k), 0, true); }
    else place(bin, 0, top, mid(k), 0, true);
  }
  const dispY = Math.min(top + 2.55, underCentre - 0.45);
  const info = mod(`info_display_${tag}`, 'info_display', { hang: Math.max(0.15, underCentre - dispY - 0.22) });
  for (let k = 1; k < bayN; k += 4) place(info, 0, dispY, mid(k), 0, true);
  const signY = Math.min(top + 2.65, underCentre - 0.4);
  const sign = mod(`name_sign_${tag}`, 'name_sign', { W, hang: Math.max(0.15, underCentre - signY - 0.3) });
  place(sign, 0, signY, roofStart + 0.6, 0, true); place(sign, 0, signY, roofEnd - 0.6, 0, true);

  // gate line + unpaid-zone fences (z < turnstileZ) and end fences
  const gate = mod('turnstile', 'turnstile', {}), fence = mod('fence_panel', 'fence_panel', {});
  const usable = W - 0.5, gates = Math.max(2, Math.floor(usable / 0.9) + 1);
  for (let k = 0; k < gates; k++) place(gate, -((gates - 1) * 0.9) / 2 + k * 0.9, top, A.turnstileZ, 0, true);
  for (let z = -L / 2 + 1.1; z < A.turnstileZ - 0.9; z += 2.0) for (const s of [-1, 1]) place(fence, s * (W / 2 - 0.15), top, z, 0, true);
  for (let x = -W / 2 + 1.1; x < W / 2 - 0.5; x += 2.0) {
    place(fence, x, top, -L / 2 + 0.15, Math.PI / 2, true);
    place(fence, x, top, L / 2 - 0.15, Math.PI / 2, true);
  }
  if (W / 2 - A.stairW / 2 > 1.1) place(mod('ticket_machine', 'ticket_machine', {}), -(W / 2 - 0.5), top, A.stairBottom - 1.0, 0, true);

  // ---------------- footbridge
  const zb = A.bridgeZ, oL = P.outerLeft, oR = P.outerRight;
  const x0 = -oL - 1.6, x1 = oR + 1.6, span = x1 - x0, bN = Math.max(1, Math.ceil(span / 3.2)), S = span / bN;
  const bseg = mod(`bridge_seg_s${S.toFixed(2)}`, 'bridge_seg', { S });
  const bside = mod(`bridge_side_s${S.toFixed(2)}`, 'bridge_side', { S });
  const bled = mod(`bridge_led_s${S.toFixed(2)}`, 'bridge_led', { S });
  const bend = mod('bridge_end', 'bridge_end', {});
  // openings: stairs leave the +z side (toward the platform stair direction), lifts the -z side
  const opensPos = [[0, A.stairW / 2 + 0.3], [-oL, 1.8], [oR, 1.8]];
  const opensNeg = [[0, 1.2], [-oL, 1.4], [oR, 1.4]];
  const blocked = (xa, xb, list) => list.some(([c, h]) => xa < c + h && xb > c - h);
  // In the bridge's own frame +z is the stair side; with flip the whole access turns, so the stair side follows.
  const sidePos = flip > 0 ? 0 : Math.PI, sideNeg = flip > 0 ? Math.PI : 0;
  for (let k = 0; k < bN; k++) {
    const xa = x0 + k * S, xb = xa + S;
    place(bseg, xa, D, zb, 0, true); place(bled, xa, D, zb, 0, true);
    if (!blocked(xa, xb, opensPos)) inst.push({ module: bside, x: sidePos ? xb : xa, y: D, z: zb * flip, yaw: sidePos });
    if (!blocked(xa, xb, opensNeg)) inst.push({ module: bside, x: sideNeg ? xb : xa, y: D, z: zb * flip, yaw: sideNeg });
  }
  place(bend, x0, D, zb, 0, true); place(bend, x1, D, zb, 0, true);

  // platform stair + lift + piers
  const pst = mod(`stair_platform_r${(D - top).toFixed(2)}_w${A.stairW}`, 'stair', { rise: D - top, run: A.run, width: A.stairW });
  const pled = mod(`stair_led_platform_r${(D - top).toFixed(2)}`, 'stair_led', { rise: D - top, run: A.run, width: A.stairW });
  place(pst, 0, D, zb + 1.6); place(pled, 0, D, zb + 1.6);
  const plift = mod(`lift_platform_h${(D - top).toFixed(2)}`, 'lift', { h: D - top, w: 1.7 });
  place(plift, 0, top, zb - 2.6);
  const ppier = mod(`pier_platform_h${(D - 0.6 - top).toFixed(2)}`, 'pier', { h: D - 0.6 - top, r: 0.16 });
  for (const x of [-A.stairW / 2 - 0.25, A.stairW / 2 + 0.25]) place(ppier, x, top, zb, 0, true);

  // sidewalk towers (stair + lift + pier + bottom landing) at x = -oL and x = +oR
  const sw = DEFAULTS.sidewalk, riseO = D - sw, runO = Math.max(14, riseO * 2.1);
  const ost = mod(`stair_outer_r${riseO.toFixed(2)}`, 'stair', { rise: riseO, run: runO, width: 3.0 });
  const oled = mod(`stair_led_outer_r${riseO.toFixed(2)}`, 'stair_led', { rise: riseO, run: runO, width: 3.0 });
  const olift = mod(`lift_outer_h${riseO.toFixed(2)}`, 'lift', { h: riseO, w: 2.2 });
  const opier = mod(`pier_outer_h${(D - 0.6).toFixed(2)}`, 'pier', { h: D - 0.6, r: 0.32 });
  const slab = mod('landing_slab', 'landing_slab', {});
  for (const x of [-oL, oR]) {
    place(ost, x, D, zb + 1.6); place(oled, x, D, zb + 1.6);
    place(olift, x, sw, zb - 2.6);
    place(opier, x, 0, zb, 0, true);
    place(slab, x, sw, zb + 1.6 + runO + 2.0, 0, true);
  }

  const meta = { ...P, ...A, roofStart, roofEnd, bayN, bayLength: B, bridgeSegments: bN, bridgeSegLength: S, span, flip };
  return { modules, instances: inst, meta };
}

// ---------------------------------------------------------------- LOD1 (far) — one merged mesh

export function buildStationLOD1(P) {
  const W = P.width, L = P.length, H = P.height, type = P.canopy, A = accessLayout(P), { top, D } = A;
  const flip = P.entrance === 1 ? -1 : 1, Z = (z) => z * flip;
  const p = new Parts(), zr = (a, b) => [Math.min(Z(a), Z(b)), Math.max(Z(a), Z(b))];
  p.box('st_concrete', -W / 2, 0, -L / 2, W / 2, top, L / 2);
  for (const s of [-1, 1]) p.quad('st_tactile', [s * (W / 2 - 0.6), top + 0.01, -L / 2], [s * (W / 2 - 0.12), top + 0.01, -L / 2], [s * (W / 2 - 0.12), top + 0.01, L / 2], [s * (W / 2 - 0.6), top + 0.01, L / 2], [0, 1, 0]);
  const pr = canopyProfile(type, W, H), [ra, rb] = zr(A.canopyStart, L / 2 - 1.2);
  if (type !== 'open') p.sheet('st_glass', profilePts(pr, type === 'flat' || type === 'modular' ? 1 : 4), ra, rb);
  for (const s of [-1, 1]) p.bar('st_finish', [s * pr.rw / 2, pr.y(s * pr.rw / 2) - 0.1, ra], [s * pr.rw / 2, pr.y(s * pr.rw / 2) - 0.1, rb], 0.18, 0.25);
  p.box('st_light', -0.08, pr.y(0) - 0.5, ra + 0.5, 0.08, pr.y(0) - 0.45, rb - 0.5, 'py');
  const nb = Math.max(1, Math.round((rb - ra) / 16));
  for (let k = 0; k <= nb; k++) for (const x of pr.cols) { const z = ra + ((rb - ra) * k) / nb; p.box('st_steel', x - 0.12, top, z - 0.12, x + 0.12, pr.y(x) - 0.3, z + 0.12); }
  // bridge
  const zb = Z(A.bridgeZ), x0 = -P.outerLeft - 1.6, x1 = P.outerRight + 1.6;
  p.box('st_steel', x0, D - 0.6, zb - 1.6, x1, D, zb + 1.6);
  p.box('st_glass', x0, D, zb - 1.55, x1, D + 2.75, zb + 1.55, 'ny');
  p.box('st_finish', x0, D + 2.75, zb - 1.7, x1, D + 3.05, zb + 1.7, 'ny');
  const stair = (x, w, y0, y1, run) => {
    const za = Z(A.bridgeZ + 1.6), zbb = Z(A.bridgeZ + 1.6 + run), hw = w / 2;
    p.quad('st_concrete', [x - hw, y0, za], [x + hw, y0, za], [x + hw, y1, zbb], [x - hw, y1, zbb], [0, 1, 0]);
    for (const s of [-1, 1]) p.quad('st_steel', [x + s * hw, y0, za], [x + s * hw, y1, zbb], [x + s * hw, y1 - 0.4, zbb], [x + s * hw, y0 - 0.4, za], [s, 0, 0]);
    p.quad('st_glass', [x - hw - 0.2, y0 + 2.5, za], [x + hw + 0.2, y0 + 2.5, za], [x + hw + 0.2, y1 + 2.5, zbb], [x - hw - 0.2, y1 + 2.5, zbb], [0, 1, 0]);
  };
  stair(0, A.stairW, D, top, A.run);
  const runO = Math.max(14, (D - 0.15) * 2.1);
  for (const x of [-P.outerLeft, P.outerRight]) {
    stair(x, 3.0, D, 0.15, runO);
    const lz = Z(A.bridgeZ - 2.6); p.box('st_glass', x - 1.1, 0.15, lz - 1.05, x + 1.1, D + 2.6, lz + 1.05, 'ny');
    p.box('st_steel', x - 0.3, 0, zb - 0.3, x + 0.3, D - 0.6, zb + 0.3, 'ny');
  }
  const lz = Z(A.bridgeZ - 2.6); p.box('st_glass', -0.85, top, lz - 1.05, 0.85, D + 2.6, lz + 1.05, 'ny');
  return p.geometry(`lod1_${P.id}`);
}

// ---------------------------------------------------------------- three.js scene objects

export function makeThreeMaterials(night = false) {
  const out = {};
  for (const [name, d] of Object.entries(MATERIALS)) {
    const m = new THREE.MeshStandardMaterial({
      name, color: d.color, roughness: d.roughness, metalness: d.metalness,
      transparent: !!d.transparent, opacity: d.opacity ?? 1, side: d.doubleSided ? THREE.DoubleSide : THREE.FrontSide,
      depthWrite: !d.transparent,
    });
    if (d.emissive) { m.emissive = new THREE.Color(d.emissive); m.emissiveIntensity = night ? d.emissiveNight : d.emissiveDay; }
    out[name] = m;
  }
  return out;
}

/** Group of meshes for a built station: modules share geometry; instance nodes are named inst_<module>_<i>. */
export function stationObject(built, mats, lod1Geometry) {
  const root = new THREE.Group(); root.name = `station_${built.meta.id}`;
  const lod0 = new THREE.Group(); lod0.name = 'lod0'; root.add(lod0);
  built.instances.forEach((it, i) => {
    const g = built.modules.get(it.module);
    const mesh = new THREE.Mesh(g, g.userData.materials.map((n) => mats[n]));
    mesh.name = `inst_${it.module}_${i}`;
    mesh.position.set(it.x, it.y, it.z); mesh.rotation.y = it.yaw;
    lod0.add(mesh);
  });
  if (lod1Geometry) {
    const m = new THREE.Mesh(lod1Geometry, lod1Geometry.userData.materials.map((n) => mats[n]));
    m.name = 'lod1'; root.add(m);
  }
  return root;
}

/** Triangle / material statistics of a built station (instances counted per placement). */
export function stats(built, lod1Geometry) {
  const mats = new Set(); let tris = 0; const perModule = {};
  for (const it of built.instances) {
    const g = built.modules.get(it.module), t = g.index.count / 3;
    tris += t; g.userData.materials.forEach((m) => mats.add(m));
    const base = it.module.replace(/_(w|b|h|s|r)[\d.]+.*$/, '');
    perModule[base] = perModule[base] ?? { instances: 0, trisEach: t, tris: 0 };
    perModule[base].instances++; perModule[base].tris += t;
  }
  const unique = [...built.modules.values()].reduce((s, g) => s + g.index.count / 3, 0);
  return { lod0Triangles: tris, lod0UniqueTriangles: unique, modules: built.modules.size, instances: built.instances.length, materials: [...mats], lod1Triangles: lod1Geometry ? lod1Geometry.index.count / 3 : null, lod1Materials: lod1Geometry?.userData.materials, perModule };
}
