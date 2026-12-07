exec(open(LIB).read())
def _lc(lc, name):
    if lc.name == name: return lc
    for k in lc.children:
        r = _lc(k, name)
        if r: return r
for _n in ('Bus_LOD1', 'Bus_LOD2'):
    coll(_n)
    _x = _lc(bpy.context.view_layer.layer_collection, _n)
    if _x: _x.exclude = False
get_mat('Glass_Opaque', color=srgb('14161A'), rough=.08, metal=0.0)
for n in ('Glass_Blue', 'Glass_Dark'): bpy.data.materials[n].use_backface_culling = True
bpy.data.materials['Glass_Opaque'].use_backface_culling = True

ROOFT = [(2.92, .975, .997), (2.975, .88, .975), (3.01, .68, .94), (3.03, .40, .90), (3.035, .12, .88)]

def shell(cols, rows, roof, cap_bottom=False):
    """Closed-top loft from the same plan functions as LOD0; underside only when a boolean needs a manifold."""
    N = len(cols); nf = 2 * N - 2
    v = []
    def add(col, z, kx=1, ky=1, zz=None):
        return
    for z in rows:
        for c in range(nf):
            k = c if c < N else 2 * N - 2 - c
            x, y = col_xy(cols[k], z)
            if c >= N: x = -x
            v.append((x, y, z))
    for z0, kx, ky in roof:
        for c in range(nf):
            k = c if c < N else 2 * N - 2 - c
            x, y = col_xy(cols[k], 2.86)
            if c >= N: x = -x
            v.append((x * kx, y * ky, z0))
    nr = len(rows) + len(roof)
    f = []
    for r in range(nr - 1):
        for c in range(nf):
            d = (c + 1) % nf
            f.append((r * nf + c, (r + 1) * nf + c, (r + 1) * nf + d, r * nf + d))
    f.append(tuple((nr - 1) * nf + c for c in range(nf - 1, -1, -1)))
    if cap_bottom:
        f.append(tuple(range(nf)))
    return v, f

def project_uv(o, sw_map=None, only=None):
    """Bus_Paint faces -> elevation projection, others untouched. sw_map: face->swatch handled by caller."""
    me = o.data
    uvl = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UVMap')
    names = [m.name for m in me.materials]
    for p in me.polygons:
        if names[p.material_index] != 'Bus_Paint': continue
        for li, vi in zip(p.loop_indices, p.vertices):
            uvl.data[li].uv = elev_uv(me.vertices[vi].co, p.normal)

def set_swatch(me, pred, sw):
    uvl = me.uv_layers[0]
    uv = swatch_uv(sw)
    for p in me.polygons:
        if pred(p):
            for li in p.loop_indices: uvl.data[li].uv = uv

def lathe_x(profile, seg, sign=1):
    v, f = [], []
    n = len(profile)
    for s in range(seg):
        a = 2 * math.pi * s / seg
        for r, x in profile:
            v.append((sign * x, r * math.cos(a), r * math.sin(a)))
    for s in range(seg):
        t = (s + 1) % seg
        for i in range(n - 1):
            q = (s * n + i, s * n + i + 1, t * n + i + 1, t * n + i)
            f.append(q if sign > 0 else q[::-1])
    return v, f

for n in ['Bus_LOD1_Body', 'Bus_LOD1_Extras', 'Wheel_LOD1_FR', 'Wheel_LOD1_FL', 'Wheel_LOD1_RR', 'Wheel_LOD1_RL', 'Bus_LOD2']:
    replace_obj(n)

# ------------------------------------------------------------------ LOD1 body
C1 = [('F', 0), ('F', .4), ('F', .7), ('F', 1.0), ('FA', math.radians(30)), ('FA', math.radians(60)), ('FA', math.radians(90)),
      ('S', 5.42), ('S', AXLE_F), ('S', AXLE_R), ('S', -5.62),
      ('RA', math.radians(90)), ('RA', math.radians(60)), ('RA', math.radians(30)), ('R', 1.0), ('R', .5), ('R', 0)]
