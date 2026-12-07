# LOD1 (front, rear, bellows: 4 materials, wheels baked) and LOD2 (front with bellows drum, rear: 1 material).
exec(open(__import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/mlib.py").read())
import ast
def pull(fname, names):
    src = open(W + '/../../IETT-Bus/source/bus_build/' + fname).read()
    for node in ast.parse(src).body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            exec(ast.get_source_segment(src, node), globals())
pull('lods.py', ['set_swatch', 'lathe_x', 'end_pocket', 'add_pod', 'add_box', 'add_arm', 'add_mirror'])
get_mat('Glass_Opaque', color=srgb('14161A'), rough=.08, metal=0.0).use_backface_culling = True
PK = 1.195
pv = bpy.data.objects['MB_Rear_Hinge']; pv.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
top1, top2 = mcoll('MB_LOD1'), mcoll('MB_LOD2')
for c in (top1, top2):
    del_objs([o for o in c.all_objects])
R1 = [.33, .40, .46, .52, .565, .72, .76, 1.3, 1.55, 2.6, 2.72, 2.86]
A = math.radians
COLS1 = {'front': [('F', 0), ('F', .4), ('F', .7), ('F', 1.0), ('FA', A(30)), ('FA', A(60)), ('FA', A(90)), ('S', 8.83), ('S', AXLE_A), ('S', AXLE_B), ('S', -.92), ('RA', A(90)), ('R', 1.0), ('R', 0)],
         'rear': [('F', 0), ('F', 1.0), ('FA', A(90)), ('S', -2.43), ('S', AXLE_C), ('S', -8.87), ('RA', A(90)), ('RA', A(60)), ('RA', A(30)), ('R', 1.0), ('R', .5), ('R', 0)]}

def project(o):
    me = o.data
    uvl = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UVMap')
    names = [m.name for m in me.materials]
    for p in me.polygons:
        if names[p.material_index] != 'Bus_Paint': continue
        for li, vi in zip(p.loop_indices, p.vertices):
            uvl.data[li].uv = elev_uv(me.vertices[vi].co, p.normal)

def plate_black(me, end_y, sy):
    uv = swatch_uv('black'); uvl = me.uv_layers[0]
    for p in me.polygons:
        if p.normal.y * sy > .7 and abs(p.center.y - end_y) < .12:
            for li in p.loop_indices: uvl.data[li].uv = uv

def body1(name, part, end_y, sy, cuts):
    set_section(name)
    v, f = section_shell(COLS1[name], R1, ROOF, cap_bottom=True)
    o = new_obj('MB_LOD1_%s_Body' % name[0].upper(), v, f, 'Bus_Paint', part)
    tc = bpy.data.collections.new('_c1')
    def C(nm, poly, axis, d0, d1, m):
        c = prism('_d_' + nm, poly, axis, d0, d1, m)
        bpy.context.scene.collection.objects.unlink(c); tc.objects.link(c)
    def arch(cy, r=WELL_R, cz=ROLL_R, bottom=.15, seg=12):
        p = [(cy + r, bottom)]
        for i in range(seg + 1):
            t = math.pi * i / seg
            p.append((cy + r * math.cos(t), cz + r * math.sin(t)))
        p.append((cy - r, bottom))
        return p
    for ay in (AXLES_F if name == 'front' else AXLES_R):
        C('a%g_1' % ay, arch(ay), 'x', .66, 1.5, 'Rubber'); C('a%g_2' % ay, arch(ay), 'x', -1.5, -.66, 'Rubber')
    cuts(C, tc)
    apply_bool(o, op='DIFFERENCE', collection=tc)
    del_objs(list(tc.objects)); bpy.data.collections.remove(tc)
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    bmesh.ops.delete(bm, geom=[fc for fc in bm.faces if fc.normal.z < -.9 and fc.calc_center_median().z < .36], context='FACES_ONLY')
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004)
    bm.to_mesh(o.data); bm.free(); o.data.update()
    if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
    project(o); plate_black(o.data, end_y, sy)
    shade(o, 32)
    return o

def front_cuts(C, tc):
    for nm in ('1', '2'):
        a, b = DOORS[nm]; C('d' + nm, rrect(a, b, DOOR_Z0, DOOR_Z1, .05, 1), 'x', PK, 1.5, 'Bus_Paint')
    for i, (a, b) in enumerate(WIN_R_F): C('wr%d' % i, rrect(a, b, WIN_Z0, WIN_Z1, .045, 1), 'x', PK, 1.5, 'Glass_Opaque')
    for i, (a, b) in enumerate(WIN_L_F): C('wl%d' % i, rrect(a, b, WIN_Z0, WIN_Z1, .045, 1), 'x', -1.5, -PK, 'Glass_Opaque')
    C('drv', rrect(DRIVER[0], DRIVER[1], 1.63, 2.58, .045, 1), 'x', -1.5, -PK, 'Glass_Opaque')
    def pocket(nm, a0, a1, z0, z1, surf, sy, depth, m, nx=6, nz=1):
        # end_pocket from lods.py links into global tc
        end_pocket(nm, a0, a1, z0, z1, surf, sy, depth, m, nx=nx, nz=nz)
    global tc_; tc_ = tc
    globals()['tc'] = tc
    pocket('ws', -WS_X, WS_X, WS_Z0, WS_Z1, fsurf, 1, .03, 'Glass_Opaque', nx=8, nz=2)
    pocket('dest', -.92, .92, 2.565, 2.865, fsurf, 1, .025, 'Rubber', nx=8)

def rear_cuts(C, tc):
    for nm in ('3', '4'):
        a, b = DOORS[nm]; C('d' + nm, rrect(a, b, DOOR_Z0, DOOR_Z1, .05, 1), 'x', PK, 1.5, 'Bus_Paint')
    for i, (a, b) in enumerate(WIN_R_R): C('wr%d' % i, rrect(a, b, WIN_Z0, WIN_Z1, .045, 1), 'x', PK, 1.5, 'Glass_Opaque')
    for i, (a, b) in enumerate(WIN_L_R): C('wl%d' % i, rrect(a, b, WIN_Z0, WIN_Z1, .045, 1), 'x', -1.5, -PK, 'Glass_Opaque')
    globals()['tc'] = tc
    end_pocket('rw', -.93, .93, 1.66, 2.72, rsurf, -1, .03, 'Glass_Opaque', nx=6)

def oriented(b, v, faces, sign, axial, m, uv):
    """Adds lathe quads to a UVBuilder, flipped if they face inward. axial: test x (rim); else radial (tyre)."""
    tot = 0.0
    for q in faces:
        a, b_, c = Vector(v[q[0]]), Vector(v[q[1]]), Vector(v[q[2]])
        n = (b_ - a).cross(c - a)
        if axial: tot += n.x * sign
        else:
            ctr = (a + c) * .5; tot += n.y * ctr.y + n.z * ctr.z
    for q in faces:
        pts = [v[i] for i in (q if tot >= 0 else q[::-1])]
        b.add(pts, [uv] * len(pts), m)

def wheel1(u, sx, ay, ybase=ROLL_R, seg=12):
    tyre = [(.30, .112), (.42, .135), (.505, .118), (.53, .085), (.53, -.085), (.505, -.118), (.42, -.135)]
    rim = [(.30, .112), (.27, .075), (.12, .07), (.07, .108), (0, .118)]
    for prof, axial, m, sw in ((tyre, False, 'Rubber', 'black'), (rim, True, 'Bus_Paint', 'chrome')):
        v, f = lathe_x(prof, seg, sx)
        v = [(p[0] + sx * XC, p[1] + ay, p[2] + ybase) for p in v]
        oriented(u, v, f, sx, axial, m, swatch_uv(sw))

def duals1(u, ay, seg=8):
    for sg in (1, -1):
        v, f = lathe_x([(.30, .135), (.53, .135), (.53, -.135), (.30, -.135)], seg, 1)
        v = [(p[0] + sg * XDUAL, p[1] + ay, p[2] + ROLL_R) for p in v]
        oriented(u, v, f, 1, False, 'Rubber', swatch_uv('black'))

def led_quads(u, name):
    if name == 'front':
        xs = [-.92 + 1.84 * i / 4 for i in range(5)]
        z0_, z1_ = 2.565, 2.865
        for a, b in zip(xs, xs[1:]):
            off = .014
            p = [(-a, fsurf(a, z0_) - off, z0_), (-b, fsurf(b, z0_) - off, z0_), (-b, fsurf(b, z1_) - off, z1_), (-a, fsurf(a, z1_) - off, z1_)]
            fa, fb = (a + .92) / 1.84, (b + .92) / 1.84
            u.add(p, [cell_uv('LED_F', fa, 0), cell_uv('LED_F', fb, 0), cell_uv('LED_F', fb, 1), cell_uv('LED_F', fa, 1)], 'Led')
        yb0, yb1, zb0 = 6.2, 6.86, 2.334; zb1 = zb0 + .264
        u.add([(hw(zb0) - .03, yb0, zb0), (hw(zb0) - .03, yb1, zb0), (hw(zb1) - .03, yb1, zb1), (hw(zb1) - .03, yb0, zb1)],
              [cell_uv('LED_S', 0, 0), cell_uv('LED_S', 1, 0), cell_uv('LED_S', 1, 1), cell_uv('LED_S', 0, 1)], 'Led')
    else:
        rb0, rb1 = 2.42, 2.684
        u.add([(-.33, rsurf(.33, rb0) + .012, rb0), (.33, rsurf(.33, rb0) + .012, rb0), (.33, rsurf(.33, rb1) + .012, rb1), (-.33, rsurf(.33, rb1) + .012, rb1)],
              [cell_uv('LED_S', 0, 0), cell_uv('LED_S', 1, 0), cell_uv('LED_S', 1, 1), cell_uv('LED_S', 0, 1)], 'Led')

POD_STEPS = [(0, 3.015), (0, 3.075), (.05, 3.135), (.20, 3.20), (.32, 3.215)]
def flaps(u, axles):
    for ay in axles:
        for sx in (-1, 1):
            y1 = ay - WELL_R + .014
            x0, x1 = sorted((sx * .86, sx * 1.262))
            add_box(u, x0, x1, y1 - .009, y1 + .009, .17, .62, 'black', 'Rubber')

# ---- bellows, shared generators with swatch UVs (same radii and angles as m_bellows)
exec(open(W + '/metrobus_build/m_bellows.py').read().split("set_section('front')")[0].split('ensure_build_mats()', 1)[1].replace("if k not in bpy.data.materials: get_mat(k, color=srgb(h))", "pass"))
SW = {'Fold_Ridge': 'foldr', 'Fold_Valley': 'foldv', 'Grey_Trim': 'grey', 'Steel': 'steel'}
def to_uv(b, u, m='Bus_Paint'):
    for q, mt in zip(b.f, b.m):
        pts = [b.v[i] for i in q]
        u.add(pts, [swatch_uv(SW[mt])] * len(pts), m)

# ================ LOD1
part = mcoll('MB_LOD1_Front', top1).name
fb = body1('front', part, F_END, -1, front_cuts)
u = UVBuilder()
led_quads(u, 'front')
add_pod(u, 2.35, 6.15, .90, POD_STEPS, 2)
add_pod(u, .25, 1.05, .42, [(0, 3.02), (0, 3.06), (.10, 3.09)], 1)
mb = UVBuilder(); add_mirror(mb, 1, 4); add_mirror(mb, -1, 4)
for q, uvs, m in zip(mb.f, mb.u, mb.m):
    u.add([(mb.v[i][0], mb.v[i][1] + SHIFT_F, mb.v[i][2]) for i in q], uvs, m)
flaps(u, AXLES_F); duals1(u, AXLE_B)
for ay in AXLES_F:
    for sx in (1, -1): wheel1(u, sx, ay)
ex = u.build('MB_LOD1_F_Extras', part); shade(ex, 40)

part = mcoll('MB_LOD1_Rear', top1).name
rb = body1('rear', part, R_END, 1, rear_cuts)
u = UVBuilder()
led_quads(u, 'rear')
add_pod(u, -7.65, -3.95, .90, POD_STEPS, 2)
add_pod(u, -8.80, -8.00, .68, [(0, 3.015), (0, 3.08), (.12, 3.15), (.22, 3.16)], 2)
add_pod(u, -3.60, -3.00, .42, [(0, 3.02), (0, 3.06), (.10, 3.09)], 1)
flaps(u, AXLES_R); duals1(u, AXLE_C)
for sx in (1, -1): wheel1(u, sx, AXLE_C)
b = Builder()
for sx in (1, -1): drum(b, OUTER, sx, pitch=10.)
lid(b, OUTER, pitch=.14)
b.box(-.62, .62, R_END - .25, HINGE_Y - .30, .345, .40, 'Steel')
to_uv(b, u)
ex = u.build('MB_LOD1_R_Extras', part); shade(ex, 40)

part = mcoll('MB_LOD1_Bellows', top1).name
u = UVBuilder()
b = Builder()
for sx in (1, -1): drum(b, INNER, sx, pitch=10.)
lid(b, INNER, pitch=.14)
disc(b, 1.14, .405, .445, 'Steel', seg=14)
to_uv(b, u)
u.build('MB_LOD1_Bellows', part)

# ================ LOD2: one material, elevations + swatches
R2 = [.33, .40, .52, .745, 1.3, 2.6, 2.86]
RT2 = [(2.92, .975, .997), (2.975, .88, .975), (3.03, .40, .90)]
COLS2 = {'front': [('F', 0), ('F', .5), ('F', 1.0), ('FA', A(45)), ('FA', A(90)), ('S', -.92), ('RA', A(90)), ('R', 0)],
         'rear': [('F', 0), ('FA', A(90)), ('S', -2.43), ('RA', A(90)), ('RA', A(45)), ('R', 1.0), ('R', .5), ('R', 0)]}
def lod2_shell(name, u):
    set_section(name)
    v, f = section_shell(COLS2[name], R2, RT2)
    end_y = F_END if name == 'front' else R_END
    sy = -1 if name == 'front' else 1
    vv = [Vector(p) for p in v]
    for q in f:
        pts = [v[i] for i in q]
        a, b_, c = vv[q[0]], vv[q[1]], vv[q[2]]
        nrm = (b_ - a).cross(c - a).normalized()
        if nrm.y * sy > .7 and abs(a.y - end_y) < .12:
            uvs = [swatch_uv('black')] * len(pts)
        else:
            uvs = [elev_uv(p, nrm) for p in pts]
        u.add(pts, uvs, 'Bus_Paint')
def wheel2(u, sx, ay, seg=8):
    uvk = swatch_uv('black')
    cx = sx * XC
    ring_o = [(cx + sx * .135, ay + .53 * math.cos(2 * math.pi * i / seg), ROLL_R + .53 * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    ring_i = [(cx - sx * .135, ay + .53 * math.cos(2 * math.pi * i / seg), ROLL_R + .53 * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    for i in range(seg):
        j = (i + 1) % seg
        q = [ring_i[i], ring_i[j], ring_o[j], ring_o[i]] if sx > 0 else [ring_o[i], ring_o[j], ring_i[j], ring_i[i]]
        u.add(q, [uvk] * 4, 'Bus_Paint')
    cap = ring_o if sx > 0 else ring_o[::-1]
    # cap winding: outward means +x on the right
    a, b_, c = Vector(cap[0]), Vector(cap[1]), Vector(cap[2])
    if (b_ - a).cross(c - a).x * sx < 0: cap = cap[::-1]
    u.add(cap, [elev_uv(p, (sx, 0, 0)) for p in cap], 'Bus_Paint')
part = mcoll('MB_LOD2_Front', top2).name
u = UVBuilder()
lod2_shell('front', u)
add_pod(u, 2.35, 6.15, .90, [(0, 3.015), (.05, 3.135), (.32, 3.215)], 1)
mb = UVBuilder()
for sx in (1, -1):
    cx, cy, zc = sx * 1.50, 5.88 + SHIFT_F, 2.35
    add_box(mb, cx - .105, cx + .105, cy - .075, cy + .065, zc - .27, zc + .27)
    mb_arm = [(sx * 1.24, cy - .3, 2.82), (sx * 1.24, cy - .3, 2.86), (cx, cy, 2.66), (cx, cy, 2.62)]
for q, uvs, m in zip(mb.f, mb.u, mb.m): u.add([mb.v[i] for i in q], uvs, m)
for ay in AXLES_F:
    for sx in (1, -1): wheel2(u, sx, ay)
b = Builder()
for sx in (1, -1): drum(b, INNER, sx, pitch=20., flange=False)
lid(b, INNER, pitch=.6)
for q, mt in zip(b.f, b.m):
    pts = [b.v[i] for i in q]; u.add(pts, [swatch_uv('foldv')] * len(pts), 'Bus_Paint')
o2f = u.build('MB_LOD2_Front', part); shade(o2f, 35)

part = mcoll('MB_LOD2_Rear', top2).name
u = UVBuilder()
lod2_shell('rear', u)
add_pod(u, -7.65, -3.95, .90, [(0, 3.015), (.05, 3.135), (.32, 3.215)], 1)
for sx in (1, -1): wheel2(u, sx, AXLE_C)
b = Builder()
for sx in (1, -1): drum(b, OUTER, sx, pitch=20., flange=False)
lid(b, OUTER, pitch=.6)
for q, mt in zip(b.f, b.m):
    pts = [b.v[i] for i in q]; u.add(pts, [swatch_uv('foldr')] * len(pts), 'Bus_Paint')
o2r = u.build('MB_LOD2_Rear', part); shade(o2r, 35)

for n in ('MB_LOD1_Front', 'MB_LOD1_Rear', 'MB_LOD2_Rear'):
    for o in bpy.data.collections[n].objects:
        if n.endswith('Rear'):
            o.parent = pv; o.matrix_parent_inverse = pv.matrix_world.inverted()
def count(c):
    obs = [o for o in bpy.data.collections[c].all_objects if o.type == 'MESH']
    return sum(tris(o) for o in obs), sorted({m.name for o in obs for m in o.data.materials})
print('LOD1', count('MB_LOD1'), [(o.name, tris(o)) for o in top1.all_objects])
print('LOD2', count('MB_LOD2'), [(o.name, tris(o)) for o in top2.all_objects])
