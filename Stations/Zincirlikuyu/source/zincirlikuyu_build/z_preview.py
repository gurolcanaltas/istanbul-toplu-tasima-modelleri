# Preview-only rig in collection ZK_Preview (never exported): ground, map D100/Büyükdere stand-ins, metrobus LOD2 on the exported paths, sun, cameras.
import bpy, json, math, os, sys
W = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
sys.path.insert(0, W + '/zincirlikuyu_build')
import z_frame as ZF
col = bpy.data.collections.get('ZK_Preview')
if col:
    for o in list(col.objects): bpy.data.objects.remove(o)
else:
    col = bpy.data.collections.new('ZK_Preview'); bpy.context.scene.collection.children.link(col)
def mat(name, rgb, r=.9):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Base Color'].default_value = (*rgb, 1); p.inputs['Roughness'].default_value = r
    return m
gm = mat('PV_Ground', (.21, .24, .17)); rm = mat('PV_Road', (.075, .075, .08))
me = bpy.data.meshes.new('PV_Ground'); S = 900
me.from_pydata([(-S, -S, -.05), (S, -S, -.05), (S, S, -.05), (-S, S, -.05)], [], [(0, 1, 2, 3)]); me.materials.append(gm)
ob = bpy.data.objects.new('PV_Ground', me); col.objects.link(ob)
M = json.load(open(W + '/export/zincirlikuyu_map_roads.json'))['features']
V = []; Fa = []
for f in M:
    if f['class'] not in ('trunk', 'motorway', 'trunk_link', 'primary', 'primary_link', 'secondary', 'street', 'tertiary'): continue
    if f.get('structure') == 'tunnel': continue
    w = {'trunk': 8.0, 'motorway': 8.0, 'trunk_link': 3.8, 'primary': 7.0, 'primary_link': 3.2, 'secondary': 4, 'street': 2.5, 'tertiary': 3}[f['class']]
    p = f['en']
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = dy / L * w, -dx / L * w; k = len(V)
        V += [(a[0] - nx, a[1] - ny, -.03), (a[0] + nx, a[1] + ny, -.03), (b[0] + nx, b[1] + ny, -.03), (b[0] - nx, b[1] - ny, -.03)]; Fa.append((k, k + 1, k + 2, k + 3))
me = bpy.data.meshes.new('PV_Roads'); me.from_pydata(V, [], Fa); me.materials.append(rm)
ob = bpy.data.objects.new('PV_Roads', me); col.objects.link(ob)
# metrobus LOD2 at path poses
lib = W + '/IETTMetrobus.blend'
if 'MB_LOD2_Front' not in bpy.data.collections:
    with bpy.data.libraries.load(lib, link=False) as (src, dst):
        dst.collections = [n for n in src.collections if n in ('MB_LOD2_Front', 'MB_LOD2_Rear')]
PATH = {p['id']: p for p in json.load(open(W + '/export/zincirlikuyu_bus_path.json'))['paths']}
def pose(p, s):
    S = p['s']; lo, hi = 0, len(S) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if S[m] <= s: lo = m
        else: hi = m
    t = (s - S[lo]) / max(S[hi] - S[lo], 1e-6); a, b = p['points'][lo], p['points'][hi]
    x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t; z = a[2] + (b[2] - a[2]) * t
    return (x - ZF.O_SCENE_X, ZF.O_SCENE_Z - z, y)
