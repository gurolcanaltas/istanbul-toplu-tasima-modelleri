# Shared helpers for the İETT 12 m bus build. exec()'d by each stage in live Blender.
import bpy, bmesh, math
from mathutils import Vector, Matrix

BLEND = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))) + "/IETTBus.blend"
W = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))

# ---- key dimensions (metres), +Y forward, +X right (door side), z=0 ground
AXLE_F, AXLE_R = 3.2, -2.7
ROLL_R = 0.53          # tyre radius measured from references (see report)
WELL_R = 0.665         # retained from CapaCity
BELT = 1.55
WIN_Z0, WIN_Z1 = 1.63, 2.64
BAND_TOP = 2.80
DOORS = {'F': (4.06, 5.33), 'M': (-0.81, 0.49), 'R': (-5.12, -3.88)}
DOOR_Z0, DOOR_Z1 = 0.395, 2.62
WS_X, WS_Z0, WS_Z1 = 1.10, 1.36, 2.50


def lerp_table(tab, v):
    if v <= tab[0][0]: return tab[0][1]
    for (a, av), (b, bv) in zip(tab, tab[1:]):
        if v <= b:
            return av + (bv - av) * (v - a) / (b - a)
    return tab[-1][1]

HW = [(.33, 1.238), (.38, 1.266), (.46, 1.275), (1.55, 1.275), (2.72, 1.235), (2.86, 1.205)]
YF = [(.33, 5.95), (.40, 6.0), (.52, 6.0), (.565, 5.975), (.76, 5.965), (1.3, 5.945), (2.6, 5.80), (2.86, 5.75)]
YR = [(.33, -5.95), (.40, -6.0), (.72, -6.0), (.745, -5.965), (1.55, -5.965), (2.72, -5.90), (2.86, -5.87)]
SF, SR = 0.15, 0.05     # plan-view sweep of front / rear faces
RCF, RCR = 0.20, 0.22    # plan-view corner radii

def hw(z, inset=0): return lerp_table(HW, z) - inset
def yf(z, inset=0): return lerp_table(YF, z) - inset
def yr(z, inset=0): return lerp_table(YR, z) + inset

def front_y(x, z, inset=0):
    """Outer surface y on the front face for |x| <= hw-rc."""
    h = hw(z, inset)
    return yf(z, inset) - SF * (abs(x) / h) ** 2

def rear_y(x, z, inset=0):
    h = hw(z, inset)
    return yr(z, inset) + SR * (abs(x) / h) ** 2

def side_x(z, inset=0): return hw(z, inset)

# ---- columns around the right half, front centre to rear centre
def make_cols(side_stations):
    cols = []
    for f in (0, .2, .4, .55, .7, .82, .92, 1.0):
        cols.append(('F', f))
    for a in (18, 36, 54, 72, 90):
        cols.append(('FA', math.radians(a)))
    for y in side_stations:
        cols.append(('S', y))
    for a in (90, 72, 54, 36, 18):
        cols.append(('RA', math.radians(a)))
    for f in (1.0, .85, .76, .55, .3, 0):
        cols.append(('R', f))
    return cols

def col_xy(col, z, inset=0):
    k, v = col
    h = hw(z, inset)
    if k == 'F':
        x = v * (h - RCF)
        return x, front_y(x, z, inset)
    if k == 'FA':
        cx = h - RCF
        cy = front_y(cx, z, inset) - RCF
        return cx + RCF * math.sin(v), cy + RCF * math.cos(v)
    if k == 'S':
        cx = h - RCF
        cyf = front_y(cx, z, inset) - RCF
        cxr = h - RCR
        cyr = rear_y(cxr, z, inset) + RCR
        return h, max(min(v, cyf), cyr)
    if k == 'RA':
        cx = h - RCR
        cy = rear_y(cx, z, inset) + RCR
        return cx + RCR * math.sin(v), cy - RCR * math.cos(v)
    if k == 'R':
        x = v * (h - RCR)
        return x, rear_y(x, z, inset)
    raise ValueError(k)

