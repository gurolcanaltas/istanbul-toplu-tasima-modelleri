// Minimal GLB 2.0 writer for untextured kit meshes (no DOM needed, unlike GLTFExporter).
// - one glTF mesh per BufferGeometry (shared by every node that uses it = real instancing in glTF)
// - one primitive per geometry group, material names from geometry.userData.materials
// - st_light gets KHR_materials_emissive_strength, st_glass alphaMode BLEND + doubleSided
import { MATERIALS } from './kit.js';

export function encodeGLB(root, { night = false } = {}) {
  const json = { asset: { version: '2.0', generator: 'open source station designer' }, scene: 0, scenes: [{ nodes: [] }],
    nodes: [], meshes: [], materials: [], accessors: [], bufferViews: [], buffers: [] };
  const chunks = []; let byteLength = 0;
  const matIndex = new Map(), meshIndex = new Map();
  let usesEmissive = false;

  const pushView = (typed, target) => {
    const pad = (4 - (byteLength % 4)) % 4; if (pad) { chunks.push(new Uint8Array(pad)); byteLength += pad; }
    const bytes = new Uint8Array(typed.buffer, typed.byteOffset, typed.byteLength);
    chunks.push(bytes);
    json.bufferViews.push({ buffer: 0, byteOffset: byteLength, byteLength: bytes.byteLength, ...(target ? { target } : {}) });
    byteLength += bytes.byteLength;
    return json.bufferViews.length - 1;
  };
  const material = (name) => {
    if (matIndex.has(name)) return matIndex.get(name);
    const d = MATERIALS[name], c = hex(d.color);
    const m = { name, pbrMetallicRoughness: { baseColorFactor: [...c, d.opacity ?? 1], metallicFactor: d.metalness, roughnessFactor: d.roughness } };
    if (d.transparent) m.alphaMode = 'BLEND';
    if (d.doubleSided) m.doubleSided = true;
    if (d.emissive) {
      m.emissiveFactor = hex(d.emissive);
      const k = night ? d.emissiveNight : d.emissiveDay;
      if (k !== 1) { m.extensions = { KHR_materials_emissive_strength: { emissiveStrength: k } }; usesEmissive = true; }
    }
    json.materials.push(m); matIndex.set(name, json.materials.length - 1);
    return json.materials.length - 1;
  };
  const mesh = (g) => {
    if (meshIndex.has(g.uuid)) return meshIndex.get(g.uuid);
    const pos = g.attributes.position.array, nrm = g.attributes.normal.array;
    const min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity];
    for (let i = 0; i < pos.length; i += 3) for (let k = 0; k < 3; k++) { min[k] = Math.min(min[k], pos[i + k]); max[k] = Math.max(max[k], pos[i + k]); }
    const count = pos.length / 3;
    json.accessors.push({ bufferView: pushView(new Float32Array(pos), 34962), componentType: 5126, count, type: 'VEC3', min, max });
    const pa = json.accessors.length - 1;
    json.accessors.push({ bufferView: pushView(new Float32Array(nrm), 34962), componentType: 5126, count, type: 'VEC3' });
    const na = json.accessors.length - 1;
    const idx = g.index.array, big = count > 65535;
    const primitives = g.groups.map((grp) => {
      const slice = big ? new Uint32Array(idx.slice(grp.start, grp.start + grp.count)) : new Uint16Array(idx.slice(grp.start, grp.start + grp.count));
      json.accessors.push({ bufferView: pushView(slice, 34963), componentType: big ? 5125 : 5123, count: slice.length, type: 'SCALAR' });
      return { attributes: { POSITION: pa, NORMAL: na }, indices: json.accessors.length - 1, material: material(g.userData.materials[grp.materialIndex]), mode: 4 };
    });
    json.meshes.push({ name: g.userData.name ?? g.name, primitives });
    meshIndex.set(g.uuid, json.meshes.length - 1);
    return json.meshes.length - 1;
  };
  const node = (o) => {
    const n = { name: o.name || undefined };
    if (o.position.lengthSq() > 0) n.translation = o.position.toArray();
    if (o.quaternion.w < 0.9999999) n.rotation = o.quaternion.toArray();
    if (Math.abs(o.scale.x - 1) + Math.abs(o.scale.y - 1) + Math.abs(o.scale.z - 1) > 1e-9) n.scale = o.scale.toArray();
    if (o.isMesh) n.mesh = mesh(o.geometry);
    if (o.userData && Object.keys(o.userData).length) n.extras = o.userData;
    json.nodes.push(n); const i = json.nodes.length - 1;
    const kids = o.children.filter((c) => c.visible !== false || c.userData.export).map(node);
    if (kids.length) n.children = kids;
    return i;
  };
  json.scenes[0].nodes.push(node(root));
  if (usesEmissive) json.extensionsUsed = ['KHR_materials_emissive_strength'];
  json.buffers.push({ byteLength });

  const bin = new Uint8Array(byteLength + ((4 - (byteLength % 4)) % 4));
  let o = 0; for (const c of chunks) { bin.set(c, o); o += c.byteLength; }
  let text = JSON.stringify(json); while (text.length % 4) text += ' ';
  const jsonBytes = new TextEncoder().encode(text);
  const total = 12 + 8 + jsonBytes.length + 8 + bin.length;
  const out = new Uint8Array(total), dv = new DataView(out.buffer);
  dv.setUint32(0, 0x46546C67, true); dv.setUint32(4, 2, true); dv.setUint32(8, total, true);
  dv.setUint32(12, jsonBytes.length, true); dv.setUint32(16, 0x4E4F534A, true); out.set(jsonBytes, 20);
  const b = 20 + jsonBytes.length;
  dv.setUint32(b, bin.length, true); dv.setUint32(b + 4, 0x004E4942, true); out.set(bin, b + 8);
  return out;
}

function hex(h) {
  // glTF factors are linear
  const s = [(h >> 16) & 255, (h >> 8) & 255, h & 255].map((v) => v / 255);
  return s.map((c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
}
