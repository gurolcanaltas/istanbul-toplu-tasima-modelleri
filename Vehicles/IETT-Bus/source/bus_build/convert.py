exec(open(LIB).read())
# Consolidate old build materials into the LOD0 set + swatch UVs; weld; drop unseen faces.
atlas_mat('Bus_Paint', rough=.28)
atlas_mat('Bus_Lamps', rough=.10)
atlas_mat('Bus_Interior', rough=.55)
atlas_mat('Led', rough=.35, emission=True, strength=3.5)
MAP = {
 'Livery_Yellow': ('Bus_Paint', 'yellow'), 'Roof_Ivory': ('Bus_Paint', 'white'), 'Frame_Black': ('Bus_Paint', 'black'),
 'Door_Frame': ('Bus_Paint', 'black'), 'Grey_Trim': ('Bus_Paint', 'grey'), 'Plate': ('Bus_Paint', 'plate'),
 'Led_Board': ('Bus_Paint', 'black'), 'Accessibility': ('Bus_Paint', 'blue'),
 'Interior_Wall': ('Bus_Interior', 'wall'), 'Interior_Floor': ('Bus_Interior', 'floor'), 'Interior_Ceiling': ('Bus_Interior', 'ceil'),
 'Seat_Fabric': ('Bus_Interior', 'seat'), 'Seat_Shell': ('Bus_Interior', 'shell'), 'Pole_Yellow': ('Bus_Interior', 'pole'),
 'Lamp_Red': ('Bus_Lamps', 'red'), 'Taillamp': ('Bus_Lamps', 'red'), 'Lamp_Amber': ('Bus_Lamps', 'amber'), 'Amber_LED': ('Bus_Lamps', 'amber'),
 'Lamp_White': ('Bus_Lamps', 'lampw'), 'Headlamp': ('Bus_Lamps', 'lampw'), 'Plate_White': ('Bus_Lamps', 'lampw'),
 'Lamp_Chrome': ('Aluminium', None), 'Bus_Cut': ('Rubber', None),
 'Glass_Headlamp': ('Glass_Blue', None),
}
KEEP = {'Bus_Paint', 'Bus_Lamps', 'Bus_Interior', 'Led', 'Rubber', 'Aluminium', 'Glass_Blue', 'Glass_Dark'}
LOD0 = [o for o in bpy.context.scene.objects if o.type == 'MESH' and (o.name.startswith('Bus_') or o.name.startswith('Wheel_')) and 'LOD' not in o.name]
done = set()
for o in LOD0:
    me = o.data
    if me.name in done: continue
    done.add(me.name)
    old = [m.name if m else None for m in me.materials]
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    uvl = me.uv_layers[0]
    newnames = []
    for n in old:
        t = MAP.get(n, (n, None))[0]
        if t not in newnames: newnames.append(t)
    idx = [0] * len(me.polygons)
    me.polygons.foreach_get('material_index', idx)
    new_idx = []
    for p, mi in zip(me.polygons, idx):
        n = old[mi]
        t, sw = MAP.get(n, (n, None))
        new_idx.append(newnames.index(t))
        if sw:
            uv = swatch_uv(sw)
            for li in p.loop_indices: uvl.data[li].uv = uv
    me.materials.clear()
    for t in newnames: me.materials.append(bpy.data.materials[t])
    me.polygons.foreach_set('material_index', new_idx)
    me.update()
    print(o.name, old, '->', newnames)

# Weld + cull
def weld(o, dist=.0004):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bm.to_mesh(o.data); bm.free(); o.data.update()

def cull(o, pred):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bm.normal_update(); bm.faces.ensure_lookup_table()
    kill = [f for f in bm.faces if pred(f)]
    bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY')
    n = len(kill)
    bm.to_mesh(o.data); bm.free(); o.data.update()
    return n

b = bpy.data.objects['Bus_Body']
weld(b)
print('body underside faces removed', cull(b, lambda f: f.normal.z < -.9 and f.calc_center_median().z < .36))
fit = bpy.data.objects['Bus_Interior_Fittings']
print('fittings culled', cull(fit, lambda f: (f.normal.z < -.9 and f.calc_center_median().z < .5) or (f.normal.z > .9 and f.calc_center_median().z > 2.69)))
sb = bpy.data.objects['Bus_Interior_Seats']
weld(bpy.data.objects['Bus_Seals'])
for o in LOD0:
    if o.name.startswith(('Bus_Seals', 'Bus_Body')): shade(o, 32 if o.name == 'Bus_Body' else 55)

# Remove leftovers + purge
for n in ('Front_Accessibility', 'Bus_Led_Boards'):
    x = bpy.data.objects.get(n)
    if x: del_objs([x])
cc = bpy.data.collections.get('_cutters')
if cc:
    del_objs(list(cc.objects)); bpy.data.collections.remove(cc)
old_coll = bpy.data.collections.get('Collection')
if old_coll and not old_coll.objects:
    bpy.data.collections.remove(old_coll)
for m in list(bpy.data.materials):
    if m.users == 0 and m.name not in KEEP and not m.name.startswith('Render_'):
        bpy.data.materials.remove(m)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True) if False else None
print(sorted(bpy.data.materials.keys()))
print('LOD0 tris', sum(tris(o) for o in LOD0 if o.name in bpy.data.objects))
