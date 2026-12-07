#!/usr/bin/env python3
"""export/metrobus_raw -> export/metrobus_obj (grouped by material, degenerates dropped, rim winding checked), using optimize_for_app.py's own functions.
Then: python3 -I ../../../tools/iett/obj_to_iettmesh.py export/metrobus_obj export/app ; atlas copied to export/app.
Usage: python3 -I optimize_metrobus.py <W>"""
import os, shutil, sys
W_ = sys.argv[1]
src = open(os.path.join(W_, 'scripts/optimize_for_app.py'), encoding='utf-8').read().split('os.makedirs(DST, exist_ok=True)')[0]
exec(src)
SRC = os.path.join(W_, 'export/metrobus_raw'); DST = os.path.join(W_, 'export/metrobus_obj')
os.makedirs(DST, exist_ok=True)
used = {}
for f in sorted(os.listdir(SRC)):
    if not f.endswith('.obj'): continue
    n = f[:-4]
    mesh = read_obj(os.path.join(SRC, f))
    if 'wheel' in n: fix_rim_winding(mesh, n)
    write_obj(n, mesh, used)
    write_mtl(n, [os.path.join(SRC, n + '.mtl')], used[n])
shutil.copy(os.path.join(W_, 'textures/iett_metrobus_atlas.png'), os.path.join(W_, 'export/app/iett_metrobus_atlas.png'))
