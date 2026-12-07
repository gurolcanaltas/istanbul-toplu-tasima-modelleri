# Flat ortho elevations of LOD0 at articulation 0 into the atlas rows (LOD1 and LOD2 paint). Glass opaque, interior and mirrors hidden.
exec(open(__import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/mlib.py").read())
import numpy as np, tempfile, os
OUT = W + '/metrobus_build/elev/'
os.makedirs(OUT, exist_ok=True)
s = bpy.context.scene
bpy.data.objects['MB_Rear_Hinge'].rotation_euler = (0, 0, 0)
hide = [o for o in s.objects if o.name.endswith(('_Seats', '_Fittings', '_Poles', '_Mirrors', '_InnerDuals')) or o.name.startswith('Render_Ground')]
state = {o.name: o.hide_render for o in s.objects}
for o in hide: o.hide_render = True
gm = bpy.data.materials['Glass_Dark']; gc = tuple(gm.diffuse_color); gm.diffuse_color = srgb('14161A') + (1.0,)
sav = dict(eng=s.render.engine, fp=s.render.filepath, fm=s.render.film_transparent, rx=s.render.resolution_x, ry=s.render.resolution_y, cam=s.camera, vt=s.view_settings.view_transform)
camd = bpy.data.cameras.new('_bk'); camd.type = 'ORTHO'
cam_ = bpy.data.objects.new('_bk', camd); s.collection.objects.link(cam_)
s.camera = cam_
s.render.engine = 'BLENDER_WORKBENCH'
sd = s.display.shading
sd.light = 'FLAT'; sd.color_type = 'TEXTURE'; sd.show_shadows = False; sd.show_cavity = False; sd.show_object_outline = False; sd.show_backface_culling = True
s.display.render_aa = '16'
s.render.film_transparent = True
s.view_settings.view_transform = 'Standard'
camd.clip_start = .1; camd.clip_end = 100
H2 = EL_H / 2
VIEWS = {'RIGHT': ((10, EL_YC, H2), (math.pi/2, 0, math.pi/2), EL_L), 'LEFT': ((-10, EL_YC, H2), (math.pi/2, 0, -math.pi/2), EL_L),
         'FRONT': ((0, EL_YC + 20, H2), (math.pi/2, 0, math.pi), EL_H), 'REAR': ((0, EL_YC - 20, H2), (math.pi/2, 0, 0), EL_H),
         'TOP': ((0, EL_YC, 10), (0, 0, math.pi/2), EL_L)}
camd.clip_end = 60
A = None
img = bpy.data.images[ATLAS_NAME]
p = np.empty(ATLAS_W * ATLAS_H * 4, dtype=np.float32); img.pixels.foreach_get(p); A = p.reshape(ATLAS_H, ATLAS_W, 4)[::-1].copy()
for n, (loc, rot, sc_) in VIEWS.items():
    a, b, c, d = ELEV[n]
    cam_.location = loc; cam_.rotation_euler = rot; camd.ortho_scale = sc_
    s.render.resolution_x, s.render.resolution_y = c - a, d - b
    s.render.filepath = OUT + n + '.png'
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(OUT + n + '.png', check_existing=False)
    q = np.empty((d - b) * (c - a) * 4, dtype=np.float32); im.pixels.foreach_get(q)
    q = q.reshape(d - b, c - a, 4)[::-1]
    # white shows where nothing was drawn: the roof colour bleeds into the LOD silhouettes harmlessly; black would ring
    bg = np.array([.094, .098, .106])
    A[b:d, a:c, :3] = q[..., :3] * q[..., 3:] + bg * (1 - q[..., 3:])
    bpy.data.images.remove(im)
bpy.data.objects.remove(cam_); bpy.data.cameras.remove(camd)
gm.diffuse_color = gc
for o in s.objects: o.hide_render = state.get(o.name, False)
s.render.engine = sav['eng']; s.render.filepath = sav['fp']; s.render.film_transparent = sav['fm']
s.render.resolution_x, s.render.resolution_y = sav['rx'], sav['ry']; s.camera = sav['cam']; s.view_settings.view_transform = sav['vt']
img.pixels.foreach_set(A[::-1].ravel())
img.filepath_raw = ATLAS_PATH; img.file_format = 'PNG'; img.save()
img.filepath = '//textures/' + ATLAS_NAME
print('baked', ATLAS_PATH)
