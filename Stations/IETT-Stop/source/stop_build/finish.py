# Custom props (orientation contract), instancing collection without the plate, budget + silhouette report.
CONTRACT = {
    'convention': 'local +X runs along the kerb (CLP end at -X, column end at +X); road is on side -Y; shelter opening faces -Y; +Z up; z=0 road surface; platform top z=0.15; kerb line y=0; origin at footprint centre on the kerb line at road level',
    'platform_top_z': H,
    'kerb_line_y': 0.0,
    'road_side': '-Y',
    'traffic_heading_local': '-X (right-hand traffic: stop on the right of a bus travelling -X, the column end meets the bus first)',
    'front_post_y': FRONT_Y,
    'rear_wall_y': REAR_Y,
    'unit': 'metre',
}
for name in ('Stop_LOD0', 'Stop_LOD1'):
    c = bpy.data.collections[name]
    for k, v in CONTRACT.items():
        c[k] = v
o0 = bpy.data.objects['Stop_LOD0_Matte']
for k, v in CONTRACT.items():
    o0[k] = v
pl = bpy.data.objects['Stop_NamePlate_Text']
pl['plate_size_m'] = (0.70, 0.16)
pl['texture_px'] = (512, 116)
pl['note'] = 'uv 0..1 plain quad facing -Y; runtime or per-stop texture; see stop_build/nameplate.py'
# Collection for instancing per stop without the default plate (phase 3): same objects, no copies.
NP = bpy.data.collections.get('Stop_LOD0_NoPlate')
if NP is None:
    NP = bpy.data.collections.new('Stop_LOD0_NoPlate'); bpy.context.scene.collection.children.link(NP)
for o in list(NP.objects):
    NP.objects.unlink(o)
for o in bpy.data.collections['Stop_LOD0'].objects:
    if o.name != 'Stop_NamePlate_Text':
        NP.objects.link(o)
def lc(l, n):
    if l.name == n: return l
    for ch in l.children:
        f = lc(ch, n)
        if f: return f
lc(bpy.context.view_layer.layer_collection, 'Stop_LOD0_NoPlate').exclude = True
def stats(name):
    tris = 0; mats = set(); lo = [9e9]*3; hi = [-9e9]*3
    for o in bpy.data.collections[name].objects:
        if o.type != 'MESH': continue
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
        mats |= {m.name for m in o.data.materials}
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            for i in range(3):
                lo[i] = min(lo[i], w[i]); hi[i] = max(hi[i], w[i])
    return tris, sorted(mats), [round(x, 4) for x in lo], [round(x, 4) for x in hi]
S0 = stats('Stop_LOD0'); S1 = stats('Stop_LOD1')
print('LOD0', S0); print('LOD1', S1)
print('bbox delta', [round(a - b, 4) for a, b in zip(S0[2] + S0[3], S1[2] + S1[3])])
# Translucent surfaces do not cast render shadows: alpha-dithered shadow rays speckle what sits under them in EEVEE.
for n in ('Stop_LOD0_Roof', 'Stop_LOD0_Glass'):
    bpy.data.objects[n].visible_shadow = False
