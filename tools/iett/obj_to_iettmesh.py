#!/usr/bin/env python3
"""export/app OBJ -> compact binary mesh for the demo app. Stdlib only, no bpy.

    python3 -I ../../../tools/iett/obj_to_iettmesh.py export/app <output dir>

Layout (little endian), read by IETTMeshFile in the app:
  magic "IETM", u32 version=1, u32 vertex count, u32 element count
  element count x { u8[32] material name, zero padded; u32 triangle count }
  vertex count x { f32 px py pz nx ny nz u v }   stride 32, V flipped to SceneKit's top-left origin
  element indices, u32 each, in element order
Faces stay grouped by material, as optimize_for_app.py grouped them. No geometry is changed.
"""
import os, struct, sys

def convert(path, out):
    v, vt, vn, order, faces = [], [], [], [], {}
    current = None
    for line in open(path, encoding='utf-8', errors='replace'):
        tag, _, rest = line.strip().partition(' ')
        if tag == 'v': v.append(tuple(map(float, rest.split()[:3])))
        elif tag == 'vt': vt.append(tuple(map(float, rest.split()[:2])))
        elif tag == 'vn': vn.append(tuple(map(float, rest.split()[:3])))
        elif tag == 'usemtl':
            current = rest.strip()
            if current not in faces:
                faces[current] = []; order.append(current)
        elif tag == 'f':
            corners = []
            for c in rest.split():
                p = c.split('/')
                corners.append((int(p[0]) - 1, int(p[1]) - 1 if len(p) > 1 and p[1] else -1, int(p[2]) - 1 if len(p) > 2 and p[2] else -1))
            for i in range(1, len(corners) - 1):
                faces[current].append((corners[0], corners[i], corners[i + 1]))
    remap, verts = {}, []
    idx = {m: [] for m in order}
    for m in order:
        for tri in faces[m]:
            for c in tri:
                if c not in remap:
                    remap[c] = len(verts)
                    u = vt[c[1]] if c[1] >= 0 else (0.0, 0.0)
                    n = vn[c[2]] if c[2] >= 0 else (0.0, 1.0, 0.0)
                    verts.append(v[c[0]] + n + (u[0], 1.0 - u[1]))
                idx[m].append(remap[c])
    with open(out, 'wb') as f:
        f.write(b'IETM' + struct.pack('<III', 1, len(verts), len(order)))
        for m in order:
            f.write(m.encode()[:32].ljust(32, b'\0') + struct.pack('<I', len(idx[m]) // 3))
        for x in verts:
            f.write(struct.pack('<8f', *x))
        for m in order:
            f.write(struct.pack('<%dI' % len(idx[m]), *idx[m]))
    return len(verts), {m: len(idx[m]) // 3 for m in order}

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
for name in sorted(os.listdir(src)):
    if name.endswith('.obj'):
        out = os.path.join(dst, name[:-4] + '.iettmesh')
        n, tris = convert(os.path.join(src, name), out)
        print(name, 'verts', n, 'tris', sum(tris.values()), tris, 'bytes', os.path.getsize(out))
