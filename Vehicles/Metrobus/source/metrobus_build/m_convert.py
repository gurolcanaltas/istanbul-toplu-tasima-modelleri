# Decals, then build materials -> LOD0 material set with swatch UVs. Run once on a fresh m_body/m_fit/m_bellows/m_wheels result.
exec(open(__import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/mlib.py").read())
ensure_build_mats()
for n in ('Fold_Ridge', 'Fold_Valley'):
    pass
atlas_mat('Bus_Paint', rough=.28); atlas_mat('Bus_Lamps', rough=.10); atlas_mat('Bus_Interior', rough=.55)
atlas_mat('Led', rough=.35, emission=True, strength=3.5)
OFF = .006
def strip(u, pts, uv=None):
    pass
for nm in ('MB_F_Decals', 'MB_R_Decals'): replace_obj(nm)

def stripes(u, spans_r, spans_l, z0=1.49, z1=1.535):
    uv = [swatch_uv('yellow')] * 4
    for a, b in spans_r:
        u.add([(hw(z0) + OFF, a, z0), (hw(z0) + OFF, b, z0), (hw(z1) + OFF, b, z1), (hw(z1) + OFF, a, z1)], uv, 'Bus_Paint')
    for a, b in spans_l:
        u.add([(-hw(z1) - OFF, a, z1), (-hw(z1) - OFF, b, z1), (-hw(z0) - OFF, b, z0), (-hw(z0) - OFF, a, z0)], uv, 'Bus_Paint')

# ---- front
set_section('front')
u = UVBuilder()
stripes(u, [(-.96, 2.92), (4.28, 7.43)], [(-.96, 8.86)])
xs = [-.96 + 1.92 * i / 8 for i in range(9)]
za, zb = 1.17, 1.215
yel = [swatch_uv('yellow')] * 4
for a, b in zip(xs, xs[1:]):
    u.add([(b, fsurf(b, za) + OFF, za), (b, fsurf(b, zb) + OFF, zb), (a, fsurf(a, zb) + OFF, zb), (a, fsurf(a, za) + OFF, za)], yel, 'Bus_Paint')
# blank plate holder, no characters
yy = fsurf(0, .455) + .006
u.add([(.345, yy, .385), (.345, yy, .525), (-.345, yy, .525), (-.345, yy, .385)], [swatch_uv('plate')] * 4, 'Bus_Paint')
xs = [-.92 + 1.84 * i / 8 for i in range(9)]
z0, z1 = 2.565, 2.865
for a, b in zip(xs, xs[1:]):
    p = [(-a, fsurf(a, z0) - .019, z0), (-b, fsurf(b, z0) - .019, z0), (-b, fsurf(b, z1) - .019, z1), (-a, fsurf(a, z1) - .019, z1)]
    fa, fb = (a + .92) / 1.84, (b + .92) / 1.84
    u.add(p, [cell_uv('LED_F', fa, 0), cell_uv('LED_F', fb, 0), cell_uv('LED_F', fb, 1), cell_uv('LED_F', fa, 1)], 'Led')
yb0, yb1, zb0 = 6.2, 6.86, 2.334; zb1 = zb0 + .264
u.add([(hw(zb0) - .013, yb0, zb0), (hw(zb0) - .013, yb1, zb0), (hw(zb1) - .013, yb1, zb1), (hw(zb1) - .013, yb0, zb1)],
      [cell_uv('LED_S', 0, 0), cell_uv('LED_S', 1, 0), cell_uv('LED_S', 1, 1), cell_uv('LED_S', 0, 1)], 'Led')
d = u.build('MB_F_Decals', lod0('Front'))

# ---- rear
set_section('rear')
u = UVBuilder()
stripes(u, [(-8.86, -8.40), (-7.10, -4.38), (-3.07, -2.34)], [(-8.86, -2.34)])
xs = [-1.0 + 2.0 * i / 8 for i in range(9)]
za, zb = 1.49, 1.535
for a, b in zip(xs, xs[1:]):
    u.add([(a, rsurf(a, za) - OFF, za), (b, rsurf(b, za) - OFF, za), (b, rsurf(b, zb) - OFF, zb), (a, rsurf(a, zb) - OFF, zb)], yel, 'Bus_Paint')
yy = rsurf(0, .60) - .006
u.add([(-.345, yy, .53), (.345, yy, .53), (.345, yy, .67), (-.345, yy, .67)], [swatch_uv('plate')] * 4, 'Bus_Paint')
xr = [-.33, 0, .33]; rb0, rb1 = 2.42, 2.684
for a, b in zip(xr, xr[1:]):
    fa, fb = (a + .33) / .66, (b + .33) / .66
    u.add([(a, rsurf(a, rb0) + .012, rb0), (b, rsurf(b, rb0) + .012, rb0), (b, rsurf(b, rb1) + .012, rb1), (a, rsurf(a, rb1) + .012, rb1)],
          [cell_uv('LED_S', fa, 0), cell_uv('LED_S', fb, 0), cell_uv('LED_S', fb, 1), cell_uv('LED_S', fa, 1)], 'Led')
d = u.build('MB_R_Decals', lod0('Rear'))
pv = bpy.data.objects['MB_Rear_Hinge']; bpy.context.view_layer.update()
d.parent = pv; d.matrix_parent_inverse = pv.matrix_world.inverted()

MAP = {'Livery_White': ('Bus_Paint', 'white'), 'Roof_Ivory': ('Bus_Paint', 'white'), 'Frame_Black': ('Bus_Paint', 'black'), 'Door_Frame': ('Bus_Paint', 'black'),
       'Grey_Trim': ('Bus_Paint', 'grey'), 'Plate': ('Bus_Paint', 'plate'), 'Led_Board': ('Bus_Paint', 'black'), 'Plate_White': ('Bus_Lamps', 'lampw'),
       'Fold_Ridge': ('Bus_Paint', 'foldr'), 'Fold_Valley': ('Bus_Paint', 'foldv'), 'Steel': ('Bus_Paint', 'steel'),
       'Interior_Wall': ('Bus_Interior', 'wall'), 'Interior_Floor': ('Bus_Interior', 'floor'), 'Interior_Ceiling': ('Bus_Interior', 'ceil'),
       'Seat_Fabric': ('Bus_Interior', 'seat'), 'Seat_Shell': ('Bus_Interior', 'shell'), 'Pole_Yellow': ('Bus_Interior', 'pole'),
       'Lamp_Red': ('Bus_Lamps', 'red'), 'Lamp_Amber': ('Bus_Lamps', 'amber'), 'Lamp_White': ('Bus_Lamps', 'lampw'),
       'Lamp_Chrome': ('Aluminium', None), 'Bus_Cut': ('Rubber', None)}
LOD0 = list(bpy.data.collections['MB_LOD0'].all_objects)
done = set()
for o in LOD0:
    if o.type != 'MESH': continue
    me = o.data
    if me.name in done: continue
    done.add(me.name)
    old = [m.name if m else None for m in me.materials]
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    uvl = me.uv_layers[0]
    newnames = []
    for n in old:
        t = MAP.get(n, (n, None))[0]
        if t not in newnames: newnames.append(t)
    idx = [0] * len(me.polygons); me.polygons.foreach_get('material_index', idx)
    new_idx = []
    for p, mi in zip(me.polygons, idx):
        t, sw = MAP.get(old[mi], (old[mi], None))
        new_idx.append(newnames.index(t))
        if sw:
            uv = swatch_uv(sw)
            for li in p.loop_indices: uvl.data[li].uv = uv
    me.materials.clear()
    for t in newnames: me.materials.append(bpy.data.materials[t])
    me.polygons.foreach_set('material_index', new_idx)
    me.update()

def cull(o, pred):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    kill = [f for f in bm.faces if pred(f)]
    bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY')
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return len(kill)
for n in ('MB_F_Body', 'MB_R_Body'):
    print(n, 'underside', cull(bpy.data.objects[n], lambda f: f.normal.z < -.9 and f.calc_center_median().z < .36))
for n in ('MB_F_Fittings', 'MB_R_Fittings'):
    print(n, 'culled', cull(bpy.data.objects[n], lambda f: (f.normal.z < -.9 and f.calc_center_median().z < .5) or (f.normal.z > .9 and f.calc_center_median().z > 2.69)))

set_principled(bpy.data.materials['Aluminium'], color=srgb('C8CBCE'), rough=.5, metal=.15)
g = get_mat('Glass_Dark', color=srgb('14161A'), rough=.08, metal=0.0, alpha=.55)
g.surface_render_method = 'BLENDED'
bpy.data.materials['Rubber'].diffuse_color = srgb('1C1D1F') + (1,)
for m in bpy.data.materials:
    if not m.name.startswith('Render_'): m.use_backface_culling = True
for m in list(bpy.data.materials):
    if m.users == 0 and not m.name.startswith('Render_'): bpy.data.materials.remove(m)
print(sorted(bpy.data.materials.keys()))
meshes = {o.data.name: o for o in LOD0 if o.type == 'MESH'}
print('per bus tris', sum(tris(o) for o in LOD0 if o.type == 'MESH'))
print('materials', sorted({m.name for o in LOD0 if o.type == 'MESH' for m in o.data.materials}))
