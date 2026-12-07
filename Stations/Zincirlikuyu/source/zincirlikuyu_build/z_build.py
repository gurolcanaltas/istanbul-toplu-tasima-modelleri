# Runs in Blender (live or -b): exec(open(.../z_build.py).read()). Rebuilds collections ZK_LOD0 and ZK_LOD1 from export/zincirlikuyu_network.json.
# Blender frame = station local L: X east, Y north, Z up, metres. No reference pixel enters this file.
import bpy, json, math, os, sys, importlib
from mathutils.geometry import tessellate_polygon
from mathutils import Vector
W = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
sys.path.insert(0, W + '/zincirlikuyu_build')
import z_frame as ZF; importlib.reload(ZF)
NET = json.load(open(W + '/export/zincirlikuyu_network.json'))
UVC = json.load(open(W + '/textures/zincirlikuyu_atlas.json'))
DECK = NET['deck']
PIE = NET['pieces']
def F2(px, py): return ZF.frame_to_local(px, py, 2.0)  # 2x overlay pixel to L
AZ = math.radians(21.8)
AX = (math.sin(AZ), math.cos(AZ))   # Büyükdere axis, towards NNE
NR = (math.cos(AZ), -math.sin(AZ))  # its right-hand normal, towards ESE
MATS = ['ZK_Asphalt', 'ZK_LaneMark', 'ZK_Concrete', 'ZK_Steel', 'ZK_Glass', 'ZK_Green', 'ZK_Lamp', 'ZK_Sign']
def make_materials():
    img = bpy.data.images.load(W + '/textures/zincirlikuyu_atlas.png', check_existing=True)
    asp = bpy.data.images.load(W + '/textures/asphalt_03_2k/asphalt_03_diff_2k.jpg', check_existing=True)
    for name in MATS:
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'): nt.nodes.remove(n)
        p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        p.inputs['Roughness'].default_value = .85
        p.inputs['Alpha'].default_value = 1
        m.surface_render_method = 'DITHERED'
        if name == 'ZK_Asphalt':
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = asp; nt.links.new(t.outputs[0], p.inputs['Base Color'])
            p.inputs['Alpha'].default_value = .82; m.surface_render_method = 'BLENDED'
        elif name == 'ZK_Glass':
            p.inputs['Base Color'].default_value = (.05, .09, .12, 1); p.inputs['Roughness'].default_value = .12
            p.inputs['Alpha'].default_value = .38; m.surface_render_method = 'BLENDED'; m.use_backface_culling = False
        else:
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Closest'; nt.links.new(t.outputs[0], p.inputs['Base Color'])
            if name == 'ZK_Lamp':
                nt.links.new(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 2.5
class MB:
    def __init__(s): s.b = {m: dict(v=[], f=[], uv=[]) for m in MATS}
    def face(s, m, pts, uv=None, cell=None):
        B = s.b[m]; base = len(B['v'])
        B['v'] += [tuple(p) for p in pts]; B['f'].append(tuple(range(base, base + len(pts))))
        if uv is None: uv = [UVC[cell] if cell else (0, 0)] * len(pts)
        B['uv'] += [tuple(u) for u in uv]
    def tris(s, m=None): return sum(sum(len(f) - 2 for f in B['f']) for k, B in s.b.items() if m in (None, k))
    def box(s, m, cell, c, size, rot=0, zb=None):
        "c = centre xy + z base, size = wx, wy, h, rot radians CCW."
        x, y, z = c; a, b, h = size[0] / 2, size[1] / 2, size[2]; ca, sa = math.cos(rot), math.sin(rot)
        P = [(x + i * a * ca - j * b * sa, y + i * a * sa + j * b * ca) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            p, q = P[i], P[(i + 1) % 4]
            s.face(m, [(*p, z), (*q, z), (*q, z + h), (*p, z + h)], cell=cell)
        s.face(m, [(*p, z + h) for p in P], cell=cell)
        return P
    def beam(s, m, cell, a, b, w, h, cap=False):
        "Prism along a->b (3D), w across horizontally, h vertical, centred on the line; 4 sides."
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L * w / 2, dx / L * w / 2
        A = [(a[0] + nx, a[1] + ny, a[2] - h / 2), (a[0] - nx, a[1] - ny, a[2] - h / 2), (a[0] - nx, a[1] - ny, a[2] + h / 2), (a[0] + nx, a[1] + ny, a[2] + h / 2)]
        B = [(b[0] + nx, b[1] + ny, b[2] - h / 2), (b[0] - nx, b[1] - ny, b[2] - h / 2), (b[0] - nx, b[1] - ny, b[2] + h / 2), (b[0] + nx, b[1] + ny, b[2] + h / 2)]
        for i in range(4):
            j = (i + 1) % 4
            s.face(m, [B[i], A[i], A[j], B[j]], cell=cell)
        if cap:
            s.face(m, A[::-1], cell=cell); s.face(m, B, cell=cell)
    def poly(s, m, cell, pts, z, asphalt=False):
        "Flat polygon, tessellated, up facing."
        P = [Vector((p[0], p[1], 0)) for p in pts]
        area = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        if area < 0: pts = pts[::-1]; P = P[::-1]
        for t in tessellate_polygon([P]):
            q = [(pts[i][0], pts[i][1], z) for i in t]
            ar = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0])
            if ar < 0: q = q[::-1]
            if asphalt: s.face(m, q, uv=[(a[0] / 2.05, a[1] / 2.05) for a in q])
            else: s.face(m, q, cell=cell)
    def tree(s, x, y, z, r, cell, lod):
        s.box('ZK_Green', 'trunk', (x, y, z), (.5, .5, r * .9))
        zc = z + r * 1.5
        if lod:
            P = [(x + r * math.cos(k * 2.094), y + r * math.sin(k * 2.094), z + r * .7) for k in range(3)]; T = (x, y, z + r * 2.4)
            for k in range(3): s.face('ZK_Green', [P[k], P[(k + 1) % 3], T], cell=cell)
            return
        V = [(0, 0, 1)] + [(math.cos(k * 1.2566) * .9, math.sin(k * 1.2566) * .9, .45) for k in range(5)] + [(math.cos(k * 1.2566 + .628) * .9, math.sin(k * 1.2566 + .628) * .9, -.45) for k in range(5)] + [(0, 0, -1)]
        Q = lambda i: (x + V[i][0] * r, y + V[i][1] * r, zc + V[i][2] * r)
        for k in range(5):
            a, b = 1 + k, 1 + (k + 1) % 5; c, d = 6 + k, 6 + (k + 1) % 5
            s.face('ZK_Green', [Q(0), Q(a), Q(b)], cell=cell); s.face('ZK_Green', [Q(a), Q(c), Q(b)], cell=cell)
            s.face('ZK_Green', [Q(b), Q(c), Q(d)], cell=cell); s.face('ZK_Green', [Q(11), Q(d), Q(c)], cell=cell)
