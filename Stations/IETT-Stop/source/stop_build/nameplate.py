# Per-stop name plate texture, 512x116 PNG (white, navy frame, navy bold text). Headless:
#   Blender -b --python stop_build/nameplate.py -- "VİLLALAR" /path/out.png
# Also importable from a live session (exec the file, call plate_png). Text wraps nothing; long names shrink to fit.
import bpy, sys, os
PLATE_W, PLATE_H = 512, 116
FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
def plate_png(name, path):
    sc = bpy.data.scenes.new('_plate')
    objs = []
    def lin(c):
        return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    def mat(h):
        m = bpy.data.materials.new('_pl')
        m.diffuse_color = tuple(lin(int(h[i:i+2], 16) / 255) for i in (0, 2, 4)) + (1,)
        return m
    def rect(a, b, c, d, z, h):
        me = bpy.data.meshes.new('_pl')
        me.from_pydata([(a, b, z), (c, b, z), (c, d, z), (a, d, z)], [], [(0, 1, 2, 3)])
        me.materials.append(mat(h))
        ob = bpy.data.objects.new('_pl', me); sc.collection.objects.link(ob); objs.append(ob)
    rect(0, 0, PLATE_W, PLATE_H, 0, '12306E')
    rect(8, 8, PLATE_W - 8, PLATE_H - 8, .1, 'FFFFFF')
    cu = bpy.data.curves.new('_pl', 'FONT')
    cu.body = name; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.size = 60; cu.materials.append(mat('12306E'))
    ob = bpy.data.objects.new('_pl', cu); ob.location = (PLATE_W / 2, PLATE_H / 2 - 2, .2); sc.collection.objects.link(ob); objs.append(ob)
    vl = sc.view_layers[0]
    vl.update()
    dg = vl.depsgraph; dg.update()
    w = ob.evaluated_get(dg).dimensions.x
    if w > PLATE_W - 56:
        cu.size = 60 * (PLATE_W - 56) / w
    cam = bpy.data.objects.new('_pl', bpy.data.cameras.new('_pl'))
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = PLATE_W; cam.location = (PLATE_W / 2, PLATE_H / 2, 50)
    sc.collection.objects.link(cam); sc.camera = cam
    r = sc.render
    r.engine = 'BLENDER_WORKBENCH'
    r.resolution_x, r.resolution_y, r.resolution_percentage = PLATE_W, PLATE_H, 100
    sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'MATERIAL'
    sc.display.shading.show_shadows = False; sc.display.shading.show_cavity = False; sc.display.shading.show_object_outline = False
    sc.display.render_aa = '32'
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
    r.filepath = path
    bpy.ops.render.render(write_still=True, scene=sc.name)
    bpy.data.scenes.remove(sc)
    for o in objs + [cam]:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)
    return path
def stop_plate_object(name, out_dir, collection=None, parent=None):
    """Phase 3 helper: per-stop copy of Stop_NamePlate_Text with its own image. Mesh data is shared, only the material differs.
    Call from a session with IETTStop.blend linked/appended. Parent it to the stop's instance empty."""
    os.makedirs(out_dir, exist_ok=True)
    safe = ''.join(ch if ch.isalnum() else '_' for ch in name)
    png = os.path.join(out_dir, 'plate_' + safe + '.png')
    plate_png(name, png)
    src = bpy.data.objects['Stop_NamePlate_Text']
    base = src.data.materials[0]
    m = base.copy(); m.name = 'Stop_NamePlate_' + safe
    tex = next(n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE')
    tex.image = bpy.data.images.load(png, check_existing=True)
    me = src.data.copy(); me.name = 'Stop_NamePlate_' + safe
    me.materials[0] = m
    ob = bpy.data.objects.new('Stop_NamePlate_Text_' + safe, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob
if __name__ == '__main__' and '--' in sys.argv:
    args = sys.argv[sys.argv.index('--') + 1:]
    print('PLATE', plate_png(args[0], args[1]))
