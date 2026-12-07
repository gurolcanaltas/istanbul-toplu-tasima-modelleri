#!/usr/bin/env python3
"""export/zincirlikuyu_raw -> export/zincirlikuyu_obj + export/app/zincirlikuyu_lod*.iettmesh, atlas. Same steps as optimize_for_app.py: one group per material,
zero-area triangles and unused vertices dropped, texture paths reduced to file names. Face order inside a material is kept (road draw order). Usage: python3 -I z_optimize.py <W>"""
import os, shutil, subprocess, sys
W = sys.argv[1]; SRC = W + '/export/zincirlikuyu_raw'; OBJ = W + '/export/zincirlikuyu_obj'; APP = W + '/export/app'
os.makedirs(OBJ, exist_ok=True)
ORDER = ['ZK_Asphalt', 'ZK_LaneMark', 'ZK_Concrete', 'ZK_Steel', 'ZK_Green', 'ZK_Lamp', 'ZK_Sign', 'ZK_Glass']
MTL = {'ZK_Asphalt': 'Kd 1 1 1\nd 0.82\nKe 0 0 0\nmap_Kd asphalt_03_diff_2k.jpg', 'ZK_Glass': 'Kd 0.05 0.09 0.12\nd 0.38\nKe 0 0 0', 'ZK_Lamp': 'Kd 1 1 1\nd 1\nKe 1 1 1\nmap_Kd zincirlikuyu_atlas.png\nmap_Ke zincirlikuyu_atlas.png'}
for name in ('zincirlikuyu_lod0', 'zincirlikuyu_lod1'):
    v, vt, vn, faces, cur = [], [], [], {}, None
    for line in open(os.path.join(SRC, name + '.obj'), encoding='utf-8', errors='replace'):
        tag, _, rest = line.strip().partition(' ')
        if tag == 'v': v.append(tuple(map(float, rest.split()[:3])))
        elif tag == 'vt': vt.append(tuple(map(float, rest.split()[:2])))
        elif tag == 'vn': vn.append(tuple(map(float, rest.split()[:3])))
        elif tag == 'usemtl': cur = rest.strip(); faces.setdefault(cur, [])
        elif tag == 'f':
            c = [tuple(int(x) for x in k.split('/')) for k in rest.split()]
            assert len(c) == 3, 'not triangulated'
            a, b, d = (v[c[i][0] - 1] for i in range(3))
            u = [b[i] - a[i] for i in range(3)]; w = [d[i] - a[i] for i in range(3)]
            n2 = (u[1] * w[2] - u[2] * w[1]) ** 2 + (u[2] * w[0] - u[0] * w[2]) ** 2 + (u[0] * w[1] - u[1] * w[0]) ** 2
            if n2 > 1e-10: faces[cur].append(c)
    used_v, used_t, used_n = {}, {}, {}
    def rm(d, k):
        if k not in d: d[k] = len(d) + 1
        return d[k]
    body = []
    mats = [m for m in ORDER if faces.get(m)]
    assert set(k for k, f in faces.items() if f) <= set(ORDER), faces.keys()
    for m in mats:
        body.append('usemtl ' + m)
        for c in faces[m]:
            body.append('f ' + ' '.join('%d/%d/%d' % (rm(used_v, p[0]), rm(used_t, p[1]), rm(used_n, p[2])) for p in c))
    with open(os.path.join(OBJ, name + '.obj'), 'w') as f:
        f.write('mtllib %s.mtl\n' % name)
        for k in used_v: f.write('v %.4f %.4f %.4f\n' % v[k - 1])
        for k in used_t: f.write('vt %.5f %.5f\n' % vt[k - 1])
        for k in used_n: f.write('vn %.4f %.4f %.4f\n' % vn[k - 1])
        f.write('\n'.join(body) + '\n')
    with open(os.path.join(OBJ, name + '.mtl'), 'w') as f:
        for m in mats:
            f.write('newmtl %s\n%s\n\n' % (m, MTL.get(m, 'Kd 1 1 1\nd 1\nKe 0 0 0\nmap_Kd zincirlikuyu_atlas.png')))
    print(name, 'tris', sum(len(faces[m]) for m in mats), 'materials', len(mats), {m: len(faces[m]) for m in mats}, 'verts', len(used_v))
    shutil.copy(os.path.join(OBJ, name + '.obj'), APP); shutil.copy(os.path.join(OBJ, name + '.mtl'), APP)
shutil.copy(W + '/textures/zincirlikuyu_atlas.png', APP)
print(subprocess.run([sys.executable, '-I', W + '/../../../tools/iett/obj_to_iettmesh.py', OBJ, APP], capture_output=True, text=True).stdout)