R1 = [.33, .40, .46, .52, .565, .72, .76, 1.3, 1.55, 2.6, 2.72, 2.86]
v, f = shell(C1, R1, ROOFT, cap_bottom=True)
body1 = new_obj('Bus_LOD1_Body', v, f, 'Bus_Paint', 'Bus_LOD1')
body1.data.uv_layers.new(name='UVMap')

tc = bpy.data.collections.new('_c1')
def C(name, poly, axis, d0, d1, m):
    o = prism('_d_' + name, poly, axis, d0, d1, m)
    bpy.context.scene.collection.objects.unlink(o); tc.objects.link(o); return o
def arch(cy, r=WELL_R, cz=ROLL_R, bottom=.15, seg=14):
    p = [(cy + r, bottom)]
    for i in range(seg + 1):
        t = math.pi * i / seg
        p.append((cy + r * math.cos(t), cz + r * math.sin(t)))
    p.append((cy - r, bottom))
    return p
for nm, ay in (('f', AXLE_F), ('r', AXLE_R)):
    C('a%s1' % nm, arch(ay), 'x', .70, 1.5, 'Rubber')
    C('a%s2' % nm, arch(ay), 'x', -1.5, -.70, 'Rubber')
# window + door pockets (no see-through): doors keep the painted elevation, windows go opaque dark
PK = 1.195
for nm, (y0, y1) in DOORS.items():
    C('d' + nm, rrect(y0, y1, DOOR_Z0, DOOR_Z1, .05, 1), 'x', PK, 1.5, 'Bus_Paint')
WIN_R = [(2.33, 3.98), (.57, 2.25), (-2.32, -.89), (-3.80, -2.40)]
WIN_L = [(3.10, 4.42), (1.40, 3.02), (-.32, 1.32), (-2.04, -.40), (-3.76, -2.12), (4.50, 5.28)]
for i, (a, b) in enumerate(WIN_R): C('wr%d' % i, rrect(a, b, WIN_Z0, WIN_Z1, .045, 1), 'x', PK, 1.5, 'Glass_Opaque')
for i, (a, b) in enumerate(WIN_L): C('wl%d' % i, rrect(a, b, WIN_Z0, WIN_Z1 if i < 5 else 2.58, .045, 1), 'x', -1.5, -PK, 'Glass_Opaque')

def end_pocket(name, a0, a1, z0, z1, surf, sy, depth, m, nx=8, nz=2):
    xs = [a0 + (a1 - a0) * i / nx for i in range(nx + 1)]
    zs = [z0 + (z1 - z0) * j / nz for j in range(nz + 1)]
    v, f = [], []
    nc = nz + 1
    for x in xs:
        for z in zs:
            v.append((x, surf(x, z) + sy * .10, z))
    k = len(v)
    for x in xs:
        for z in zs:
            v.append((x, surf(x, z) - sy * depth, z))
    nxv = len(xs)
    for i in range(nxv - 1):
        for j in range(nz):
            q = (i * nc + j, (i + 1) * nc + j, (i + 1) * nc + j + 1, i * nc + j + 1)
            b = tuple(k + t for t in q)
            f.append(q[::-1] if sy > 0 else q)
            f.append(b if sy > 0 else b[::-1])
    def side(a, b):   # bridge edge a->b between shells
        return (a, b, k + b, k + a)
    edge = [ (i * nc, (i + 1) * nc) for i in range(nxv - 1)] + [((nxv - 1) * nc + j, (nxv - 1) * nc + j + 1) for j in range(nz)] + \
           [((i + 1) * nc + nz, i * nc + nz) for i in range(nxv - 2, -1, -1)] + [(j + 1, j) for j in range(nz - 1, -1, -1)]
    for a, b in edge:
        q = side(a, b)
        f.append(q if sy > 0 else q[::-1])
    o = new_obj('_d_' + name, v, f, m)
    bpy.context.scene.collection.objects.unlink(o); tc.objects.link(o)