def simplify(pts, ang=3.5, gap=10):
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a = out[-1]; b = pts[i]; c = pts[i + 1]
        d1 = math.atan2(b[1] - a[1], b[0] - a[0]); d2 = math.atan2(c[1] - b[1], c[0] - b[0])
        if abs((d2 - d1 + math.pi) % (2 * math.pi) - math.pi) > math.radians(ang) or math.dist(a[:2], b[:2]) >= gap or abs((c[2] - b[2]) - (b[2] - a[2]) * math.dist(c[:2], b[:2]) / max(math.dist(a[:2], b[:2]), .1)) > .06:
            out.append(b)
    out.append(pts[-1]); return out
def normals(p):
    n = len(p); o = []
    for i in range(n):
        a, b = p[max(0, i - 1)], p[min(n - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
        o.append((dy / L, -dx / L))   # right of travel
    return o
def side(p, off, dz=0):
    "Offset by off to the right of travel, z + dz."
    N = normals(p)
    return [(q[0] + n[0] * off, q[1] + n[1] * off, q[2] + dz) for q, n in zip(p, N)]
def rib(mb, m, p, wl, wr, dz=0, cell=None):
    N = normals(p); s = 0
    for i in range(len(p) - 1):
        a, b, n1, n2 = p[i], p[i + 1], N[i], N[i + 1]; L = math.dist(a[:2], b[:2])
        Q = [(a[0] - n1[0] * wl, a[1] - n1[1] * wl, a[2] + dz), (a[0] + n1[0] * wr, a[1] + n1[1] * wr, a[2] + dz), (b[0] + n2[0] * wr, b[1] + n2[1] * wr, b[2] + dz), (b[0] - n2[0] * wl, b[1] - n2[1] * wl, b[2] + dz)]
        if cell: mb.face(m, Q, cell=cell)
        else: mb.face(m, Q, uv=[(-wl / 2.05, s / 2.05), (wr / 2.05, s / 2.05), (wr / 2.05, (s + L) / 2.05), (-wl / 2.05, (s + L) / 2.05)])
        s += L
def line_parts(p, length_on, length_off, start=0):
    "Cut p into dash polylines (lists of points)."
    pr = []; s = 0; on = True; left = start or length_on; cur = [p[0]]
    for a, b in zip(p, p[1:]):
        L = math.dist(a[:2], b[:2]); t = 0
        while t + left < L:
            t += left; q = tuple(a[i] + (b[i] - a[i]) * t / L for i in range(3))
            if on: cur.append(q); pr.append(cur)
            cur = [q]; on = not on; left = length_on if on else length_off
        left -= (L - t)
        if on: cur.append(b)
    if on and len(cur) > 1: pr.append(cur)
    return pr
def cut_piece(p, a=None, b=None):
    d = lambda q: min(range(len(p)), key=lambda i: math.dist(p[i][:2], q))
    i0 = d(a) if a else 0; i1 = d(b) if b else len(p) - 1
    return p[i0:i1 + 1]
def covered(x, y, z, me):
    "True when (x, y) lies inside another carriageway at about this level, so no barrier or edge line belongs there."
    for k, P in PIE.items():
        if k == me: continue
        rr = max(P['wl'], P['wr']) - .4; pts = P['pts']
        if not any(abs(q[2] - z) < 1.3 and abs(q[0] - x) < rr and abs(q[1] - y) < rr and math.hypot(q[0] - x, q[1] - y) < rr for q in pts): continue
        return True
    return False
def wall(mb, m, cell, p, off, thick, ztop, zbot, me=None):
    "Solid wall along polyline, off right of travel. ztop(q)/zbot(q) give the heights. Both faces and the top."
    N = normals(p)
    for i in range(len(p) - 1):
        a, b, n1, n2 = p[i], p[i + 1], N[i], N[i + 1]
        if me and covered(a[0] + n1[0] * off, a[1] + n1[1] * off, a[2], me) and covered(b[0] + n2[0] * off, b[1] + n2[1] * off, b[2], me): continue
        ta, tb = ztop(a), ztop(b); ba, bb = zbot(a), zbot(b)
        if ta - ba < .02 and tb - bb < .02: continue
        for sgn in (-1, 1):
            o = off + sgn * thick / 2
            A = (a[0] + n1[0] * o, a[1] + n1[1] * o); B = (b[0] + n2[0] * o, b[1] + n2[1] * o)
            Q = [(*A, ba), (*B, bb), (*B, tb), (*A, ta)]
            mb.face(m, Q if sgn > 0 else Q[::-1], cell=cell)
        o1, o2 = off - thick / 2, off + thick / 2
        mb.face(m, [(a[0] + n1[0] * o1, a[1] + n1[1] * o1, ta), (a[0] + n1[0] * o2, a[1] + n1[1] * o2, ta), (b[0] + n2[0] * o2, b[1] + n2[1] * o2, tb), (b[0] + n2[0] * o1, b[1] + n2[1] * o1, tb)], cell=cell)
def stair(mb, a, b, width, lod, m='ZK_Concrete', cell='conc_mid', rails=True):
    "a, b 3D centre points. Solid flights."
    dz = abs(b[2] - a[2]); n = max(2, int(math.ceil(dz / .18))) if not lod else 1
    L = math.dist(a[:2], b[:2]); rot = math.atan2(b[1] - a[1], b[0] - a[0])
    if lod:
        mb.beam(m, cell, (a[0], a[1], a[2] - .2), (b[0], b[1], b[2] - .2), width, .4); return
    # keep steps coarse: one box every two risers at most 20 boxes
    n = min(n, 22)
    for i in range(n):
        t0 = i / n; t1 = (i + 1) / n
        c = (a[0] + (b[0] - a[0]) * (t0 + t1) / 2, a[1] + (b[1] - a[1]) * (t0 + t1) / 2, 0)
        top = a[2] + (b[2] - a[2]) * t0 if b[2] < a[2] else a[2] + (b[2] - a[2]) * t1
        mb.box(m, cell, (c[0], c[1], top - .28), (L / n + .02, width, .28), rot)
    mb.beam(m, 'conc_dark', (a[0], a[1], a[2] - .55), (b[0], b[1], b[2] - .55), width * .9, .5)
    if rails:
        nx, ny = -math.sin(rot) * width / 2, math.cos(rot) * width / 2
        for sg in (-1, 1):
            mb.beam('ZK_Steel', 'steel_light', (a[0] + nx * sg, a[1] + ny * sg, a[2] + 1.0), (b[0] + nx * sg, b[1] + ny * sg, b[2] + 1.0), .06, .06)
def sign(mb, c, rot, w, h, z):
    "Double-sided sign quad at centre c, normal facing rot+90deg."
    u0, v0, u1, v1 = UVC['sign']; ca, sa = math.cos(rot), math.sin(rot)
    A = (c[0] - ca * w / 2, c[1] - sa * w / 2); B = (c[0] + ca * w / 2, c[1] + sa * w / 2)
    nx, ny = -sa * .03, ca * .03  # the two faces sit 6 cm apart, a coplanar pair would fight
    mb.face('ZK_Sign', [(A[0] - nx, A[1] - ny, z), (B[0] - nx, B[1] - ny, z), (B[0] - nx, B[1] - ny, z + h), (A[0] - nx, A[1] - ny, z + h)], uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    mb.face('ZK_Sign', [(B[0] + nx, B[1] + ny, z), (A[0] + nx, A[1] + ny, z), (A[0] + nx, A[1] + ny, z + h), (B[0] + nx, B[1] + ny, z + h)], uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
def lamp(mb, x, y, z, lod, h=9.0, arm=None):
    if lod: return
    mb.box('ZK_Steel', 'steel_dark', (x, y, z), (.2, .2, h))
    if arm:
        ex, ey = x + arm[0], y + arm[1]
        mb.beam('ZK_Steel', 'steel_dark', (x, y, z + h), (ex, ey, z + h), .12, .12)
        mb.box('ZK_Lamp', 'lamp', (ex, ey, z + h - .12), (.8, .35, .1), math.atan2(arm[1], arm[0]))
    else:
        mb.box('ZK_Lamp', 'lamp', (x, y, z + h), (.7, .7, .18))
# ---- piers avoid what passes below
LOWS = [(k, PIE[k]) for k in ('low_e', 'low_w', 'low_se', 'wring', 'nring', 'sring', 'eout', 'inner', 'rise', 'tun')]
def clear_of_roads(x, y, zbelow=2.5):
    for k, P in LOWS:
        for q in P['pts'][::2]:
            if q[2] < zbelow and math.dist(q[:2], (x, y)) < max(P['wl'], P['wr']) + 2: return False
    for l in NET['trunk']:
        for a, b in zip(l, l[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dy * dy or 1
            t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / L2))
            if math.hypot(a[0] + dx * t - x, a[1] + dy * t - y) < 10.5: return False
    return True
def piers(mb, p, wl, wr, lod, every=26):
    N = normals(p); s = 0; nxt = every / 2
    for i in range(len(p) - 1):
        s += math.dist(p[i][:2], p[i + 1][:2])
        if s >= nxt and p[i][2] > 3:
            nxt = s + every
            for o in ((-wl * .6, wr * .6) if wl + wr > 11 else (0,)):
                x, y = p[i][0] + N[i][0] * o, p[i][1] + N[i][1] * o
                if clear_of_roads(x, y):
                    mb.box('ZK_Concrete', 'conc_mid', (x, y, 0), (1.6, 2.2, p[i][2] - .9), math.atan2(N[i][1], N[i][0]))
def build(lod):
    mb = MB(); L = lod
    ang, gap = (2.2, 8) if not L else (9, 26)
    Mk = 'ZK_LaneMark'
    # ---- road surfaces. Order = draw order: earlier wins the depth test, later overlap is rejected (no double alpha).
    order = ['deck_w', 'deck_e', 'j421', 'j420', 'app_w', 'wring', 'sring', 'nring', 'eout', 'inner', 'low_w', 'low_e', 'low_se', 'rise', 'tun', 'se_in']
    trims = {'low_se': (None, (81, -201)), 'se_in': ((122, -154), None)}
    SP = {}
    for idx, k in enumerate(order):
        P = PIE[k]; raw = [tuple(q) for q in P['pts']]
        if k in trims: raw = cut_piece(raw, *trims[k])
        pts = simplify(raw, ang, gap)
        SP[k] = (pts, raw, P)
        dz = .012 * (len(order) - idx) + .03
        rib(mb, 'ZK_Asphalt', pts, P['wl'], P['wr'], dz)
    TOP = lambda q: q[2]
    # ---- deck plates, hatch
    plates = {
     'H_s': [F2(1505, 690), F2(1596, 690), F2(1590, 880), F2(1552, 945), F2(1512, 965), F2(1496, 830)],
     'H_e': [F2(1505, 290), F2(1555, 305), F2(1600, 385), F2(1600, 505), F2(1500, 505)],
    }
    for name, poly in plates.items():
        mb.poly('ZK_Asphalt', None, poly, DECK + .025, asphalt=True)
        # edge fascia and parapet
        for a, b in zip(poly, poly[1:] + poly[:1]):
            mb.face('ZK_Concrete', [(*b, DECK - .9), (*a, DECK - .9), (*a, DECK), (*b, DECK)], cell='conc_mid')
            if not L: mb.beam('ZK_Steel', 'rail_blue', (*a, DECK + .75), (*b, DECK + .75), .1, .9)
    # ---- Büyükdere deck
    bc = F2(1265, 560); blen = 100; bw = 42
    bcz = [(bc[0] + AX[0] * s, bc[1] + AX[1] * s, z) for s, z in ((-110, 0), (-50, DECK), (50, DECK), (110, 0))]
    rib(mb, 'ZK_Asphalt', bcz, bw / 2, bw / 2, .03)
    for side_ in (-1, 1):
        o = side_ * bw / 2
        q = [(a[0] + NR[0] * o, a[1] + NR[1] * o, a[2]) for a in bcz]
        for a, b in zip(q, q[1:]):
            mb.face('ZK_Concrete', [(*b[:2], max(0, b[2] - .9)), (*a[:2], max(0, a[2] - .9)), (*a[:2], a[2]), (*b[:2], b[2])] if side_ > 0 else [(*a[:2], max(0, a[2] - .9)), (*b[:2], max(0, b[2] - .9)), (*b[:2], b[2]), (*a[:2], a[2])], cell='conc_mid')
    # underside
    a, b = bcz[1], bcz[2]
    mb.face('ZK_Concrete', [(a[0] + NR[0] * bw / 2, a[1] + NR[1] * bw / 2, DECK - .9), (a[0] - NR[0] * bw / 2, a[1] - NR[1] * bw / 2, DECK - .9), (b[0] - NR[0] * bw / 2, b[1] - NR[1] * bw / 2, DECK - .9), (b[0] + NR[0] * bw / 2, b[1] + NR[1] * bw / 2, DECK - .9)], cell='conc_dark')
    if not L:
        for lane in (-13, -9.5, -6, 6, 9.5, 13):
            q = [(a_[0] + NR[0] * lane, a_[1] + NR[1] * lane, a_[2] + .07) for a_ in bcz]
            for d in line_parts(q, 3, 6): rib(mb, Mk, d, .07, .07, cell='mark_white')
        for lane in (-16.5, 16.5, -1.2, 1.2):
            q = [(a_[0] + NR[0] * lane, a_[1] + NR[1] * lane, a_[2] + .07) for a_ in bcz]
            rib(mb, Mk, q, .08, .08, cell='mark_yellow' if abs(lane) < 2 else 'mark_white')
    q = [(a_[0], a_[1], a_[2] + .03) for a_ in bcz]
    wall(mb, 'ZK_Concrete', 'kerb', q, 0, .55, lambda r: r[2] + .9, lambda r: r[2])
    for s_ in (-40, -15, 15, 40):
        x, y = bc[0] + AX[0] * s_, bc[1] + AX[1] * s_
        lamp(mb, x, y, DECK + .9, L, 9, (NR[0] * 4, NR[1] * 4)); lamp(mb, x, y, DECK + .9, L, 9, (-NR[0] * 4, -NR[1] * 4))
    # Büyükdere piers: rows clear of the low roads and D100
    if True:
        for s_ in range(-44, 45, 22):
            for o in (-16, -6, 6, 16):
                x, y = bc[0] + AX[0] * s_ + NR[0] * o, bc[1] + AX[1] * s_ + NR[1] * o
                if clear_of_roads(x, y): mb.box('ZK_Concrete', 'conc_mid', (x, y, 0), (1.6, 1.6, DECK - .9), AZ)
    # soffit lamps
    if not L:
        for s_ in (-30, 0, 30):
            for o in (-12, 12):
                x, y = bc[0] + AX[0] * s_ + NR[0] * o, bc[1] + AX[1] * s_ + NR[1] * o
                mb.box('ZK_Lamp', 'lamp', (x, y, DECK - 1.02), (3.2, .35, .1), math.atan2(-AX[0], AX[1]))
    # ---- edges, barriers, skirts
    for k in order:
        pts, raw, P = SP[k]; wl, wr, kind = P['wl'], P['wr'], P['kind']
        below = lambda q: 0.0
        for o, th in ((-wl - .15, .3), (wr + .15, .3)):
            if kind in ('deck', 'approach'):
                # parapet above, fascia below
                wall(mb, 'ZK_Concrete', 'conc_light', pts, o, th if not L else .15, lambda q: q[2] + (1.0 if not L else .8), lambda q: q[2] - .95 if q[2] > 1.5 else q[2], me=k)
            elif kind == 'ramp':
                wall(mb, 'ZK_Concrete', 'conc_mid', pts, o, th if not L else .15, lambda q: q[2] + (.95 if not L else .8), lambda q: 0.0, me=k)
            elif kind == 'cut':
                wall(mb, 'ZK_Concrete', 'conc_mid', pts, o, th, lambda q: 0.9 if q[2] < -.25 else q[2], lambda q: q[2], me=k)
            elif not L:
                wall(mb, 'ZK_Concrete', 'kerb', pts, o, .22, lambda q: q[2] + .28, lambda q: q[2], me=k)
        if kind in ('deck', 'approach'):
            piers(mb, raw, wl, wr, L)
            # soffit plate
            if not L: rib(mb, 'ZK_Concrete', [(q[0], q[1], q[2] - .95) for q in pts][::-1], wr, wl, cell='conc_dark')
    # portal frames where the mapped tunnels start
    if not L:
        for q0, q1 in ((PIE['se_in']['pts'][-14], PIE['se_in']['pts'][-13]), (PIE['rise']['pts'][14], PIE['rise']['pts'][15])):
            dx, dy = q1[0] - q0[0], q1[1] - q0[1]; D = math.hypot(dx, dy) or 1; rx, ry = dy / D * 5.1, -dx / D * 5.1
            mb.beam('ZK_Concrete', 'conc_mid', (q0[0] - rx, q0[1] - ry, .55), (q0[0] + rx, q0[1] + ry, .55), 1.2, 1.3, cap=True)
    # roof over the short covered cuts
    if not L:
        cover = cut_piece([tuple(q) for q in PIE['tun']['pts']], (60, -25), None)
        rib(mb, 'ZK_Concrete', [(q[0], q[1], 0.05) for q in simplify(cover, 6, 14)], 4.8, 4.8, cell='conc_mid')
    # ---- marks
    if not L:
        for k in order:
            pts, raw, P = SP[k]; wl, wr, kind = P['wl'], P['wr'], P['kind']
            base = simplify(raw, 3, 8)
            col = 'mark_white' if kind in ('deck', 'approach') else 'mark_yellow'
            lift = .012 * (len(order) - order.index(k)) + .07
            for o in (-wl + .5, wr - .5):
                e = side(base, o); keep = [not covered(q[0], q[1], q[2], k) for q in e]; run = []
                for q, c_ in zip(e, keep):
                    if c_: run.append(q)
                    else:
                        if len(run) > 1: rib(mb, Mk, run, .08, .08, lift, cell=col)
                        run = []
                if len(run) > 1: rib(mb, Mk, run, .08, .08, lift, cell=col)
            if kind in ('deck',) and k in ('deck_w', 'deck_e'):
                for d in line_parts(raw, .5, 2.5): rib(mb, Mk, d, .55, .55, lift, cell='mark_white')
            elif kind in ('ramp', 'low', 'approach'):
                for d in line_parts(raw, 3, 6): rib(mb, Mk, d, .07, .07, lift, cell='mark_white')
            # travel arrows, one per 40 m, on a lane
            s = 14; acc = 0; lane = (wr - wl) / 2 + 2 if (wl + wr) > 8 else 0
            for a, b in zip(raw, raw[1:]):
                acc += math.dist(a[:2], b[:2])
                if acc >= s and k != 'app_w':
                    s = acc + 40
                    dx, dy = b[0] - a[0], b[1] - a[1]; D = math.hypot(dx, dy) or 1; ux, uy = dx / D, dy / D; rx, ry = uy, -ux
                    c = (a[0] + rx * lane, a[1] + ry * lane); z = a[2] + lift
                    P3 = lambda f, r: (c[0] + ux * f + rx * r, c[1] + uy * f + ry * r, z)
                    mb.face(Mk, [P3(1.5, 0), P3(-.3, -.6), P3(-.3, .6)], cell='mark_white')
                    mb.face(Mk, [P3(-.3, -.18), P3(-2.2, -.18), P3(-2.2, .18), P3(-.3, .18)][::-1], cell='mark_white')
    # hatch stripes, both LODs (they read from the air)
    def stripes(poly, angle, spacing, width, z, cell='mark_white', step=1):
        ca, sa = math.cos(angle), math.sin(angle)
        uv = [(p[0] * ca + p[1] * sa, -p[0] * sa + p[1] * ca) for p in poly]
        vmin, vmax = min(q[1] for q in uv), max(q[1] for q in uv)
        v = vmin + spacing / 2; n = 0
        while v < vmax:
            xs = []
            for (a, b) in zip(uv, uv[1:] + uv[:1]):
                if (a[1] - v) * (b[1] - v) < 0: xs.append(a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]))
            xs.sort()
            for x0, x1 in zip(xs[::2], xs[1::2]):
                x0 += .3; x1 -= .3
                if x1 <= x0: continue
                Q = [(x0, v - width / 2), (x1, v - width / 2), (x1, v + width / 2), (x0, v + width / 2)]
                mb.face(Mk, [(a * ca - b * sa, a * sa + b * ca, z) for a, b in Q], cell=cell)
            v += spacing
    stripes(plates['H_s'], math.radians(23), 3.2, .6, DECK + .07)
    stripes(plates['H_e'], math.radians(113), 3.2, .6, DECK + .07)
    # ---- islands
    def island(ring, off, extra=()):
        p = [tuple(q) for q in PIE[ring]['pts']]
        o = side(p, off)
        return [(a[0], a[1]) for a in simplify(o, 8, 14)] + list(extra)
    isl = {'N': island('nring', 9.3), 'S': island('sring', 9.3), 'W': island('wring', 3.8), 'E': island('inner', 3.8)}
    for k, pl in isl.items(): mb.poly('ZK_Green', 'grass', pl, .14)
    # plazas
    wp = [F2(700, 770), F2(745, 700), F2(860, 690), F2(960, 770), F2(965, 820), F2(885, 860), F2(800, 830), F2(735, 880)]
    ep = [F2(1560, 240), F2(1622, 175), F2(1712, 195), F2(1735, 255), F2(1650, 300), F2(1590, 290)]
    mb.poly('ZK_Concrete', 'plaza', wp, .2); mb.poly('ZK_Concrete', 'plaza', ep, .2)
    # ---- platforms: raised strip beside the bus lane, on the bus's right
    def platform(name, width, canopy_from, canopy_to):
        p = [tuple(q) for q in NET[name]]
        p0 = [(q[0], q[1], max(0, q[2]) + .28) for q in p]; s = simplify(p0, 5, 12)
        rib(mb, 'ZK_Concrete', s, width / 2, width / 2, cell='plaza')
        wall(mb, 'ZK_Concrete', 'kerb', s, width / 2, .12, lambda q: q[2], lambda q: 0.05)
        wall(mb, 'ZK_Concrete', 'kerb', s, -width / 2, .12, lambda q: q[2], lambda q: 0.05)
        # yellow tactile edge on the bus side (left of the offset curve's travel)
        if not L: rib(mb, Mk, side(s, -(width / 2 - .45)), .22, .22, .03, cell='mark_yellow')
        # glazed canopy
        c = cut_piece(p0, canopy_from, canopy_to); c = simplify(c, 8, 8)
        h = 3.3
        N = normals(c)
        for i in range(len(c) - 1):
            a, b, n1, n2 = c[i], c[i + 1], N[i], N[i + 1]
            hw = width / 2 + .1
            mb.face('ZK_Glass', [(a[0] - n1[0] * hw, a[1] - n1[1] * hw, a[2] + h), (a[0] + n1[0] * hw, a[1] + n1[1] * hw, a[2] + h), (b[0] + n2[0] * hw, b[1] + n2[1] * hw, b[2] + h), (b[0] - n2[0] * hw, b[1] - n2[1] * hw, b[2] + h)])
            if not L or i % 2 == 0:
                for o in (-hw, hw):
                    mb.beam('ZK_Steel', 'steel_dark', (a[0] + n1[0] * o, a[1] + n1[1] * o, a[2] + h), (b[0] + n2[0] * o, b[1] + n2[1] * o, b[2] + h), .14, .14)
            if i % 2 == 0:
                mb.box('ZK_Steel', 'steel_dark', (a[0], a[1], a[2]), (.22, .22, h - .05))
                mb.beam('ZK_Steel', 'steel_dark', (a[0] - n1[0] * hw, a[1] - n1[1] * hw, a[2] + h), (a[0] + n1[0] * hw, a[1] + n1[1] * hw, a[2] + h), .1, .14)
            if not L and i % 3 == 1:
                mb.box('ZK_Lamp', 'lamp', ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, a[2] + h - .22), (min(4, math.dist(a[:2], b[:2]) * .7), .22, .06), math.atan2(b[1] - a[1], b[0] - a[0]))
        if not L:
            m0 = c[len(c) // 2]; ro = math.atan2(N[len(c) // 2][0], -N[len(c) // 2][1])
            sign(mb, (m0[0], m0[1]), ro, 4.4, .75, m0[2] + 2.3)
            for q in c[::4]:
                mb.box('ZK_Steel', 'steel_light', (q[0], q[1] + .9, q[2]), (1.6, .35, .5))  # benches
        return c
    platform('platform_west', 4.4, (-133, -10), (-100, -6))
    platform('platform_east', 4.4, None, None)
    # ---- galleries beside Büyükdere: covered walkway at deck level
    gals = {'W': (F2(1120, 340), F2(1120, 775)), 'E': (F2(1405, 395), F2(1405, 835))}
    pw = [tuple(q) for q in NET['platform_west']]
    def gallery(a, b, lod):
        z = DECK + .3; w = 5.0
        A = (a[0], a[1], z); B = (b[0], b[1], z)
        mb.box('ZK_Concrete', 'tile_dark', ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, DECK - .3), (w, math.dist(a, b), .6), math.atan2(b[1] - a[1], b[0] - a[0]) - math.pi / 2)
        rib(mb, 'ZK_Glass', [(a[0], a[1], z + 3.2), (b[0], b[1], z + 3.2)], w / 2 + .2, w / 2 + .2)
        L_ = math.dist(a, b); n = max(1, int(L_ / 6)); ux, uy = (b[0] - a[0]) / L_, (b[1] - a[1]) / L_; rx, ry = uy, -ux
        for sg in (-1, 1):
            o = sg * (w / 2 + .1)
            mb.beam('ZK_Steel', 'steel_dark', (a[0] + rx * o, a[1] + ry * o, z + 3.2), (b[0] + rx * o, b[1] + ry * o, z + 3.2), .16, .16)
            mb.beam('ZK_Steel', 'steel_light' if not lod else 'steel_dark', (a[0] + rx * o, a[1] + ry * o, z + .95), (b[0] + rx * o, b[1] + ry * o, z + .95), .08, .9 if lod else .12)
            for k in range(n + 1):
                x, y = a[0] + ux * L_ * k / n + rx * o, a[1] + uy * L_ * k / n + ry * o
                if lod and k % 2: continue
                mb.box('ZK_Steel', 'steel_dark', (x, y, z), (.2, .2, 3.2))
        if not lod:
            for k in range(1, n, 2):
                x, y = a[0] + ux * L_ * k / n, a[1] + uy * L_ * k / n
                mb.box('ZK_Lamp', 'lamp', (x, y, z + 3.05), (.22, 3.0, .06), math.atan2(uy, ux) - math.pi / 2 + math.pi / 2)
            sign(mb, (a[0] + rx * 0, a[1] + ry * 0), math.atan2(ry, rx), 4.4, .75, z + 2.3)
    for k, (a, b) in gals.items():
        gallery(a, b, L)
        # stair down to the platform on the low level at the south end, stair to the street at the north end
        ux, uy = (b[0] - a[0]), (b[1] - a[1]); D = math.hypot(ux, uy); ux /= D; uy /= D
        st = (b[0] + ux * 2, b[1] + uy * 2, DECK + .3); en = (b[0] + ux * 15, b[1] + uy * 15, .28)
        stair(mb, st, en, 3.0, L)
        st = (a[0] - ux * 2, a[1] - uy * 2, DECK + .3); en = (a[0] - ux * 15, a[1] - uy * 15, .12)
        stair(mb, st, en, 3.0, L)
    # ---- NW pedestrian bridge to the west plaza (the pale diagonal in the frames)
    a, b = F2(590, 490), F2(895, 700)
    zf = 6.2
    A3 = (a[0], a[1], zf); B3 = (b[0], b[1], zf)
    mb.beam('ZK_Concrete', 'conc_light', (a[0], a[1], zf - .25), (b[0], b[1], zf - .25), 4.5, .5, cap=True)
    if not L:
        L_ = math.dist(a, b); ux, uy = (b[0] - a[0]) / L_, (b[1] - a[1]) / L_; rx, ry = uy, -ux
        for sg in (-1, 1):
            o = sg * 2.15
            mb.beam('ZK_Steel', 'steel_light', (a[0] + rx * o, a[1] + ry * o, zf + 1.05), (b[0] + rx * o, b[1] + ry * o, zf + 1.05), .07, .07)
            for k in range(0, 11):
                x, y = a[0] + ux * L_ * k / 10 + rx * o, a[1] + uy * L_ * k / 10 + ry * o
                mb.box('ZK_Steel', 'steel_dark', (x, y, zf), (.1, .1, 1.05))
    for k in range(5):
        x, y = a[0] + (b[0] - a[0]) * (k + .5) / 5, a[1] + (b[1] - a[1]) * (k + .5) / 5
        if clear_of_roads(x, y, 8): mb.box('ZK_Concrete', 'conc_mid', (x, y, 0), (1.3, 1.3, zf - .5))
    ux, uy = (b[0] - a[0]), (b[1] - a[1]); D = math.hypot(ux, uy); ux /= D; uy /= D
    stair(mb, B3, (b[0] + ux * 10.5, b[1] + uy * 10.5, .2), 3.4, L)
    stair(mb, A3, (a[0] - ux * 10.5, a[1] - uy * 10.5, .05), 3.4, L)
    # ---- footbridge from the street to the east platform end (OSM 45,-43 to 22,-12)
    pe = [tuple(q) for q in NET['platform_east']]
    a, b = (47, -46), pe[-1]
    zf = 6.2; L_ = math.dist(a, b[:2])
    mb.beam('ZK_Concrete', 'conc_light', (a[0], a[1], zf - .25), (b[0], b[1], zf - .25), 3.2, .5, cap=True)
    ux, uy = (b[0] - a[0]) / L_, (b[1] - a[1]) / L_; rx, ry = uy, -ux
    if not L:
        for sg in (-1, 1):
            mb.beam('ZK_Steel', 'steel_light', (a[0] + rx * sg * 1.5, a[1] + ry * sg * 1.5, zf + 1.05), (b[0] + rx * sg * 1.5, b[1] + ry * sg * 1.5, zf + 1.05), .07, .07)
    stair(mb, (b[0], b[1], zf), (b[0] + ux * 10, b[1] + uy * 10, .28), 3.0, L)
    stair(mb, (a[0], a[1], zf), (a[0] - ux * 10, a[1] - uy * 10, .05), 3.0, L)
    # ---- service buildings
    def bld(px, py, w_px, d_px, rot_deg, h, z0=.2, roof='roof_white', walls='facade', frame=None):
        c = F2(px, py); w = w_px * .16; d = d_px * .16; rot = math.radians(-21.8 + rot_deg)
        mb.box('ZK_Concrete', walls, (c[0], c[1], z0), (w, d, h), rot)
        mb.box('ZK_Concrete', roof, (c[0], c[1], z0 + h), (w + .5, d + .5, .18), rot)
        if not L:
            ca, sa = math.cos(rot), math.sin(rot)
            for sg in (-1, 1):
                x, y = c[0] + (-sa) * (d / 2 + .02) * sg, c[1] + ca * (d / 2 + .02) * sg
                mb.box('ZK_Concrete', 'facade_glass', (x, y, z0 + .4), (w * .8, .05, h * .6), rot)
            if frame:
                mb.box('ZK_Concrete', frame, (c[0], c[1], z0 + h + .18), (w + .5, d + .5, .25), rot)
                mb.box('ZK_Concrete', 'roof_white', (c[0], c[1], z0 + h + .43), (w - 1, d - 1, .06), rot)
        return c
    bld(1585, 440, 40, 130, 0, 3.6, z0=DECK + .05)     # long white hall on the deck plate
    bld(1660, 240, 70, 40, -30, 3.2)                   # east plaza kiosk
    bld(1650, 335, 90, 35, -28, 3.4)                   # east island hall
    bld(930, 800, 110, 40, -40, 3.4, z0=.25)           # west plaza canopy hall
    bld(770, 855, 70, 40, -18, 3.2, z0=.25)            # west kiosk
    bld(950, 938, 60, 110, 0, 4.0, z0=.2, roof='plaza', walls='conc_light', frame='frame_red')  # pavilion, red frame
    c = F2(1590, 440); sign(mb, (c[0] + NR[0] * 3.5, c[1] + NR[1] * 3.5), AZ + math.pi / 2, 6.6, 1.1, DECK + 2.5)
    # pits with stairs down from the island levels (dark boxes, read as stair wells)
    for px, py, w, d, rot in ((860, 745, 70, 45, -20), (1612, 905, 55, 28, 25), (1640, 395, 45, 26, -30)):
        c = F2(px, py); mb.box('ZK_Concrete', 'pit', (c[0], c[1], .15), (w * .16, d * .16, .08), math.radians(rot - 21.8))
        if not L:
            ca, sa = math.cos(math.radians(rot - 21.8)), math.sin(math.radians(rot - 21.8))
            hw, hd = w * .08, d * .08
            for sx, sy, lx, ly in ((0, hd, w * .16, .15), (0, -hd, w * .16, .15), (hw, 0, .15, d * .16), (-hw, 0, .15, d * .16)):
                mb.box('ZK_Steel', 'steel_dark', (c[0] + sx * ca - sy * sa, c[1] + sx * sa + sy * ca, .15), (lx, ly, 1.0), math.radians(rot - 21.8))
    # domes and mast at the S island
    c = F2(1566, 925)
    for ox in (-1.7, 1.7):
        # low hexagonal dome
        cx, cy = c[0] + ox, c[1]; r = 1.5; n = 6 if not L else 4
        T = (cx, cy, 2.0)
        for i in range(n):
            P1 = (cx + r * math.cos(i * 2 * math.pi / n), cy + r * math.sin(i * 2 * math.pi / n), .15); P2 = (cx + r * math.cos((i + 1) * 2 * math.pi / n), cy + r * math.sin((i + 1) * 2 * math.pi / n), .15)
            mb.face('ZK_Concrete', [P1, P2, T], cell='dome')
    # mast lights
    for px, py in ((905, 140), (1640, 905), (1700, 420), (770, 800)):
        c = F2(px, py); lamp(mb, c[0], c[1], .15, L, 14)
    for k, every in (('deck_w', 28), ('deck_e', 28), ('nring', 30), ('sring', 30), ('wring', 40), ('eout', 40)):
        raw = SP[k][1]; N = normals(raw); o = PIE[k]['wr'] + .4 if k in ('sring', 'nring', 'wring') else -(PIE[k]['wl'] + .4)
        s = 0; nxt = 10
        for i in range(len(raw) - 1):
            s += math.dist(raw[i][:2], raw[i + 1][:2])
            if s > nxt:
                nxt = s + every
                x, y = raw[i][0] + N[i][0] * o, raw[i][1] + N[i][1] * o
                sg = 1 if o < 0 else -1
                lamp(mb, x, y, raw[i][2], L, 8, (N[i][0] * sg * 2.5, N[i][1] * sg * 2.5))
    # planting
    def scatter(poly, n, seed, rmin, rmax, cell_a='tree_a', cell_b='tree_b'):
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]; import random; rnd = random.Random(seed); c = 0; tries = 0
        def inside(x, y):
            f = False
            for (a, b) in zip(poly, poly[1:] + poly[:1]):
                if (a[1] > y) != (b[1] > y) and x < a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]): f = not f
            return f
        placed = []
        while c < n and tries < 2000:
            tries += 1; x, y = rnd.uniform(min(xs), max(xs)), rnd.uniform(min(ys), max(ys))
            if not inside(x, y) or any(math.dist((x, y), q) < 3.6 for q in placed): continue
            placed.append((x, y)); c += 1
            mb.tree(x, y, .14, rnd.uniform(rmin, rmax), cell_a if c % 2 else cell_b, L)
        return placed
    scatter(isl['N'], 14, 3, 2.2, 3.4); scatter(isl['S'], 4, 5, 1.8, 2.8); scatter(isl['W'], 9, 7, 2.2, 3.6); scatter(isl['E'], 8, 11, 1.8, 3.0)
    # hedge band on the S island
    if not L:
        c = F2(1640, 880)
        for i in range(5):
            a_ = i * .55; mb.box('ZK_Green', 'hedge', (c[0] + math.cos(a_) * 4 - 3, c[1] + math.sin(a_) * 4, .14), (3.2, 1.2, 1.0), a_ + 1.2)
    # ---- objects
    return mb