def bus(pid, s):
    p = PATH[pid]
    # front axle s; hinge 8.27 m behind it (model), rear axle 12.55 m behind it
    f = pose(p, s); h = pose(p, s - 8.27); r = pose(p, s - 12.55)
    yaw = math.atan2(f[1] - h[1], f[0] - h[0]) - math.pi / 2; pit = math.atan2(f[2] - h[2], math.dist(f[:2], h[:2]))
    yawr = math.atan2(h[1] - r[1], h[0] - r[0]) - math.pi / 2; pitr = math.atan2(h[2] - r[2], math.dist(h[:2], r[:2]))
    for name, c, py in (('F', 'MB_LOD2_Front', (h, yaw, pit)), ('R', 'MB_LOD2_Rear', (h, yawr, pitr))):
        for src in bpy.data.collections[c].objects:
            if src.type != 'MESH': continue
            o = bpy.data.objects.new('PV_%s_%s_%d' % (pid[:6], name, int(s)), src.data); col.objects.link(o)
            o.rotation_mode = 'ZXY'
            o.rotation_euler = (py[2], 0, py[1])
            # model hinge is at (0, -1.67, 0) in Blender bus frame
            ca, sa = math.cos(py[1]), math.sin(py[1])
            o.location = (h[0] - (-1.67) * -sa * 1, h[1] - (-1.67) * ca, h[2] + .03)
stops = {p['id']: [q['s'] for q in p['stops']] for p in PATH.values()}
places = [('through_east', stops['through_east'][0] + 6), ('through_west', stops['through_west'][0] + 6), ('through_east', 300), ('through_east', 590), ('turnback_from_west', 640), ('turnback_from_west', 700), ('turnback_from_west', 790),
          ('through_west', 500), ('turnback_from_east', 690), ('turnback_from_east', 845), ('turnback_from_east', 960), ('turnback_from_west', 850), ('through_west', 760), ('through_east', 420)]
for pid, s in places: bus(pid, s)
# sun, world
sun = bpy.data.lights.new('PV_Sun', 'SUN'); sun.energy = 3.2; sun.angle = math.radians(4)
ob = bpy.data.objects.new('PV_Sun', sun); col.objects.link(ob); ob.rotation_euler = (math.radians(52), 0, math.radians(35))
w = bpy.context.scene.world or bpy.data.worlds.new('PV'); bpy.context.scene.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.72, .8, .9, 1); bg.inputs[1].default_value = .9
bpy.context.scene.view_settings.view_transform = 'Standard'
try: bpy.context.scene.view_settings.look = 'None'
except Exception: pass
def cam(name, loc, target=None, rot=None, ortho=None, lens=35):
    d = bpy.data.cameras.new(name); ob = bpy.data.objects.new(name, d); col.objects.link(ob); ob.location = loc
    d.clip_end = 5000; d.lens = lens
    if ortho: d.type = 'ORTHO'; d.ortho_scale = ortho
    if target:
        import mathutils
        ob.rotation_euler = (mathutils.Vector(target) - mathutils.Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if rot: ob.rotation_euler = rot
    return ob
c = ZF.frame_to_local(480, 270)
cam('CAM_top', (c[0], c[1], 700), rot=(0, 0, -math.radians(21.8)), ortho=306.2)
cam('CAM_aerial', (175, -190, 105), target=(-25, -5, 0), lens=30)
stE = PATH['through_west']['stops'][0]['point']
sE = (stE[0] - ZF.O_SCENE_X, ZF.O_SCENE_Z - stE[2], stE[1])
pe = json.load(open(W + '/export/zincirlikuyu_network.json'))['platform_east']
m = pe[len(pe) // 2]; m2 = pe[max(0, len(pe) // 2 - 10)]
cam('CAM_street', (m2[0] + .0, m2[1] + 1.4, 1.9), target=(m[0], m[1], 1.6), lens=26)
cam('CAM_deck', ZF.frame_to_local(520, 110, 1.0) + (9.0 + 7.0,), target=ZF.frame_to_local(520, 300, 1.0) + (7.0,), lens=26)
sc = bpy.context.scene; sc.render.resolution_x = 1280; sc.render.resolution_y = 720
def show(lod):
    for k in (0, 1):
        n = 'ZK_LOD%d' % k
        for o in bpy.data.collections[n].objects: o.hide_render = (k != lod); o.hide_set(k != lod)
show(0)
print('preview ok', len(col.objects))
