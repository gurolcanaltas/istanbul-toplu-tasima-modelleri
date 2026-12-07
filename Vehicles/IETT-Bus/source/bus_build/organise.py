exec(open(LIB).read())
s = bpy.context.scene
top = coll('Bus_LOD0')
for n in ('Bus_Body', 'Bus_Glass', 'Bus_Interior', 'Bus_Lights', 'Bus_Wheels'):
    c = bpy.data.collections[n]
    if c.name in s.collection.children: s.collection.children.unlink(c)
    if c.name not in top.children: top.children.link(c)
coll('Bus_LOD1'); coll('Bus_LOD2')
def lc_find(lc, name):
    if lc.name == name: return lc
    for k in lc.children:
        r = lc_find(k, name)
        if r: return r
def setex(lc, v):
    lc.exclude = v
    for k in lc.children: setex(k, v)
for n, ex in (('Bus_LOD0', False), ('Bus_LOD1', True), ('Bus_LOD2', True), ('Render_Setup', False)):
    setex(lc_find(bpy.context.view_layer.layer_collection, n), ex)
print([c.name for c in s.collection.children], [c.name for c in top.children])
# custom properties
b = bpy.data.objects['Bus_Body']
b['wheel_well_radius_m'] = WELL_R
b['rolling_radius_m'] = ROLL_R
b['axle_front_y_m'] = AXLE_F
b['axle_rear_y_m'] = AXLE_R
b['door_front_y_m'] = list(DOORS['F']); b['door_mid_y_m'] = list(DOORS['M']); b['door_rear_y_m'] = list(DOORS['R'])
b['wheel_x_m'] = 1.10
b['inner_dual_x_m'] = 0.80
for n in ('Wheel_FR', 'Wheel_FL', 'Wheel_RR', 'Wheel_RL'):
    o = bpy.data.objects[n]; o['rolling_radius_m'] = ROLL_R; o['axle_y_m'] = o.location.y; o['axle_x_m'] = o.location.x
# material housekeeping
bpy.data.materials['Aluminium'].node_tree
set_principled(bpy.data.materials['Aluminium'], color=srgb('C8CBCE'), rough=.5, metal=.15)
set_principled(bpy.data.materials['Glass_Blue'], alpha=.6)
for m in bpy.data.materials:
    if not m.name.startswith('Render_'): m.use_backface_culling = True
for n in ('Glass_Blue', 'Glass_Dark'):
    bpy.data.materials[n].surface_render_method = 'BLENDED'
for m in list(bpy.data.materials):
    if m.users == 0 and not m.name.startswith('Render_') and m.name not in ('Glass_Opaque',):
        bpy.data.materials.remove(m)
print(sorted(bpy.data.materials.keys()))