end_pocket('ws', -WS_X, WS_X, WS_Z0, WS_Z1, fsurf, 1, .03, 'Glass_Opaque')
end_pocket('dest', -.92, .92, 2.565, 2.865, fsurf, 1, .025, 'Rubber', nx=8, nz=1)
end_pocket('rw', -.93, .93, 1.66, 2.72, rsurf, -1, .03, 'Glass_Opaque', nx=6)
apply_bool(body1, op='DIFFERENCE', collection=tc)
del_objs(list(tc.objects)); bpy.data.collections.remove(tc)
print('LOD1 body after cut', tris(body1), [m.name for m in body1.data.materials])
# drop underside faces
bm = bmesh.new(); bm.from_mesh(body1.data); bm.normal_update()
kill = [fc for fc in bm.faces if fc.normal.z < -.9 and fc.calc_center_median().z < .36]
bmesh.ops.delete(bm, geom=kill, context='FACES_ONLY')
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004)
bm.to_mesh(body1.data); bm.free(); body1.data.update()
if not body1.data.uv_layers: body1.data.uv_layers.new(name='UVMap')
project_uv(body1)
shade(body1, 32)

# ---- LOD1 extras: LED quads, roof pods, mirrors, flaps, static inner duals (UV-mapped)
ux = UVBuilder()
xs = [-.92 + 1.84 * i / 4 for i in range(5)]
z0_, z1_ = 2.565, 2.865
for a, b in zip(xs, xs[1:]):
    off = .014
    p = [(-a, fsurf(a, z0_) - off, z0_), (-b, fsurf(b, z0_) - off, z0_), (-b, fsurf(b, z1_) - off, z1_), (-a, fsurf(a, z1_) - off, z1_)]
    fa, fb = (a + .92) / 1.84, (b + .92) / 1.84
    ux.add(p, [cell_uv('LED_F', fa, 0), cell_uv('LED_F', fb, 0), cell_uv('LED_F', fb, 1), cell_uv('LED_F', fa, 1)], 'Led')
yb0, yb1, zb0 = 3.20, 3.86, 2.334; zb1 = zb0 + .264
ux.add([(hw(zb0) - .03, yb0, zb0), (hw(zb0) - .03, yb1, zb0), (hw(zb1) - .03, yb1, zb1), (hw(zb1) - .03, yb0, zb1)],
       [cell_uv('LED_S', 0, 0), cell_uv('LED_S', 1, 0), cell_uv('LED_S', 1, 1), cell_uv('LED_S', 0, 1)], 'Led')
rb0, rb1 = 2.42, 2.684
ux.add([(-.33, rsurf(.33, rb0) + .012, rb0), (.33, rsurf(.33, rb0) + .012, rb0), (.33, rsurf(.33, rb1) + .012, rb1), (-.33, rsurf(.33, rb1) + .012, rb1)],
       [cell_uv('LED_S', 0, 0), cell_uv('LED_S', 1, 0), cell_uv('LED_S', 1, 1), cell_uv('LED_S', 0, 1)], 'Led')

def add_pod(b, y0, y1, hx, steps, seg, uvmode='elev'):
    polys = []
    for ins, z in steps:
        poly = rrect(-hx + ins, hx - ins, y0 + ins, y1 - ins, max(.16 - ins * .5, .05), seg)
        polys.append([(a, c, z) for a, c in poly])
    n = len(polys[0])
    for k in range(len(polys) - 1):
        for i in range(n):
            j = (i + 1) % n
            q = [polys[k][i], polys[k][j], polys[k + 1][j], polys[k + 1][i]]
            nrm = (Vector(q[1]) - Vector(q[0])).cross(Vector(q[3]) - Vector(q[0])).normalized()
            b.add(q, [elev_uv(p, nrm) for p in q], 'Bus_Paint')
    top = polys[-1]
    b.add(top, [elev_uv(p, (0, 0, 1)) for p in top], 'Bus_Paint')

def add_box(b, x0, x1, y0, y1, z0, z1, sw='black', m='Bus_Paint'):
    uv = swatch_uv(sw)
    P = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    for q in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        b.add([P[i] for i in q], [uv] * 4, m)