def belt_z(col):
    k, v = col
    if k == 'F':
        x = v * (1.275 - RCF)
        return lerp_table([(.55, .77), (.90, 1.02), (1.075, 1.24)], x)
    if k == 'FA':
        return lerp_table([(0, 1.24), (math.radians(90), 1.50)], v)
    return BELT

# ---- mesh creation
def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c

def mat(name):
    m = bpy.data.materials.get(name)
    if m is None:
        raise KeyError(name)
    return m

def replace_obj(name):
    o = bpy.data.objects.get(name)
    if o:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)

def new_obj(name, verts, faces, mats, collection=None, face_mats=None, smooth=None):
    """mats: material name or list; smooth: None flat, or angle in degrees for sharp split."""
    replace_obj(name)
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if isinstance(mats, str): mats = [mats]
    for m in mats: me.materials.append(mat(m))
    if face_mats is not None:
        me.polygons.foreach_set('material_index', face_mats)
    me.update()
    o = bpy.data.objects.new(name, me)
    if collection:
        coll(collection).objects.link(o)
    else:
        bpy.context.scene.collection.objects.link(o)
    if smooth is not None:
        shade(o, smooth)
    return o

def shade(o, angle):
    me = o.data
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(angle))

class Builder:
    """Accumulates verts/faces with per-face material names, flushed into one object."""
    def __init__(self):
        self.v = []; self.f = []; self.m = []
    def add(self, verts, faces, mname):
        n = len(self.v)
        self.v.extend([tuple(p) for p in verts])
        for fc in faces:
            self.f.append(tuple(i + n for i in fc)); self.m.append(mname)
    def box(self, x0, x1, y0, y1, z0, z1, mname):
        v = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        f = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        self.add(v, f, mname)
    def tube(self, pts, r, sides, mname, caps=True):
        v, f = tube_mesh(pts, r, sides, caps)
        self.add(v, f, mname)
    def build(self, name, collection, smooth=None):
        names = []
        for m in self.m:
            if m not in names: names.append(m)
        idx = [names.index(m) for m in self.m]
        return new_obj(name, self.v, self.f, names, collection, idx, smooth)

def tube_mesh(pts, r, sides=8, caps=True):
    pts = [Vector(p) for p in pts]
    verts, faces = [], []
    n = len(pts)
    # parallel transport frame
    t0 = (pts[1] - pts[0]).normalized()
    ref = Vector((0, 0, 1)) if abs(t0.z) < .9 else Vector((1, 0, 0))
    u = t0.cross(ref).normalized()
    for i in range(n):
        if i == 0: t = (pts[1] - pts[0]).normalized()
        elif i == n - 1: t = (pts[-1] - pts[-2]).normalized()
        else: t = ((pts[i] - pts[i-1]).normalized() + (pts[i+1] - pts[i]).normalized()).normalized()
        u = (u - t * u.dot(t)).normalized()
        w = t.cross(u).normalized()
        for s in range(sides):
            a = 2 * math.pi * s / sides
            verts.append(tuple(pts[i] + (u * math.cos(a) + w * math.sin(a)) * r))
    for i in range(n - 1):
        for s in range(sides):
            a = i * sides + s; b = i * sides + (s + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    if caps:
        faces.append(tuple(range(sides - 1, -1, -1)))
        faces.append(tuple((n - 1) * sides + s for s in range(sides)))
    return verts, faces

def rrect(a0, a1, b0, b1, r, seg=4):
    """Rounded rectangle polygon CCW in (a,b)."""
    out = []
    for cx, cy, st in ((a1 - r, b0 + r, -90), (a1 - r, b1 - r, 0), (a0 + r, b1 - r, 90), (a0 + r, b0 + r, 180)):
        for i in range(seg + 1):
            t = math.radians(st + 90 * i / seg)
            out.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return out

def prism(name, poly, axis, d0, d1, mname, collection=None):
    """Extrude 2D polygon along axis ('x': poly=(y,z); 'y': poly=(x,z); 'z': poly=(x,y))."""
    def P(a, b, d):
        if axis == 'x': return (d, a, b)
        if axis == 'y': return (a, d, b)
        return (a, b, d)
    n = len(poly)
    v = [P(a, b, d0) for a, b in poly] + [P(a, b, d1) for a, b in poly]
    # orientation: make outward normals for CCW poly
    f = []
    if axis == 'y':   # (x,z,y) is a left-handed triple
        f.append(tuple(range(n)))
        f.append(tuple(range(2*n - 1, n - 1, -1)))
        for i in range(n):
            j = (i + 1) % n
            f.append((i + n, j + n, j, i))
    else:
        f.append(tuple(range(n - 1, -1, -1)))
        f.append(tuple(range(n, 2*n)))
        for i in range(n):
            j = (i + 1) % n
            f.append((i, j, j + n, i + n))
    return new_obj(name, v, f, mname, collection)

def box_obj(name, x0, x1, y0, y1, z0, z1, mname, collection=None):
    b = Builder(); b.box(x0, x1, y0, y1, z0, z1, mname)
    return b.build(name, collection)

def apply_bool(target, operand=None, op='DIFFERENCE', collection=None):
    md = target.modifiers.new('b', 'BOOLEAN')
    md.operation = op
    md.solver = 'EXACT'
    md.material_mode = 'TRANSFER'
    md.use_self = True
    if collection is not None:
        md.operand_type = 'COLLECTION'
        md.collection = collection
    else:
        md.object = operand
    dg = bpy.context.evaluated_depsgraph_get()
    ev = target.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    old = target.data
    target.modifiers.clear()
    target.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    me.name = target.name
    return target

def del_objs(objs):
    for o in list(objs):
        me = o.data if o.type == 'MESH' else None
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)

