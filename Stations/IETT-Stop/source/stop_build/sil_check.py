# Silhouette check LOD0 vs LOD1 at 1 px = 1 cm, orthographic front, side, top. Headless, nothing saved:
#   Blender -b IETTStop.blend --python stop_build/sil_check.py
import bpy, math, os, numpy as np
s = bpy.context.scene
def walk(l):
    l.exclude = False
    for c in l.children: walk(c)
walk(bpy.context.view_layer.layer_collection)
def lc(l, n):
    if l.name == n: return l
    for ch in l.children:
        f = lc(ch, n)
        if f: return f
lc(bpy.context.view_layer.layer_collection, 'Stop_LOD0_NoPlate').exclude = True
lc(bpy.context.view_layer.layer_collection, 'Render_Setup').exclude = True
s.render.engine = 'BLENDER_WORKBENCH'
d = s.display.shading; d.light = 'FLAT'; d.color_type = 'SINGLE'; d.single_color = (1, 1, 1); d.background_type = 'WORLD' if False else d.background_type
d.show_shadows = False; d.show_cavity = False; d.show_object_outline = False; d.show_xray = False
s.display.render_aa = 'OFF'
s.view_settings.view_transform = 'Standard'
s.render.film_transparent = True
s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 7.0; cam.data.clip_end = 50
tmp = os.path.join(os.path.dirname(bpy.data.filepath), 'renders', '_sil.png')
VIEWS = {'front': ((0, -20, 1.75), (math.radians(90), 0, 0), 700, 400),
         'side': ((20, 1.2, 1.75), (math.radians(90), 0, math.radians(90)), 700, 400),
         'top': ((0, 1.2, 20), (0, 0, 0), 700, 400)}
def mask(col):
    lc(bpy.context.view_layer.layer_collection, 'Stop_LOD0').exclude = col != 'Stop_LOD0'
    lc(bpy.context.view_layer.layer_collection, 'Stop_LOD1').exclude = col != 'Stop_LOD1'
    s.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(tmp, check_existing=False)
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[:, :, 3] > .5
    bpy.data.images.remove(im); os.remove(tmp)
    return a
def dil(a, n):
    for _ in range(n):
        b = a.copy()
        b[1:, :] |= a[:-1, :]; b[:-1, :] |= a[1:, :]; b[:, 1:] |= a[:, :-1]; b[:, :-1] |= a[:, 1:]
        a = b
    return a
for name, (loc, rot, rx, ry_) in VIEWS.items():
    cam.location = loc; cam.rotation_euler = rot
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = rx, ry_, 100
    m0 = mask('Stop_LOD0'); m1 = mask('Stop_LOD1')
    only1 = m1 & ~dil(m0, 3); only0 = m0 & ~dil(m1, 3)
    print('SIL', name, 'px/cm 1, area0', int(m0.sum()), 'area1', int(m1.sum()),
          'LOD1 beyond 3cm of LOD0:', int(only1.sum()), 'LOD0 beyond 3cm of LOD1:', int(only0.sum()))
    ys, xs = np.nonzero(only0)
    if len(xs):
        print('  LOD0-only cluster range px x', xs.min(), xs.max(), 'y', ys.min(), ys.max())
    ys, xs = np.nonzero(only1)
    if len(xs):
        print('  LOD1-only cluster range px x', xs.min(), xs.max(), 'y', ys.min(), ys.max())
