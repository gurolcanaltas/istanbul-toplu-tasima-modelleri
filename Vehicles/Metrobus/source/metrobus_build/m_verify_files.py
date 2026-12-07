#!/usr/bin/env python3
"""Reads export/app/iett_metrobus_*.iettmesh: counts, materials, bounds, stored normals vs face winding, rim direction."""
import glob, os, struct, sys
W = sys.argv[1]
tot = {}
for p in sorted(glob.glob(W + '/export/app/iett_metrobus_*.iettmesh')):
    d = open(p, 'rb').read(); vc, ec = struct.unpack('<II', d[8:16])
    els = []; off = 16 + ec * 36; vo = off; cur = vo + vc * 32
    V = [struct.unpack_from('<8f', d, vo + i * 32) for i in range(vc)]
    mn = [min(v[k] for v in V) for k in range(3)]; mx = [max(v[k] for v in V) for k in range(3)]
    bad = n = 0; rim = 0.0
    for i in range(ec):
        name = d[16 + i * 36:48 + i * 36].split(b'\0')[0].decode(); t = struct.unpack('<I', d[48 + i * 36:52 + i * 36])[0]
        els.append((name, t))
        for k in range(t):
            a, b, c = struct.unpack_from('<3I', d, cur + k * 12)
            A, B, C = V[a], V[b], V[c]
            ux, uy, uz = B[0]-A[0], B[1]-A[1], B[2]-A[2]; wx, wy, wz = C[0]-A[0], C[1]-A[1], C[2]-A[2]
            nx, ny, nz = uy*wz-uz*wy, uz*wx-ux*wz, ux*wy-uy*wx
            dot = nx*(A[3]+B[3]+C[3]) + ny*(A[4]+B[4]+C[4]) + nz*(A[5]+B[5]+C[5])
            n += 1; bad += dot < 0
            if name == 'Aluminium': rim += nx * ((A[0]+B[0]+C[0]) / 3)
        cur += t * 12
    assert cur == len(d), p
    b = os.path.basename(p)[14:-9]
    print('%-18s tris %6d verts %6d stored-normal-vs-winding bad %d/%d x[%.3f %.3f] y[%.3f %.3f] z[%.3f %.3f] %s %s' % (b, sum(t for _, t in els), vc, bad, n, mn[0], mx[0], mn[1], mx[1], mn[2], mx[2], els, ('rim ' + ('out' if rim > 0 else 'IN')) if 'wheel' in b else ''))
    tot[b] = sum(t for _, t in els)
print('LOD0 per bus', tot['front_lod0'] + tot['rear_lod0'] + tot['bellows_lod0'] + 3 * tot['wheel_left_lod0'] + 3 * tot['wheel_right_lod0'])
print('LOD1', tot['front_lod1'] + tot['rear_lod1'] + tot['bellows_lod1'], 'LOD2', tot['front_lod2'] + tot['rear_lod2'])
