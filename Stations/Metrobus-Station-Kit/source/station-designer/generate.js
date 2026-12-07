// node generate.js [--out DIR]  ->  GLB module kit + per-station LOD0/LOD1 GLBs + layout JSON + stats
import fs from 'node:fs';
import path from 'node:path';
import * as THREE from 'three';
import { buildStation, buildStationLOD1, stationObject, makeThreeMaterials, stats, MODULE_BUILDERS as M, canopyProfile } from './src/kit.js';
import { encodeGLB } from './src/glb.js';

import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const repo = here;
const outArg = process.argv.indexOf('--out');
const OUT = outArg > 0 ? path.resolve(process.argv[outArg + 1]) : path.join(here, 'out');
fs.mkdirSync(OUT, { recursive: true });
const cfg = JSON.parse(fs.readFileSync(path.join(here, 'stations.json'), 'utf8'));
const mats = makeThreeMaterials(false);
const report = { generatedAt: new Date().toISOString(), out: path.relative(repo, OUT), stations: {}, kit: {} };
const write = (name, root) => { const b = encodeGLB(root); fs.writeFileSync(path.join(OUT, name), b); return b.byteLength; };
const r2 = (v) => Math.round(v * 1000) / 1000;

// ---- per-station exports
for (const P of cfg.stations) {
  const built = buildStation(P), lod1 = buildStationLOD1(P), st = stats(built, lod1);
  const root = stationObject(built, mats); root.name = `station_${P.slug}_lod0`;
  root.userData = { stationID: P.id, frame: 'x right, y up (road = 0), z back along route; StationModel local frame' };
  const lod1Root = new THREE.Group(); lod1Root.name = `station_${P.slug}_lod1`;
  lod1Root.add(new THREE.Mesh(lod1, lod1.userData.materials.map((n) => mats[n]))); lod1Root.children[0].name = 'lod1';
  const s0 = write(`station_${P.slug}_lod0.glb`, root), s1 = write(`station_${P.slug}_lod1.glb`, lod1Root);
  fs.writeFileSync(path.join(OUT, `station_${P.slug}_layout.json`), JSON.stringify({
    stationID: P.id, name: P.name, meta: Object.fromEntries(Object.entries(built.meta).map(([k, v]) => [k, typeof v === 'number' ? r2(v) : v])),
    modules: [...built.modules.keys()],
    instances: built.instances.map((i) => ({ m: i.module, p: [r2(i.x), r2(i.y), r2(i.z)], yaw: r2(i.yaw) })),
  }, null, 1));
  report.stations[P.slug] = { ...st, bytesLOD0: s0, bytesLOD1: s1, meta: { length: P.length, width: P.width, canopy: P.canopy, bays: built.meta.bayN, bayLength: r2(built.meta.bayLength), roofStart: r2(built.meta.roofStart), bridgeZ: r2(built.meta.bridgeZ), span: r2(built.meta.span) } };
  console.log(`${P.slug.padEnd(12)} LOD0 ${st.lod0Triangles} tris (${st.instances} instances of ${st.modules} modules, unique ${st.lod0UniqueTriangles}), mats ${st.materials.length} | LOD1 ${st.lod1Triangles} tris`);
}

// ---- generic module kit: every module at identity transform, named kit_<module>
const kit = new THREE.Group(); kit.name = 'metrobus_station_kit_v2';
const G = cfg.generic, add = (name, builder, args) => {
  const g = M[builder](args).geometry(name);
  const m = new THREE.Mesh(g, g.userData.materials.map((n) => mats[n])); m.name = `kit_${name}`;
  m.userData = { builder, args: JSON.stringify(args) };
  kit.add(m); report.kit[name] = { tris: g.index.count / 3, materials: g.userData.materials };
};
const top = 0.44, D = G.deckHeight;
add('platform_seg_4m', 'platform_seg', { W: G.width, B: 4, top });
add('platform_cap', 'platform_cap', { W: G.width, top });
for (const [type, W, H] of [['arched', 7.2, 4.7], ['butterfly', 5.8, 4.2], ['flat', 5.8, 4.2], ['modular', 5.8, 4.2]]) {
  add(`rib_${type}`, 'rib', { type, W, H }); add(`columns_${type}`, 'columns', { type, W, H, top });
  add(`roof_bay_${type}_8m`, 'roof_bay', { type, W, H, B: 8 }); add(`led_bay_${type}_8m`, 'led_bay', { type, W, H, B: 8 });
}
for (const n of ['bench', 'windbreak', 'bin', 'turnstile', 'ticket_machine', 'fence_panel', 'bridge_end', 'landing_slab']) add(n, n, {});
add('info_display', 'info_display', { hang: 0.5 }); add('name_sign', 'name_sign', { W: G.width, hang: 0.5 });
add('bridge_seg_3m', 'bridge_seg', { S: 3 }); add('bridge_side_3m', 'bridge_side', { S: 3 }); add('bridge_led_3m', 'bridge_led', { S: 3 });
add('stair_platform_6.7', 'stair', { rise: D - top, run: Math.max(14, (D - top) * 2.1), width: 2.35 });
add('stair_outer_6.7', 'stair', { rise: D - 0.15, run: Math.max(14, (D - 0.15) * 2.1), width: 3.0 });
add('stair_led_6.7', 'stair_led', { rise: D - top, run: Math.max(14, (D - top) * 2.1), width: 2.35 });
add('lift_platform_6.7', 'lift', { h: D - top, w: 1.7 }); add('lift_outer_6.7', 'lift', { h: D - 0.15, w: 2.2 });
add('pier_platform', 'pier', { h: D - 0.6 - top, r: 0.16 }); add('pier_outer', 'pier', { h: D - 0.6, r: 0.32 });
report.kit._bytes = write('metrobus_station_kit_v2.glb', kit);
// a generic full station too (modular canopy, defaults)
{
  const built = buildStation(G), lod1 = buildStationLOD1(G), st = stats(built, lod1);
  const root = stationObject(built, mats); root.name = 'station_generic_lod0'; write('station_generic_lod0.glb', root);
  report.stations.generic = { ...st };
  console.log(`generic      LOD0 ${st.lod0Triangles} tris, LOD1 ${st.lod1Triangles}`);
}
fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 1));
console.log('kit modules:', Object.keys(report.kit).length - 1, 'bytes', report.kit._bytes, '->', OUT);