def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)

def total_tris():
    n = 0
    for o in bpy.context.scene.objects:
        if o.type == 'MESH' and not o.hide_render:
            n += tris(o)
    return n

def save():
    assert bpy.data.filepath.endswith('IETT/IETTBus.blend'), bpy.data.filepath
    bpy.ops.wm.save_mainfile()

def set_principled(m, color=None, rough=None, metal=None, alpha=None, emit=None, strength=None, spec=None):
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    def linked(name):
        return b.inputs[name].is_linked
    if color is not None:
        c = tuple(color) + (1.0,) if len(color) == 3 else tuple(color)
        b.inputs['Base Color'].default_value = c
        m.diffuse_color = c
    if rough is not None:
        b.inputs['Roughness'].default_value = rough; m.roughness = rough
    if metal is not None:
        b.inputs['Metallic'].default_value = metal; m.metallic = metal
    if alpha is not None:
        b.inputs['Alpha'].default_value = alpha
        m.diffuse_color = tuple(m.diffuse_color[:3]) + (alpha,)
    if emit is not None:
        b.inputs['Emission Color'].default_value = tuple(emit) + (1.0,)
    if strength is not None:
        b.inputs['Emission Strength'].default_value = strength
    if spec is not None:
        b.inputs['Specular IOR Level'].default_value = spec
    return m