def to_objects(mb, lod):
    name = 'ZK_LOD%d' % lod
    col = bpy.data.collections.get(name)
    if col:
        for o in list(col.objects): bpy.data.objects.remove(o)
    else:
        col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col)
    remap = {} if not lod else {'ZK_LaneMark': 'ZK_Concrete', 'ZK_Steel': 'ZK_Concrete', 'ZK_Green': 'ZK_Concrete', 'ZK_Lamp': 'ZK_Concrete', 'ZK_Sign': 'ZK_Concrete'}
    grouped = {}
    for m in MATS:
        B = mb.b[m]
        if not B['f']: continue
        G = grouped.setdefault(remap.get(m, m), dict(v=[], f=[], uv=[]))
        base = len(G['v']); G['v'] += B['v']; G['uv'] += B['uv']; G['f'] += [tuple(i + base for i in f) for f in B['f']]
    tot = {}
    for m, G in grouped.items():
        me = bpy.data.meshes.new('%s_LOD%d' % (m, lod)); me.from_pydata(G['v'], [], G['f']); me.update()
        uv = me.uv_layers.new(name='UVMap')
        for i, l in enumerate(me.loops): uv.data[i].uv = G['uv'][l.vertex_index]
        me.materials.append(bpy.data.materials[m])
        ob = bpy.data.objects.new('%s_LOD%d' % (m, lod), me); col.objects.link(ob)
        tot[m] = sum(len(p.vertices) - 2 for p in me.polygons)
    print(name, sum(tot.values()), tot)
    return col
make_materials()
for lod in (0, 1):
    to_objects(build(lod), lod)
