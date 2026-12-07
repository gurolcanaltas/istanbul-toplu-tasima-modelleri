#!/usr/bin/env python3
"""Re-parses exported stop OBJ/MTL: extents, tris, usemtl vs newmtl, texture files, UV range, name plate quad. Run with python3."""
import os, sys
W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for fn in ('iett_stop_lod0.obj', 'iett_stop_lod1.obj'):
    p = os.path.join(W, 'export', fn)
    v = []; vt = []; tris = 0; bad = 0; used = {}; cur = None; o = None; ploop = {}
    mtllib = None
    for line in open(p, encoding='utf-8'):
        t = line.split()
        if not t: continue
        if t[0] == 'v': v.append(tuple(map(float, t[1:4])))
        elif t[0] == 'vt': vt.append(tuple(map(float, t[1:3])))
        elif t[0] == 'o': o = t[1]
        elif t[0] == 'mtllib': mtllib = t[1]
        elif t[0] == 'usemtl': cur = t[1]; used.setdefault(cur, 0)
        elif t[0] == 'f':
            if len(t) != 4: bad += 1
            tris += 1; used[cur] = used.get(cur, 0) + 1
            if o == 'Stop_NamePlate_Text':
                ploop.setdefault('uv', set()).update(vt[int(c.split('/')[1]) - 1] for c in t[1:])
                ploop.setdefault('xyz', set()).update(v[int(c.split('/')[0]) - 1] for c in t[1:])
    lo = [min(a[i] for a in v) for i in range(3)]; hi = [max(a[i] for a in v) for i in range(3)]
    uvo = sum(1 for a in vt if not (-1e-6 <= a[0] <= 1 + 1e-6 and -1e-6 <= a[1] <= 1 + 1e-6))
    print(fn, 'verts', len(v), 'tris', tris, 'non-tri faces', bad)
    print('  extents X %.3f..%.3f  Y %.3f..%.3f  Z %.3f..%.3f' % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    print('  uv outside 0..1:', uvo, ' mtllib', mtllib)
    mtl = os.path.join(W, 'export', mtllib)
    names = []; tex = set(); block = {}
    for line in open(mtl, encoding='utf-8'):
        t = line.split()
        if not t: continue
        if t[0] == 'newmtl': names.append(t[1]); block[t[1]] = {}
        elif names:
            block[names[-1]][t[0]] = ' '.join(t[1:])
            if t[0].startswith('map_'): tex.add(' '.join(t[1:]))
    print('  usemtl', used)
    print('  all usemtl defined:', set(used) <= set(names), ' newmtl count', len(names))
    for m in names:
        b = block[m]
        print('   ', m, {k: b[k] for k in ('Kd', 'Ke', 'd', 'Pr', 'Pm', 'map_Kd', 'map_Ke', 'map_d') if k in b})
    for tx in sorted(tex):
        print('  texture', tx, 'exists:', os.path.exists(os.path.normpath(os.path.join(W, 'export', tx))))
    if ploop:
        print('  name plate uv', sorted(ploop['uv']))
        print('  name plate xyz', sorted(ploop['xyz']))