def add_arm(b, sx, sides):
    a = [(sx * 1.20, 5.48, 2.86), (sx * 1.32, 5.62, 2.92), (sx * 1.44, 5.78, 2.90), (sx * 1.50, 5.86, 2.80), (sx * 1.50, 5.88, 2.70)]
    v, f = tube_mesh(a, .018, sides, caps=False)
    uv = swatch_uv('black')
    for q in f: b.add([v[i] for i in q], [uv] * len(q), 'Bus_Paint')

def add_mirror(b, sx, arm_sides=4):
    add_arm(b, sx, arm_sides)
    cx, cy, zc = sx * 1.50, 5.88, 2.35
    add_box(b, cx - .105, cx + .105, cy - .075, cy + .065, zc - .27, zc + .27)
    add_box(b, cx - .068, cx + .068, cy - .03, cy + .03, zc - .475, zc - .335)

add_pod(ux, .55, 4.35, .90, [(0, 3.015), (0, 3.075), (.05, 3.135), (.20, 3.20), (.32, 3.215)], 2)
add_pod(ux, -4.75, -3.55, .68, [(0, 3.015), (0, 3.08), (.12, 3.15), (.22, 3.16)], 2)
add_pod(ux, -1.55, -.75, .42, [(0, 3.02), (0, 3.06), (.10, 3.09)], 1)
add_mirror(ux, 1, 4); add_mirror(ux, -1, 4)
for ay in (AXLE_F, AXLE_R):
    for sx in (-1, 1):
        y1 = ay - WELL_R + .014
        x0, x1 = sorted((sx * .86, sx * 1.262))
        add_box(ux, x0, x1, y1 - .009, y1 + .009, .17, .62, 'black', 'Rubber')
def add_duals(b, seg, m='Rubber'):
    for sg in (1, -1):
        cx = sg * .80
        v, f = lathe_x([(.30, .135), (.53, .135), (.53, -.135), (.30, -.135)], seg, 1)
        uv = swatch_uv('black')
        for q in f:
            b.add([(p[0] + cx, p[1] + AXLE_R, p[2] + ROLL_R) for p in [v[i] for i in q]], [uv] * 4, m)
add_duals(ux, 10)
ex1 = ux.build('Bus_LOD1_Extras', 'Bus_LOD1')
shade(ex1, 40)

# ---- LOD1 shared wheel
WP = [(.30, .112), (.42, .135), (.505, .118), (.53, .085), (.53, -.085), (.505, -.118), (.42, -.135), (.30, -.112)]
wv, wf = lathe_x(WP, 16)
wb = UVBuilder()
uv_r = swatch_uv('black')
for q in wf: wb.add([wv[i] for i in q], [uv_r] * 4, 'Rubber')
for sgn in (1, -1):
    prof = [(.30, .112), (.27, .075), (.12, .07), (.07, .108), (0, .118)]
    v2, f2 = lathe_x(prof, 16)
    uvg = swatch_uv('chrome')
    for q in f2:
        pts = [(sgn * v2[i][0], v2[i][1], v2[i][2]) for i in q]
        wb.add(pts if sgn > 0 else pts[::-1], [uvg] * 4, 'Bus_Paint')
wfr = wb.build('Wheel_LOD1_FR', 'Bus_LOD1')
wfr.data.name = 'Wheel_LOD1'
shade(wfr, 40)
wfr.location = (1.10, AXLE_F, ROLL_R); wfr['rolling_radius_m'] = ROLL_R
for nm, loc, rz in (('Wheel_LOD1_FL', (-1.10, AXLE_F, ROLL_R), math.pi), ('Wheel_LOD1_RR', (1.10, AXLE_R, ROLL_R), 0), ('Wheel_LOD1_RL', (-1.10, AXLE_R, ROLL_R), math.pi)):
    o = bpy.data.objects.new(nm, wfr.data); coll('Bus_LOD1').objects.link(o); o.location = loc; o.rotation_euler = (0, 0, rz); o['rolling_radius_m'] = ROLL_R

