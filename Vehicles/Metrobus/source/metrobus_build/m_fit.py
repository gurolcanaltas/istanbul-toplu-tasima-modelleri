# LOD0 fittings on the bodies from m_body.py: glass, seals, doors, roof gear, lips, mirrors, lights, interior.
# Run after m_body.py. Functions come from the 12 m builders (same language), only the positions are new.
exec(open(__import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/mlib.py").read())
ensure_build_mats()
import ast
def pull(fname, names, repl=()):
    """exec only the named top-level defs of a 12 m builder (those files run geometry at module level)."""
    src = open(W + '/../../IETT-Bus/source/bus_build/' + fname).read()
    tree = ast.parse(src)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            code = ast.get_source_segment(src, node)
            for a, b in repl: code = code.replace(a, b)
            exec(code, globals())

RECESS, MULL_Z = .032, 2.26
pull('fit.py', ['leaf_frame', 'grab'])
pull('exterior.py', ['pod', 'grille', 'surf_poly', 'lamp_disc', 'mirror', 'wiper'])
pull('interior.py', ['seat_unit', 'pedestal', 'row'])
FL = .41

def window(seals, g, frames, y0, y1, sx, z0=WIN_Z0, z1=WIN_Z1, split=True):
    seal_side(seals, y0, y1, z0, z1, .045, sx)
    if split:
        side_pane(g, y0 - .01, y1 + .01, z0 - .01, MULL_Z, .03, sx, .02, 'Glass_Dark')
        side_pane(g, y0 - .01, y1 + .01, MULL_Z + .03, z1 + .01, .03, sx, .02, 'Glass_Dark')
        zc = MULL_Z + .015
        xa, xb = sx * (hw(zc) - .012), sx * (hw(zc) - .05)
        frames.box(min(xa, xb), max(xa, xb), y0 - .01, y1 + .01, MULL_Z - .004, MULL_Z + .034, 'Frame_Black')
    else:
        side_pane(g, y0 - .01, y1 + .01, z0 - .01, z1 + .01, .03, sx, .02, 'Glass_Dark')

def door(seals, gd, doors, frames, y0, y1):
    z0, z1 = DOOR_Z0 + .005, DOOR_Z1 - .005
    yc = .5 * (y0 + y1); gap = .006
    for ya, yb, hinge in ((y0 + .008, yc - gap, y0), (yc + gap, y1 - .008, y1)):
        leaf_frame(doors, ya, yb, z0, z1, 1, .048, .075, .22)
        side_pane(gd, ya + .03, yb - .03, z0 + .205, z1 - .06, .02, 1, RECESS + .018, 'Glass_Dark', seg=2)
        hinge_y = ya + .10 if hinge == y0 else yb - .10
        ctr_y = yb - .11 if hinge == y0 else ya + .11
        grab(doors, hinge_y, ctr_y, 1)
        xr = hw(1.02) - RECESS - .07
        doors.tube([(xr, ya + .06, 1.02), (xr, yb - .06, 1.02)], .012, 6, 'Pole_Yellow')
    for dy, ww in ((-gap - .012, .012), (gap, .012)):
        v = []; f = []
        for zz in (z0 + .02, .5 * (z0 + z1), z1 - .02):
            xo = hw(zz) - RECESS + .005; xi = hw(zz) - RECESS - .02
            v += [(xo, yc + dy, zz), (xo, yc + dy + ww, zz), (xi, yc + dy + ww, zz), (xi, yc + dy, zz)]
        for k in range(2):
            for i in range(4):
                j = (i + 1) % 4
                f.append((k * 4 + i, k * 4 + j, (k + 1) * 4 + j, (k + 1) * 4 + i))
        doors.add(v, f, 'Rubber')
    seal_side(seals, y0, y1, DOOR_Z0 + .03, DOOR_Z1, .05, 1, w_out=.02, w_in=.012, deep=RECESS + .01)
    frames.box(1.12, 1.281, y0 - .02, y1 + .02, .365, DOOR_Z0 + .018, 'Aluminium')
    frames.box(1.266, 1.282, y0 + .03, y1 - .03, DOOR_Z0 + .018, DOOR_Z0 + .03, 'Rubber')

def arch_lips(lips, axles):
    for ay in axles:
        for sx in (-1, 1):
            rin, rout = WELL_R - .004, WELL_R + .036
            path = [(ay + rin, .34, ay + rout, .34)]
            for i in range(25):
                t = math.pi * i / 24
                path.append((ay + rin * math.cos(t), ROLL_R + rin * math.sin(t), ay + rout * math.cos(t), ROLL_R + rout * math.sin(t)))
            path.append((ay - rin, .34, ay - rout, .34))
            v, f = [], []
            for yi, zi, yo, zo in path:
                xo = sx * (hw(max(zo, .47)) + .012); xi = sx * (hw(max(zi, .47)) + .012); xb = sx * (hw(max(zi, .47)) - .03)
                v += [(xb, yi, zi), (xi, yi, zi), (xo, yo, zo), (sx * (hw(max(zo, .47)) + .001), yo, zo)]
            for k in range(len(path) - 1):
                for i in range(3):
                    q = (k * 4 + i, (k + 1) * 4 + i, (k + 1) * 4 + i + 1, k * 4 + i + 1)
                    f.append(q if sx > 0 else q[::-1])
            lips.add(v, f, 'Rubber')
            y1 = ay - WELL_R + .014
            x0, x1 = sorted((sx * .86, sx * 1.262))
            lips.box(x0, x1, y1 - .009, y1 + .009, .17, .62, 'Rubber')

li = None
def marker(y, z, sx, m, r=.022, seg=10):
    x0 = sx * (hw(z) + .001)
    v = [(x0 + sx * .012, y, z)] + [(x0, y + r * math.cos(2 * math.pi * i / seg), z + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    f = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    if sx < 0: f = [t[::-1] for t in f]
    li.add(v, f, m)

# ====================================================== FRONT SECTION
set_section('front')
part = lod0('Front')
seals, gl, gd, ws, frames, doors = Builder(), Builder(), Builder(), Builder(), Builder(), Builder()
for a, b in WIN_R_F: window(seals, gl, frames, a, b, 1)
for a, b in WIN_L_F: window(seals, gl, frames, a, b, -1)
window(seals, gl, frames, DRIVER[0], DRIVER[1], -1, 1.63, 2.58, split=False)
xa, xb = -(hw(2.1) - .012), -(hw(2.1) - .05)
frames.box(min(xa, xb), max(xa, xb), .5 * sum(DRIVER) - .018, .5 * sum(DRIVER) + .018, 1.62, 2.59, 'Frame_Black')
door(seals, gd, doors, frames, *DOORS['1']); door(seals, gd, doors, frames, *DOORS['2'])
grid_end(ws, -WS_X - .01, WS_X + .01, WS_Z0 - .01, WS_Z1 + .01, .09, fsurf, 1, .016, 'Glass_Dark', nx=14, nz=4)
seal_end(seals, -WS_X, WS_X, WS_Z0, WS_Z1, .09, fsurf, 1)
seal_end(seals, -.92, .92, 2.565, 2.865, .03, fsurf, 1, seg=3, w_out=.012, w_in=.008, lip=.005, deep=.025)
seals.build('MB_F_Seals', part, smooth=55); frames.build('MB_F_Frames', part, smooth=30); doors.build('MB_F_Doors', part, smooth=40)
for g in (gd, ws):
    gl.v, gl.f, gl.m = gl.v, gl.f, gl.m
    n = len(gl.v); gl.v += g.v; gl.f += [tuple(i + n for i in q) for q in g.f]; gl.m += g.m
gl.build('MB_F_Glass', part, smooth=60)

# roof: main HVAC pod with grilles, hatch, antennas, cant rails
roofx = Builder()
pod(roofx, 2.35, 6.15, .90, 3.21, [(0, 3.015), (0, 3.075), (.03, 3.10), (.05, 3.135), (.10, 3.17), (.20, 3.20), (.32, 3.215)])
for y0, y1 in ((4.88, 5.52), (4.00, 4.64), (3.05, 3.69)):
    grille(roofx, -.46, .46, y0, y1, 3.215, 6)
for sx in (-1, 1):
    for k in range(14):
        y = 2.8 + k * .20; x = sx * .904
        roofx.box(min(x, x + sx * .004), max(x, x + sx * .004), y, y + .13, 3.03, 3.07, 'Frame_Black')
pod(roofx, .25, 1.05, .42, 3.09, [(0, 3.02), (0, 3.06), (.05, 3.085), (.10, 3.09)])
for sx in (-1, 1):
    roofx.box(sx * .99 - .012, sx * .99 + .012, -.95, 8.6, 3.0, 3.016, 'Roof_Ivory')
roofx.tube([(0, 8.26, 3.03), (0, 8.10, 3.34)], .004, 4, 'Rubber'); roofx.box(-.03, .03, 8.20, 8.32, 3.025, 3.05, 'Rubber')
roofx.build('MB_F_Roof', part, smooth=40)

lips = Builder(); arch_lips(lips, AXLES_F); lips.build('MB_F_Lips', part, smooth=55)
mir = Builder(); mirror(1); mirror(-1)
mir.v = [(x, y + SHIFT_F, z) for x, y, z in mir.v]
wiper(1); wiper(-1)
mir.build('MB_F_Mirrors', part, smooth=55)

li = Builder()
HL = [(.62, .572), (.90, .60), (1.17, .76), (1.175, .90), (1.05, .885), (.80, .74)]
for sx in (1, -1):
    surf_poly(li, HL, .05, 'Lamp_Chrome', sx)
    n = len(HL)
    v = [(sx * a, fsurf(a, c) - .002, c) for a, c in HL] + [(sx * a, fsurf(a, c) - .05, c) for a, c in HL]
    f = []
    for i in range(n):
        j = (i + 1) % n
        q = (i, j, j + n, i + n)
        f.append(q if sx < 0 else q[::-1])
    li.add(v, f, 'Lamp_Chrome')
    lamp_disc(li, 1.03, .80, .068, sx, .036, 'Lamp_White'); lamp_disc(li, .88, .695, .055, sx, .036, 'Lamp_White')
    lamp_disc(li, .755, .635, .032, sx, .036, 'Lamp_Amber', seg=10)
    fx, fz = .93, .445
    lamp_disc(li, fx, fz, .05, sx, .012, 'Lamp_White')
    v = []; f = []
    for i in range(14):
        a = 2 * math.pi * i / 14
        for rr, off in ((.05, -.015), (.05, .004), (.062, .004), (.066, 0.0)):
            xx = fx + rr * math.cos(a); zz = fz + rr * math.sin(a)
            v.append((sx * xx, fsurf(xx, zz) + off, zz))
    for i in range(14):
        j = (i + 1) % 14
        for k in range(3):
            q = (i * 4 + k, j * 4 + k, j * 4 + k + 1, i * 4 + k + 1)
            f.append(q if sx < 0 else q[::-1])
    li.add(v, f, 'Rubber')
    for y, z in ((7.38, .60), (7.38, 1.16), (4.3, .60), (2.9, .60), (-.3, .60)):
        marker(y, z, sx, 'Lamp_Amber')
li.build('MB_F_Lights', part, smooth=40)

# interior, front
seat, fur, poles = Builder(), Builder(), Builder()
Y0, Y1 = F_SOLID + .03, 9.10
fur.box(-.60, .60, Y0, Y1, FL - .004, FL + .002, 'Interior_Floor')
for sg in (-1, 1):
    x0, x1 = sorted((sg * .60, sg * 1.22))
    for a, b in ((AXLE_A + .82, 8.90), (AXLE_B + .82, AXLE_A - .82), (Y0, AXLE_B - .82)):
        fur.box(x0, x1, a, b, FL - .004, FL + .002, 'Interior_Floor')
fur.box(-1.17, 1.17, Y0, 8.70, 2.682, 2.70, 'Interior_Ceiling')
for sx in (-1, 1):
    fur.box(sx * .55 - .04, sx * .55 + .04, Y0 + .1, 7.7, 2.672, 2.682, 'Lamp_White')
fur.box(-1.2, 1.2, Y0, Y0 + .02, FL, 2.68, 'Interior_Wall')          # the solid block's face, seen through the last windows
for y in (5.2, 4.6, 2.2, 1.45, .70, -.05):
    if abs(y - AXLE_B) > .85 and abs(y - AXLE_A) > .85: row(-.72, y)
for y in (5.4, 4.7, 2.3, 1.55, .80):
    if abs(y - AXLE_B) > .85 and abs(y - AXLE_A) > .85: row(.72, y)
for cx, y in ((-.72, AXLE_A - .06), (.72, AXLE_A - .06), (-.72, AXLE_B - .06), (.72, AXLE_B - .06)):
    x0, x1 = sorted((cx * (.28 / .72), cx * (.60 / .72)))
    fur.box(x0, x1, y - .15, y + .50, FL, 1.30, 'Seat_Shell')
    seat_unit(cx - .22, y, 1.30, w=.42); seat_unit(cx + .22, y, 1.30, w=.42)
# driver cab
fur.box(-1.0, 1.0, 8.80, 9.10, FL, 1.03, 'Seat_Shell')
fur.box(-1.17, -.20, 8.60, 8.82, FL, 1.26, 'Seat_Shell')
fur.box(-1.0, -.30, 8.70, 8.98, 1.26, 1.30, 'Rubber')
fur.box(-1.20, -.22, 7.68, 7.72, FL, 1.60, 'Interior_Wall')
fur.box(-.25, -.22, 7.68, 7.72, 1.60, 2.68, 'Pole_Yellow')
seat_unit(-.72, 8.12, .78, w=.50, m='Seat_Shell')
fur.box(-.88, -.56, 8.02, 8.38, FL, .79, 'Rubber')
sc = Vector((-.72, 8.52, 1.28))
poles.tube([sc + Vector((.23 * math.cos(2 * math.pi * i / 12), .23 * math.sin(2 * math.pi * i / 12) * .35, .23 * math.sin(2 * math.pi * i / 12) * .94)) for i in range(13)], .016, 6, 'Rubber', caps=False)
for x, y in ((.84, 7.28), (.84, 4.45), (.84, 2.75), (-.20, 6.2), (-.20, 2.9), (-.20, .3), (.22, 1.0)):
    poles.tube([(x, y, FL), (x, y, 2.68)], .019, 8, 'Pole_Yellow')
for x in (-.48, .48):
    poles.tube([(x, 7.6, 2.2), (x, Y0 + .1, 2.2)], .015, 6, 'Pole_Yellow')
seat.build('MB_F_Seats', part, smooth=45); fur.build('MB_F_Fittings', part); poles.build('MB_F_Poles', part, smooth=60)

# ====================================================== REAR SECTION
set_section('rear')
part = lod0('Rear')
seals, gl, gd, frames, doors, rear = Builder(), Builder(), Builder(), Builder(), Builder(), Builder()
for a, b in WIN_R_R: window(seals, gl, frames, a, b, 1)
for a, b in WIN_L_R: window(seals, gl, frames, a, b, -1)
door(seals, gd, doors, frames, *DOORS['3']); door(seals, gd, doors, frames, *DOORS['4'])
grid_end(rear, -.94, .94, 1.655, 2.73, .08, rsurf, -1, .016, 'Glass_Dark', nx=6, nz=3)
seal_end(seals, -.93, .93, 1.66, 2.72, .08, rsurf, -1, m='Rubber')
# engine louvres on the left of the tail (same recess as the 12 m bus)
y0, y1, z0, z1 = LOUVRE[0], LOUVRE[1], 1.72, 2.58
seal_side(seals, y0, y1, z0, z1, .02, -1, m='Rubber', w_out=.012, w_in=.006, lip=.005, deep=.02)
X_ = lambda z, ins: -(hw(z) - ins)
frames.add([(X_(z0, .05), y0 + .01, z0 + .01), (X_(z0, .05), y1 - .01, z0 + .01), (X_(z1, .05), y1 - .01, z1 - .01), (X_(z1, .05), y0 + .01, z1 - .01)], [(3, 2, 1, 0)], 'Bus_Cut')
for i in range(14):
    z = z0 + (z1 - z0) * (i + .5) / 14
    frames.add([(X_(z, .006), y0 + .005, z + .014), (X_(z, .006), y1 - .005, z + .014), (X_(z, .040), y1 - .005, z - .018), (X_(z, .040), y0 + .005, z - .018)], [(3, 2, 1, 0)], 'Frame_Black')
seals.build('MB_R_Seals', part, smooth=55); frames.build('MB_R_Frames', part, smooth=30); doors.build('MB_R_Doors', part, smooth=40)
for g in (gd, rear):
    n = len(gl.v); gl.v += g.v; gl.f += [tuple(i + n for i in q) for q in g.f]; gl.m += g.m
gl.build('MB_R_Glass', part, smooth=60)

roofx = Builder()
pod(roofx, -7.65, -3.95, .90, 3.21, [(0, 3.015), (0, 3.075), (.03, 3.10), (.05, 3.135), (.10, 3.17), (.20, 3.20), (.32, 3.215)])
for y0, y1 in ((-5.05, -4.41), (-5.93, -5.29), (-6.88, -6.24)):
    grille(roofx, -.46, .46, y0, y1, 3.215, 6)
for sx in (-1, 1):
    for k in range(14):
        y = -7.15 + k * .20; x = sx * .904
        roofx.box(min(x, x + sx * .004), max(x, x + sx * .004), y, y + .13, 3.03, 3.07, 'Frame_Black')
pod(roofx, -8.80, -8.00, .68, 3.15, [(0, 3.015), (0, 3.08), (.04, 3.115), (.12, 3.15), (.22, 3.16)])
pod(roofx, -3.60, -3.00, .42, 3.09, [(0, 3.02), (0, 3.06), (.05, 3.085), (.10, 3.09)])
grille(roofx, -.30, .30, -8.70, -8.10, 3.16, 5)
for sx in (-1, 1):
    roofx.box(sx * .99 - .012, sx * .99 + .012, -8.55, -2.4, 3.0, 3.016, 'Roof_Ivory')
roofx.build('MB_R_Roof', part, smooth=40)
lips = Builder(); arch_lips(lips, AXLES_R); lips.build('MB_R_Lips', part, smooth=55)

li = Builder()
TAIL0 = -5.60 + SHIFT_R
def rear_outline(s, z):
    cx = hw(z) - RCR; cy = rear_y(cx, z) + RCR
    side_len = TAIL0 - cy; arc_len = RCR * math.pi / 2
    if s <= side_len: return (hw(z), TAIL0 - s, 1, 0)
    if s <= side_len + arc_len:
        a = (s - side_len) / RCR
        return (cx + RCR * math.cos(a), cy - RCR * math.sin(a), math.cos(a), -math.sin(a))
    x = cx - (s - side_len - arc_len)
    return (x, rear_y(x, z), 0, -1)
pull('exterior.py', ['cluster'])
cluster(1); cluster(-1)
def rear_rect(b, x0, x1, z0, z1, off, m):
    b.add([(x0, rsurf(x0, z0) - off, z0), (x1, rsurf(x1, z0) - off, z0), (x1, rsurf(x1, z1) - off, z1), (x0, rsurf(x0, z1) - off, z1)], [(0, 1, 2, 3)], m)
for sx in (1, -1):
    x0, x1 = sorted((sx * .80, sx * 1.0)); rear_rect(li, x0, x1, .56, .655, .003, 'Lamp_Red')
    x0, x1 = sorted((sx * .62, sx * .74)); rear_rect(li, x0, x1, .56, .655, .003, 'Lamp_Amber')
    x0, x1 = sorted((sx * .74, sx * .87)); rear_rect(li, x0, x1, 2.61, 2.68, -.01, 'Lamp_Red')
    for y, z in ((-2.8, .60), (-5.2, .60), (-7.0, .60)): marker(y, z, sx, 'Lamp_Amber')
    marker(-8.70, 1.05, sx, 'Lamp_Red', r=.026)
li.build('MB_R_Lights', part, smooth=40)

seat, fur, poles = Builder(), Builder(), Builder()
Y1, Y0 = R_SOLID - .03, -8.95
fur.box(-.60, .60, Y0, Y1, FL - .004, FL + .002, 'Interior_Floor')
for sg in (-1, 1):
    x0, x1 = sorted((sg * .60, sg * 1.22))
    for a, b in ((AXLE_C + .82, Y1), (-8.9, AXLE_C - .82)):
        fur.box(x0, x1, a, b, FL - .004, FL + .002, 'Interior_Floor')
fur.box(-1.17, 1.17, -8.90, Y1, 2.682, 2.70, 'Interior_Ceiling')
for sx in (-1, 1):
    fur.box(sx * .55 - .04, sx * .55 + .04, -8.5, Y1 - .1, 2.672, 2.682, 'Lamp_White')
fur.box(-1.2, 1.2, Y1 - .02, Y1, FL, 2.68, 'Interior_Wall')
for y in (-3.35, -4.10, -7.4, -8.0):
    if abs(y - AXLE_C) > .85: row(-.72, y)
for y in (-4.65, -7.05):
    if abs(y - AXLE_C) > .85: row(.72, y)
for cx in (-.72, .72):
    x0, x1 = sorted((cx * (.28 / .72), cx * (.60 / .72)))
    fur.box(x0, x1, AXLE_C - .15, AXLE_C + .50, FL, 1.30, 'Seat_Shell')
    seat_unit(cx - .22, AXLE_C, 1.30, w=.42); seat_unit(cx + .22, AXLE_C, 1.30, w=.42)
fur.box(-1.20, 1.20, -8.91, -8.50, FL, .98, 'Seat_Shell')
for k in range(5): seat_unit(-.92 + .46 * k, -8.65, .98, w=.43)
fur.box(-1.0, 1.0, -9.09, -9.05, .98, 2.68, 'Rubber')
for x, y in ((.84, -3.0), (.84, -4.45), (.84, -7.03), (-.20, -3.6), (-.20, -7.2)):
    poles.tube([(x, y, FL), (x, y, 2.68)], .019, 8, 'Pole_Yellow')
for x in (-.48, .48):
    poles.tube([(x, -8.2, 2.2), (x, Y1 - .1, 2.2)], .015, 6, 'Pole_Yellow')
seat.build('MB_R_Seats', part, smooth=45); fur.build('MB_R_Fittings', part); poles.build('MB_R_Poles', part, smooth=60)

tot = 0
for c in ('MB_LOD0_Front', 'MB_LOD0_Rear'):
    for o in bpy.data.collections[c].objects:
        print(o.name, tris(o)); tot += tris(o)
print('total', tot)
