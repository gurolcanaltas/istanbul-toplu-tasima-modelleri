exec(open(LIB).read())
# Ortho flat elevation renders of LOD0 (interior hidden, glass opaque) into scratch PNGs
OUT = D + 'elev/'
import os; os.makedirs(OUT, exist_ok=True)
s = bpy.context.scene
hide = [o for o in s.objects if o.name.startswith(('Bus_Interior', 'Bus_Mirrors', 'Render_Ground')) or o.name.endswith('LOD')]
state = {}
for o in s.objects: state[o.name] = o.hide_render
for o in hide: o.hide_render = True
gm = {}
for n in ('Glass_Blue', 'Glass_Dark'):
    m = bpy.data.materials[n]; gm[n] = tuple(m.diffuse_color)
    m.diffuse_color = srgb('14161A') + (1.0,)
sav = dict(eng=s.render.engine, fp=s.render.filepath, fm=s.render.film_transparent, rx=s.render.resolution_x, ry=s.render.resolution_y, cam=s.camera,
           vt=s.view_settings.view_transform)
camd = bpy.data.cameras.new('_bk'); camd.type = 'ORTHO'
cam_ = bpy.data.objects.new('_bk', camd); s.collection.objects.link(cam_)
s.camera = cam_
s.render.engine = 'BLENDER_WORKBENCH'
sd = s.display.shading
sd.light = 'FLAT'; sd.color_type = 'TEXTURE'; sd.show_shadows = False; sd.show_cavity = False; sd.show_object_outline = False
s.display.render_aa = '32'
s.render.film_transparent = True
s.view_settings.view_transform = 'Standard'
camd.clip_start = .1; camd.clip_end = 100
H2 = EL_H / 2
VIEWS = {
 'RIGHT': ((10, 0, H2), (math.pi/2, 0, math.pi/2), EL_L),
 'LEFT': ((-10, 0, H2), (math.pi/2, 0, -math.pi/2), EL_L),
 'FRONT': ((0, 10, H2), (math.pi/2, 0, math.pi), EL_H),
 'REAR': ((0, -10, H2), (math.pi/2, 0, 0), EL_H),
 'TOP': ((0, 0, 10), (0, 0, math.pi/2), EL_L),
}
for n, (loc, rot, sc_) in VIEWS.items():
    a, b, c, d = ELEV[n]
    cam_.location = loc; cam_.rotation_euler = rot; camd.ortho_scale = sc_
    s.render.resolution_x, s.render.resolution_y = c - a, d - b
    s.render.filepath = OUT + n + '.png'
    bpy.ops.render.render(write_still=True)
# restore
bpy.data.objects.remove(cam_); bpy.data.cameras.remove(camd)
for n, c_ in gm.items(): bpy.data.materials[n].diffuse_color = c_
for o in s.objects: o.hide_render = state.get(o.name, False)
s.render.engine = sav['eng']; s.render.filepath = sav['fp']; s.render.film_transparent = sav['fm']
s.render.resolution_x, s.render.resolution_y = sav['rx'], sav['ry']; s.camera = sav['cam']; s.view_settings.view_transform = sav['vt']
print('baked to', OUT)