# ------------------------------------------------------------------ LOD2: everything in one mesh, one material
C2 = [('F', 0), ('F', .5), ('F', 1.0), ('FA', math.radians(45)), ('FA', math.radians(90)),
      ('RA', math.radians(90)), ('RA', math.radians(45)), ('R', 1.0), ('R', .5), ('R', 0)]
R2 = [.33, .40, .52, .72, .745, 1.3, 2.6, 2.86]
RT2 = [(2.92, .975, .997), (2.975, .88, .975), (3.03, .40, .90)]
v, f = shell(C2, R2, RT2)
u2 = UVBuilder()
vv = [Vector(p) for p in v]
for q in f:
    pts = [v[i] for i in q]
    a, b_, c = vv[q[0]], vv[q[1]], vv[q[2]]
    nrm = (b_ - a).cross(c - a).normalized()
    u2.add(pts, [elev_uv(p, nrm) for p in pts], 'Bus_Paint')
add_pod(u2, .55, 4.35, .90, [(0, 3.015), (0, 3.075), (.05, 3.135), (.20, 3.20), (.32, 3.215)], 1)
add_pod(u2, -4.75, -3.55, .68, [(0, 3.015), (0, 3.08), (.12, 3.15), (.22, 3.16)], 1)
add_pod(u2, -1.55, -.75, .42, [(0, 3.02), (0, 3.06), (.10, 3.09)], 0) if False else None
add_box(u2, -.42, .42, -1.55, -.75, 3.02, 3.09, 'white')
add_mirror(u2, 1, 3); add_mirror(u2, -1, 3)
# wheels: 10-sided tread + outer cap, projected so the painted rim lines up
uvk = swatch_uv('black')
for ay in (AXLE_F, AXLE_R):
    for sx in (1, -1):
        seg = 10
        cx = sx * 1.10
        ring_o = [(cx + sx * .135, ay + .53 * math.cos(2*math.pi*i/seg), ROLL_R + .53 * math.sin(2*math.pi*i/seg)) for i in range(seg)]
        ring_i = [(cx - sx * .135, ay + .53 * math.cos(2*math.pi*i/seg), ROLL_R + .53 * math.sin(2*math.pi*i/seg)) for i in range(seg)]
        for i in range(seg):
            j = (i + 1) % seg
            q = [ring_i[i], ring_o[i], ring_o[j], ring_i[j]] if sx > 0 else [ring_o[i], ring_i[i], ring_i[j], ring_o[j]]
            u2.add(q, [uvk] * 4, 'Bus_Paint')
        cap = ring_o if sx > 0 else ring_o[::-1]
        nrm = (sx, 0, 0)
        u2.add(cap, [elev_uv(p, nrm) for p in cap], 'Bus_Paint')
        y1 = ay - WELL_R + .014
        xo = sx * 1.262
        pq = [(xo, y1 - .009, .17), (xo, y1 + .009, .17), (xo, y1 + .009, .40), (xo, y1 - .009, .40)]
        u2.add(pq if sx > 0 else pq[::-1], [uvk] * 4, 'Bus_Paint')
for sg in (1, -1):
    cx = sg * .80
    seg = 8
    ro = [(cx + .135, AXLE_R + .53 * math.cos(2*math.pi*i/seg), ROLL_R + .53 * math.sin(2*math.pi*i/seg)) for i in range(seg)]
    ri = [(cx - .135, AXLE_R + .53 * math.cos(2*math.pi*i/seg), ROLL_R + .53 * math.sin(2*math.pi*i/seg)) for i in range(seg)]
    for i in range(seg):
        j = (i + 1) % seg
        u2.add([ri[i], ro[i], ro[j], ri[j]], [uvk] * 4, 'Bus_Paint')
lod2 = u2.build('Bus_LOD2', 'Bus_LOD2')
shade(lod2, 35)
print('LOD1', tris(body1) + tris(ex1) + 4 * tris(wfr), 'LOD2', tris(lod2))
