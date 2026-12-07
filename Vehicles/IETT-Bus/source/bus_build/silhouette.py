exec(open(LIB).read())
# Same ortho camera, one LOD at a time: alpha masks for side and front silhouettes.
OUT = D + 'sil/'
import os; os.makedirs(OUT, exist_ok=True)
s = bpy.context.scene
vl = bpy.context.view_layer.layer_collection
def lc_find(lc, name):
    if lc.name == name: return lc
    for k in lc.children:
        r = lc_find(k, name)
        if r: return r
def setex(lc, v):
    lc.exclude = v
    for k in lc.children: setex(k, v)
g = bpy.data.objects['Render_Ground']; g.hide_render = True
sav = (s.render.engine, s.render.filepath, s.render.film_transparent, s.render.resolution_x, s.render.resolution_y, s.camera)
camd = bpy.data.cameras.new('_sl'); camd.type = 'ORTHO'
cam_ = bpy.data.objects.new('_sl', camd); bpy.data.collections['Render_Setup'].objects.link(cam_)
s.camera = cam_
s.render.engine = 'BLENDER_WORKBENCH'; s.render.film_transparent = True
s.display.shading.light = 'FLAT'; s.display.shading.color_type = 'SINGLE'
s.display.render_aa = 'OFF'
camd.clip_start = .1; camd.clip_end = 100
for lod in ('Bus_LOD0', 'Bus_LOD1', 'Bus_LOD2'):
    for x in ('Bus_LOD0', 'Bus_LOD1', 'Bus_LOD2'):
        setex(lc_find(vl, x), x != lod)
    for nm, loc, rot, sc_, res in (('side', (20, 0, 1.75), (math.pi/2, 0, math.pi/2), 13.0, (2000, 615)),
                                   ('front', (0, 20, 1.75), (math.pi/2, 0, math.pi), 4.0, (800, 800)),
                                   ('top', (0, 0, 20), (0, 0, math.pi/2), 13.0, (2000, 615))):
        cam_.location = loc; cam_.rotation_euler = rot; camd.ortho_scale = sc_
        s.render.resolution_x, s.render.resolution_y = res
        s.render.filepath = OUT + lod + '_' + nm + '.png'
        bpy.ops.render.render(write_still=True)
setex(lc_find(vl, 'Bus_LOD0'), False); setex(lc_find(vl, 'Bus_LOD1'), True); setex(lc_find(vl, 'Bus_LOD2'), True)
bpy.data.objects.remove(cam_); bpy.data.cameras.remove(camd)
g.hide_render = False
s.render.engine, s.render.filepath, s.render.film_transparent, s.render.resolution_x, s.render.resolution_y, s.camera = sav
# bounding boxes from the scene
def bbox(cn):
    out = [[1e9, -1e9] for _ in range(3)]
    for o in bpy.data.collections[cn].all_objects:
        if o.type != 'MESH': continue
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            for i in range(3):
                out[i][0] = min(out[i][0], w[i]); out[i][1] = max(out[i][1], w[i])
    return [[round(a, 3), round(b, 3)] for a, b in out]
for cn in ('Bus_LOD0', 'Bus_LOD1', 'Bus_LOD2'):
    print(cn, bbox(cn))
