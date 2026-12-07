# Wheels (the 12 m wheel at 28 segments), inner duals on the middle and rear axle, rear hinge pivot.
exec(open(__import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/mlib.py").read())
ensure_build_mats()
import ast
def pull(fname, names):
    src = open(W + '/../../IETT-Bus/source/bus_build/' + fname).read()
    for node in ast.parse(src).body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            exec(ast.get_source_segment(src, node), globals())
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') in names:
            exec(ast.get_source_segment(src, node), globals())
SEG = 28
pull('wheels.py', ['lathe', 'tyre_profile', 'RIM'])
top = mcoll('MB_LOD0')
wc = mcoll('MB_LOD0_Wheels', top)

def make_wheel(sign, name):
    # same parts as wheels.py make_wheel, rim profile reversed so it faces out (the 12 m wheel needs optimize_for_app's fix)
    b = Builder()
    v, f = lathe(tyre_profile(), sign, SEG); b.add(v, f, 'Rubber')
    v, f = lathe(RIM[::-1], sign, SEG); b.add(v, f, 'Aluminium')
    v, f = lathe([(.298, .112), (.298, -.11), (.0, -.11)], sign, 20); b.add(v, f, 'Bus_Cut')
    v, f = lathe([(.24, .03), (.0, .03)], sign, 20); b.add(v, f, 'Bus_Cut')
    for i in range(10):
        a = 2 * math.pi * (i + .5) / 10
        cy, cz = .142 * math.cos(a), .142 * math.sin(a)
        ring = [(cy + .021 * math.cos(2 * math.pi * k / 6), cz + .021 * math.sin(2 * math.pi * k / 6)) for k in range(6)]
        vs = [(sign * .062, y, z) for y, z in ring] + [(sign * .094, y, z) for y, z in ring]
        fs = [tuple(range(6, 12))] if sign > 0 else [tuple(range(11, 5, -1))]
        for k in range(6):
            j = (k + 1) % 6
            q = (k, j, j + 6, k + 6)
            fs.append(q if sign > 0 else q[::-1])
        b.add(vs, fs, 'Lamp_Chrome')
    for i in range(10):
        a = 2 * math.pi * i / 10
        cy, cz = .186 * math.cos(a), .186 * math.sin(a)
        ring = [(cy + .024 * math.cos(2 * math.pi * k / 8), cz + .024 * math.sin(2 * math.pi * k / 8)) for k in range(8)]
        b.add([(sign * .0675, y, z) for y, z in ring], [tuple(range(8)) if sign > 0 else tuple(range(7, -1, -1))], 'Bus_Cut')
    o = b.build(name, wc.name)
    shade(o, 40)
    return o

for o in [o for o in bpy.data.objects if o.name.startswith('Wheel_')]:
    del_objs([o])
wr = make_wheel(1, 'Wheel_0_right')
wl = make_wheel(-1, 'Wheel_0_left')
wr.data.name, wl.data.name = 'MB_Wheel_right', 'MB_Wheel_left'
AX = [AXLE_A, AXLE_B, AXLE_C]
for i, ay in enumerate(AX):
    for sx, label, src in ((1, 'right', wr), (-1, 'left', wl)):
        nm = 'Wheel_%d_%s' % (i, label)
        o = bpy.data.objects.get(nm)
        if not o:
            o = bpy.data.objects.new(nm, src.data); wc.objects.link(o)
        o.location = (sx * XC, ay, ROLL_R)
        o['rolling_radius_m'] = ROLL_R; o['axle_y_m'] = ay; o['axle_x_m'] = sx * XC
# inner duals: static, part of the section mesh (hidden from the side)
SIDEPROF = [(.30, .112), (.40, .135), (.495, .122), (.53, .09), (.53, -.09), (.495, -.122), (.40, -.135), (.30, -.112)]
for sec, ay in (('MB_F', AXLE_B), ('MB_R', AXLE_C)):
    b = Builder()
    for sign in (1, -1):
        v, f = lathe(SIDEPROF, sign, 16)
        b.add([(p[0] + sign * XDUAL, p[1] + ay, p[2] + ROLL_R) for p in v], f, 'Rubber')
    o = b.build(sec + '_InnerDuals', lod0('Front' if sec == 'MB_F' else 'Rear'))
    shade(o, 40)

# Rear pivot on the hinge axis for checks and renders: rotate MB_Rear_Hinge about Z. Always 0 in the saved file.
pv = bpy.data.objects.get('MB_Rear_Hinge')
if not pv:
    pv = bpy.data.objects.new('MB_Rear_Hinge', None); top.objects.link(pv)
pv.empty_display_type = 'ARROWS'; pv.location = (0, HINGE_Y, 0); pv.rotation_euler = (0, 0, 0)
rear = list(bpy.data.collections['MB_LOD0_Rear'].objects) + [bpy.data.objects['Wheel_2_right'], bpy.data.objects['Wheel_2_left']]
bpy.context.view_layer.update()
for o in rear:
    o.parent = pv
    o.matrix_parent_inverse = pv.matrix_world.inverted()
print('wheel tris', tris(wr), tris(wl))