def srgb(hexs):
    hexs = hexs.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(hexs[i:i+2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return tuple(out)

def get_mat(name, **kw):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    return set_principled(m, **kw)


def fsurf(x, z, inset=0.0):
    """Outer front surface y at (x,z), handling the corner arc."""
    h = hw(z, inset); cx = h - RCF; ax = abs(x)
    if ax <= cx: return front_y(ax, z, inset)
    cy = front_y(cx, z, inset) - RCF
    d = min(ax - cx, RCF * .999)
    return cy + math.sqrt(RCF * RCF - d * d)

def rsurf(x, z, inset=0.0):
    h = hw(z, inset); cx = h - RCR; ax = abs(x)
    if ax <= cx: return rear_y(ax, z, inset)
    cy = rear_y(cx, z, inset) + RCR
    d = min(ax - cx, RCR * .999)
    return cy - math.sqrt(RCR * RCR - d * d)

def seal_side(b, y0, y1, z0, z1, r, sx, m='Rubber', seg=3, w_out=.018, w_in=.012, lip=.007, deep=.03):
    """Rubber gasket around a side opening: flange, raised lip, drop into the reveal."""
    rings = [(w_out, .001), (0.0, lip), (-w_in, -.001), (-w_in, -deep)]
    polys = [rrect(y0 - d, y1 + d, z0 - d, z1 + d, max(r + d, .006), seg) for d, _ in rings]
    n = len(polys[0]); base = []
    for poly, (d, off) in zip(polys, rings):
        for yy, zz in poly:
            base.append((sx * (hw(zz) + off), yy, zz))
    faces = []
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            q = (k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i)
            faces.append(q if sx > 0 else q[::-1])
    b.add(base, faces, m)

def seal_end(b, a0, a1, z0, z1, r, surf, sy, m='Rubber', seg=4, w_out=.02, w_in=.014, lip=.008, deep=.03):
    """Gasket around an opening on the front (sy=+1) or rear (sy=-1) face."""
    rings = [(w_out, .001), (0.0, lip), (-w_in, -.001), (-w_in, -deep)]
    polys = [rrect(a0 - d, a1 + d, z0 - d, z1 + d, max(r + d, .006), seg) for d, _ in rings]
    n = len(polys[0]); base = []
    for poly, (d, off) in zip(polys, rings):
        for xx, zz in poly:
            base.append((xx, surf(xx, zz) + sy * off, zz))
    faces = []
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            q = (k * n + i, (k + 1) * n + i, (k + 1) * n + j, k * n + j)
            faces.append(q if sy > 0 else q[::-1])
    b.add(base, faces, m)

def side_pane(b, y0, y1, z0, z1, r, sx, inset, m, seg=3):
    poly = rrect(y0, y1, z0, z1, r, seg)
    v = [(sx * (hw(zz) - inset), yy, zz) for yy, zz in poly]
    f = [tuple(range(len(v))) if sx > 0 else tuple(range(len(v) - 1, -1, -1))]
    b.add(v, f, m)

def grid_end(b, a0, a1, z0, z1, r, surf, sy, inset, m, nx=14, nz=6):
    """Curved pane on front/rear face with rounded corners (columns clip against corners)."""
    xs = [a0 + (a1 - a0) * i / nx for i in range(nx + 1)]
    # add columns inside the corner radius for smooth rounding
    extra = []
    for k in (.3, .7, .95):
        extra += [a0 + r * (1 - k), a1 - r * (1 - k)]
    xs = sorted(set([round(x, 5) for x in xs + extra]))
    verts, faces = [], []
    for x in xs:
        dx = max(0.0, abs(x - .5 * (a0 + a1)) - (.5 * (a1 - a0) - r))
        d = r - math.sqrt(max(0.0, r * r - dx * dx))
        zl, zh = z0 + d, z1 - d
        for j in range(nz + 1):
            z = zl + (zh - zl) * j / nz
            verts.append((x, surf(x, z) - sy * inset, z))
    cn = nz + 1
    for i in range(len(xs) - 1):
        for j in range(nz):
            q = (i * cn + j, (i + 1) * cn + j, (i + 1) * cn + j + 1, i * cn + j + 1)
            faces.append(q[::-1] if sy > 0 else q)
    b.add(verts, faces, m)


# ---------- atlas layout (pixels, origin top-left, 1024 square)
ATLAS = 1024
ATLAS_PATH = W + '/textures/iett_bus_atlas.png'
ELEV = {
 'RIGHT': (0, 0, 1024, 282),
 'LEFT': (0, 282, 1024, 564),
 'FRONT': (0, 564, 220, 846),
 'REAR': (220, 564, 440, 846),
 'TOP': (440, 564, 1024, 689),
}
EL_L, EL_W, EL_H = 12.10, 2.60, 3.333
SWATCH_NAMES = ['yellow', 'white', 'black', 'grey', 'plate', 'wall', 'floor', 'ceil', 'seat', 'shell', 'pole', 'red', 'amber', 'lampw', 'chrome', 'blue']
SWATCH_HEX = dict(yellow='FFD800', white='F2F2EE', black='101113', grey='8E9296', plate='0E1114', wall='74777B', floor='3A3D42',
                  ceil='A9ABAD', seat='2E3B55', shell='2A2C30', pole='E9B400', red='C40E0E', amber='F07A10', lampw='FFF6DF', chrome='E2E4E6', blue='0B3F9E')
SWATCH_PX = {n: (440 + 32 * i, 689, 472 + 32 * i, 721) for i, n in enumerate(SWATCH_NAMES)}
CELL = {
 'CHECK': (444, 725, 764, 805),
 'FLEET_Y': (770, 725, 900, 765),
 'FLEET_B': (770, 770, 900, 810),
 'ACC': (905, 725, 985, 805),
 'LOGO_Y': (4, 850, 484, 938),
 'LOGO_B': (490, 850, 970, 938),
 'LED_F': (4, 944, 472, 1020),
 'LED_S': (490, 944, 680, 1020),
 'PLATE': (686, 944, 966, 1004),
}

def px_uv(px, py):
    return (px / ATLAS, 1.0 - py / ATLAS)

def swatch_uv(name):
    a, b, c, d = SWATCH_PX[name]
    return px_uv(.5 * (a + c), .5 * (b + d))

def cell_uv(name, fu, fv, inset=1.5):
    """fu, fv in 0..1, fv up. Returns atlas uv."""
    a, b, c, d = CELL[name]
    a += inset; c -= inset; b += inset; d -= inset
    return px_uv(a + (c - a) * fu, d - (d - b) * fv)

def elev_uv(co, n):
    """Box-project a surface point into the baked elevation cells."""
    ax, ay, az = abs(n[0]), abs(n[1]), abs(n[2])
    x, y, z = co
    if az >= ax and az >= ay:
        if n[2] < 0: return swatch_uv('black')
        a, b, c, d = ELEV['TOP']
        return px_uv(a + (y + EL_L / 2) / EL_L * (c - a), b + (x + EL_W / 2) / EL_W * (d - b))
    if ax >= ay:
        a, b, c, d = ELEV['RIGHT'] if n[0] > 0 else ELEV['LEFT']
        t = (y + EL_L / 2) / EL_L if n[0] > 0 else (EL_L / 2 - y) / EL_L
        return px_uv(a + t * (c - a), d - z / EL_H * (d - b))
    a, b, c, d = ELEV['FRONT'] if n[1] > 0 else ELEV['REAR']
    t = (EL_W / 2 - x) / EL_W if n[1] > 0 else (x + EL_W / 2) / EL_W
    return px_uv(a + t * (c - a), d - z / EL_H * (d - b))

class UVBuilder:
    """Quads/tris with explicit per-loop UV and a material name per face."""
    def __init__(self):
        self.v = []; self.f = []; self.u = []; self.m = []
    def add(self, pts, uvs, m):
        n = len(self.v)
        self.v.extend(tuple(p) for p in pts)
        self.f.append(tuple(range(n, n + len(pts))))
        self.u.append(list(uvs)); self.m.append(m)
    def build(self, name, collection):
        names = []
        for m in self.m:
            if m not in names: names.append(m)
        o = new_obj(name, self.v, self.f, names, collection, [names.index(m) for m in self.m])
        uvl = o.data.uv_layers.new(name='UVMap')
        i = 0
        for p, uvs in zip(o.data.polygons, self.u):
            for li, uv in zip(p.loop_indices, uvs):
                uvl.data[li].uv = uv
        return o

def atlas_mat(name, rough=.3, metal=0.0, emission=False, strength=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == 'TEX_IMAGE': nt.nodes.remove(n)
    img = bpy.data.images.get('iett_bus_atlas.png')
    if img is None:
        img = bpy.data.images.load(ATLAS_PATH)
    img.filepath = '//textures/iett_bus_atlas.png'
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Linear'; t.location = (-400, 200)
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if emission:
        nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = strength
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    m.roughness = rough; m.metallic = metal
    return m
