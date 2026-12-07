exec(open(LIB).read())
EPS = .002
# ---------- HVAC pods, hatch, antenna
roofx = Builder()
def pod(name_b, y0, y1, hx, ztop, steps):
    """Stacked rounded-rectangle loft: (inset, z) pairs, closed on top."""
    polys = []
    for ins, z in steps:
        poly = rrect(-hx + ins, hx - ins, y0 + ins, y1 - ins, max(.16 - ins * .5, .05), 4)
        polys.append([(a, b, z) for a, b in poly])
    n = len(polys[0]); v = [p for ring in polys for p in ring]; f = []
    for k in range(len(polys) - 1):
        for i in range(n):
            j = (i + 1) % n
            f.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    f.append(tuple((len(polys) - 1) * n + i for i in range(n)))
    name_b.add(v, f, 'Roof_Ivory')

pod(roofx, .55, 4.35, .90, 3.21, [(0, 3.015), (.0, 3.075), (.03, 3.10), (.05, 3.135), (.10, 3.17), (.20, 3.20), (.32, 3.215)])
pod(roofx, -4.75, -3.55, .68, 3.15, [(0, 3.015), (0, 3.08), (.04, 3.115), (.12, 3.15), (.22, 3.16)])
# stepped raised centre deck with louvred grilles on the main pod
def grille(b, x0, x1, y0, y1, z, nslats, along='y'):
    b.box(x0, x1, y0, y1, z - .004, z + .002, 'Frame_Black')
    if along == 'y':
        for i in range(nslats):
            ya = y0 + (y1 - y0) * (i + .25) / nslats
            yb = y0 + (y1 - y0) * (i + .75) / nslats
            b.box(x0 + .01, x1 - .01, ya, yb, z + .002, z + .010, 'Grey_Trim')
for y0, y1 in ((3.08, 3.72), (2.20, 2.84), (1.25, 1.89)):
    grille(roofx, -.46, .46, y0, y1, 3.215, 6)
# pod side louvres (dark slots on both flanks)
for sx in (-1, 1):
    for k in range(14):
        y = 1.0 + k * .20
        x = sx * .904
        roofx.box(min(x, x + sx * .004), max(x, x + sx * .004), y, y + .13, 3.03, 3.07, 'Frame_Black')
# rear pod grille
grille(roofx, -.30, .30, -4.45, -3.85, 3.16, 5)
# roof hatch
pod(roofx, -1.55, -.75, .42, 3.09, [(0, 3.02), (.0, 3.06), (.05, 3.085), (.10, 3.09)])
# roof seam rails (subtle, along the cant)
for sx in (-1, 1):
    roofx.box(sx * .99 - .012, sx * .99 + .012, -5.3, 5.2, 3.0, 3.016, 'Roof_Ivory')
# antenna
roofx.tube([(0, 4.86, 3.03), (0, 4.70, 3.34)], .004, 4, 'Rubber')
roofx.box(-.03, .03, 4.80, 4.92, 3.025, 3.05, 'Rubber')
roofx.tube([(.32, 5.10, 3.02), (.32, 5.0, 3.28)], .004, 4, 'Rubber')
roofx.box(.29, .35, 5.04, 5.15, 3.015, 3.035, 'Rubber')

# ---------- wheel-arch rubber lips
lips = Builder()
for ay in (AXLE_F, AXLE_R):
    for sx in (-1, 1):
        rin, rout = WELL_R - .004, WELL_R + .036
        pts = []
        for i in range(25):
            t = math.pi * i / 24
            pts.append(t)
        rows = []
        v, f = [], []
        outer, inner = [], []
        path = [(ay + rin, .34, ay + rout, .34)]
        for t in pts:
            path.append((ay + rin * math.cos(t), ROLL_R + rin * math.sin(t), ay + rout * math.cos(t), ROLL_R + rout * math.sin(t)))
        path.append((ay - rin, .34, ay - rout, .34))
        for yi, zi, yo, zo in path:
            xo = sx * (hw(max(zo, .47)) + .012)
            xi = sx * (hw(max(zi, .47)) + .012)
            xb = sx * (hw(max(zi, .47)) - .03)
            v += [(xb, yi, zi), (xi, yi, zi), (xo, yo, zo), (sx * (hw(max(zo, .47)) + .001), yo, zo)]
        for k in range(len(path) - 1):
            for i in range(3):
                q = (k * 4 + i, (k + 1) * 4 + i, (k + 1) * 4 + i + 1, k * 4 + i + 1)
                f.append(q if sx > 0 else q[::-1])
        lips.add(v, f, 'Rubber')
    # mud flaps behind each wheel
    for sx in (-1, 1):
        y1 = ay - WELL_R + .014
        x0, x1 = sorted((sx * .86, sx * 1.262))
        lips.box(x0, x1, y1 - .009, y1 + .009, .17, .62, 'Rubber')

# ---------- mirrors + wipers
mir = Builder()
def mirror(sx):
    # bull-horn arm from the cant rail forward, over and down to the housing
    a = [(sx * 1.20, 5.48, 2.86), (sx * 1.32, 5.62, 2.92), (sx * 1.44, 5.78, 2.90), (sx * 1.50, 5.86, 2.80), (sx * 1.50, 5.88, 2.70)]
    mir.tube(a, .018, 8, 'Frame_Black')
    # rounded housing built as stacked octagons
    cx, cy, zc = sx * 1.50, 5.88, 2.35
    rows = [(-.27, .86), (-.255, 1.0), (.235, 1.0), (.27, .84)]
    v = []; f = []
    oct_ = [(-.105, -.045), (-.075, -.075), (.075, -.075), (.105, -.045), (.105, .03), (.075, .065), (-.075, .065), (-.105, .03)]
    for dz, k in rows:
        for ax, ay in oct_:
            v.append((cx + sx * ax * k, cy + ay * k, zc + dz))
    n = len(oct_)
    for r in range(len(rows) - 1):
        for i in range(n):
            j = (i + 1) % n
            q = (r * n + i, r * n + j, (r + 1) * n + j, (r + 1) * n + i)
            f.append(q if sx > 0 else q[::-1])
    bot = tuple(range(n - 1, -1, -1)); top = tuple((len(rows) - 1) * n + i for i in range(n))
    f.append(bot if sx > 0 else bot[::-1]); f.append(top if sx > 0 else top[::-1])
    mir.add(v, f, 'Frame_Black')
    # mirror glass on the rear face
    m0 = cy - .077
    v = [(cx - .085, m0, zc - .215), (cx + .085, m0, zc - .215), (cx + .085, m0, zc + .205), (cx - .085, m0, zc + .205)]
    mir.add(v, [(0, 1, 2, 3)], 'Lamp_Chrome')
    # small convex mirror underneath
    mir.tube([(cx, cy, zc - .27), (cx, cy, zc - .33)], .008, 6, 'Frame_Black')
    n2 = 12
    v2 = []
    for dy in (-.03, .03):
        for i in range(n2):
            a = 2 * math.pi * i / n2
            v2.append((cx + .072 * math.cos(a), cy + dy, zc - .405 + .072 * math.sin(a)))
    f2 = [(n2 + i, n2 + (i + 1) % n2, (i + 1) % n2, i) for i in range(n2)]
    f2.append(tuple(range(n2))); f2.append(tuple(range(2 * n2 - 1, n2 - 1, -1)))
    mir.add(v2, f2, 'Frame_Black')
    v2 = [(cx, cy - .033, zc - .405)] + [(cx + .062 * math.cos(2 * math.pi * i / n2), cy - .032, zc - .405 + .062 * math.sin(2 * math.pi * i / n2)) for i in range(n2)]
    mir.add(v2, [(0, 1 + i, 1 + (i + 1) % n2) for i in range(n2)], 'Lamp_Chrome')

mirror(1); mirror(-1)
def wiper(sx):
    px, pz = sx * .88, 1.13
    z = lambda x, zz: fsurf(x, zz) + .018
    tipx, tipz = sx * .34, 1.42
    mir.tube([(px, z(px, pz), pz), (.5 * (px + tipx), z(.5 * (px + tipx), .5 * (pz + tipz)) + .012, .5 * (pz + tipz)), (tipx, z(tipx, tipz), tipz)], .009, 6, 'Rubber')
    # blade lying along the bottom of the screen
    bx0, bx1 = sx * .86, sx * .06
    xs = [bx0 + (bx1 - bx0) * i / 6 for i in range(7)]
    zb = 1.425
    v = []
    for x in xs:
        yy = fsurf(x, zb)
        v += [(x, yy + .002, zb - .012), (x, yy + .002, zb + .012), (x, yy + .018, zb + .008), (x, yy + .018, zb - .008)]
    f = []
    for k in range(6):
        for i in range(4):
            j = (i + 1) % 4
            q = (k * 4 + i, k * 4 + j, (k + 1) * 4 + j, (k + 1) * 4 + i)
            f.append(q if sx < 0 else q[::-1])
    mir.add(v, f, 'Rubber')
    mir.tube([(px, fsurf(px, pz), pz), (px, fsurf(px, pz) + .03, pz)], .022, 8, 'Rubber')
wiper(1); wiper(-1)

r = roofx.build('Bus_Roof_Equipment', 'Bus_Body', smooth=40)
l = lips.build('Bus_ArchLips', 'Bus_Body', smooth=55)
m = mir.build('Bus_Mirrors_Wipers', 'Bus_Body', smooth=55)
print(tris(r), tris(l), tris(m), total_tris())

# ---------- lights
li = Builder()
# headlamps: chrome back + lamps + clear cover in the cut openings
HL = [(.62, .572), (.90, .60), (1.17, .76), (1.175, .90), (1.05, .885), (.80, .74)]
def surf_poly(b, poly, inset, m, sx):
    # fan with centre vertex so the shape follows the curved face
    cx = sum(p[0] for p in poly) / len(poly); cz = sum(p[1] for p in poly) / len(poly)
    v = [(sx * cx, fsurf(cx, cz) - inset, cz)] + [(sx * a, fsurf(a, c) - inset, c) for a, c in poly]
    n = len(poly)
    f = []
    for i in range(n):
        j = (i + 1) % n
        q = (0, 1 + i, 1 + j)
        f.append(q if sx < 0 else q[::-1])
    b.add(v, f, m)

def lamp_disc(b, x, z, r, sx, inset, m, seg=14, m_ring='Lamp_Chrome'):
    y0 = fsurf(x, z)
    v = [(sx * x, y0 - inset + .004, z)]
    for i in range(seg):
        a = 2 * math.pi * i / seg
        v.append((sx * (x + r * math.cos(a)), y0 - inset, z + r * math.sin(a)))
    f = []
    for i in range(seg):
        j = (i + 1) % seg
        f.append((0, 1 + i, 1 + j))
    if sx > 0: pass
    # orient toward +Y
    fv = Vector(v[1]) - Vector(v[0]); fw = Vector(v[2]) - Vector(v[0])
    if fv.cross(fw).y < 0: f = [t[::-1] for t in f]
    b.add(v, f, m)

for sx in (1, -1):
    surf_poly(li, HL, .05, 'Lamp_Chrome', sx)
    # walls of the housing, simple ring to hide the cavity
    n = len(HL)
    v = [(sx * a, fsurf(a, c) - .002, c) for a, c in HL] + [(sx * a, fsurf(a, c) - .05, c) for a, c in HL]
    f = []
    for i in range(n):
        j = (i + 1) % n
        q = (i, j, j + n, i + n)
        f.append(q if sx < 0 else q[::-1])
    li.add(v, f, 'Lamp_Chrome')
    lamp_disc(li, 1.03, .80, .068, sx, .036, 'Lamp_White')
    lamp_disc(li, .88, .695, .055, sx, .036, 'Lamp_White')
    lamp_disc(li, .755, .635, .032, sx, .036, 'Lamp_Amber', seg=10)
    # rubber gasket around the lamp opening
    # fog lamp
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
    # bumper grey insert with small DRL bar
    xa, xb = .60, .86
    v = []
    for xx in (xa, .5 * (xa + xb), xb):
        v += [(sx * xx, fsurf(xx, .405) + .003, .405), (sx * xx, fsurf(xx, .485) + .003, .485)]
    f = [(0, 1, 3, 2), (2, 3, 5, 4)]
    if sx > 0: f = [q[::-1] for q in f]
    li.add(v, f, 'Grey_Trim')

# side markers + turn repeaters (small domes)
def marker(y, z, sx, m, r=.022, seg=10):
    x0 = sx * (hw(z) + .001)
    v = [(x0 + sx * .012, y, z)]
    for i in range(seg):
        a = 2 * math.pi * i / seg
        v.append((x0, y + r * math.cos(a), z + r * math.sin(a)))
    f = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    if sx < 0: f = [t[::-1] for t in f]
    li.add(v, f, m)
for sx in (1, -1):
    for y, z in ((3.98, .60), (3.98, 1.16), (-.99, .60), (-3.60, .60), (.72, .60)):
        marker(y, z, sx, 'Lamp_Amber')
    marker(-5.45, 1.05, sx, 'Lamp_Red', r=.026)

# rear clusters wrapped around the corners, as rounded lenses standing proud of the panel
def rear_outline(s, z):
    """s runs from side (s=0 at y=-5.60) around the corner to the rear face."""
    cx = hw(z) - RCR
    cy = rear_y(cx, z) + RCR
    side_len = cy - (-5.60) if False else -5.60 - cy
    arc_len = RCR * math.pi / 2
    if s <= side_len:
        return (hw(z), -5.60 - s, 1, 0)
    if s <= side_len + arc_len:
        a = (s - side_len) / RCR
        return (cx + RCR * math.cos(a), cy - RCR * math.sin(a), math.cos(a), -math.sin(a))
    d = s - side_len - arc_len
    x = cx - d
    return (x, rear_y(x, z), 0, -1)

def cluster(sx):
    S0, S1 = .0, .62
    Z0, Z1, R = .99, 1.53, .07
    NS = 12
    sv = [S0 + (S1 - S0) * i / NS for i in range(NS + 1)]
    sv = sorted(set(sv + [S0 + R * .15, S0 + R * .5, S1 - R * .5, S1 - R * .15]))
    frs = [0, .16, .34, .54, .77, 1]
    def P(s, z, off):
        x, y, nx, ny = rear_outline(s, z)
        return (sx * (x + nx * off), y + ny * off, z)
    v = []; f = []; fm_ = []
    cols_z = []
    for s in sv:
        dx = max(0.0, abs(s - .5 * (S0 + S1)) - (.5 * (S1 - S0) - R))
        d = R - math.sqrt(max(0.0, R * R - dx * dx))
        cols_z.append((Z0 + d, Z1 - d))
    nz = len(frs)
    for s, (zl, zh) in zip(sv, cols_z):
        for fr in frs:
            v.append(P(s, zl + (zh - zl) * fr, .013))
    for i in range(len(sv) - 1):
        for j in range(nz - 1):
            q = (i * nz + j, (i + 1) * nz + j, (i + 1) * nz + j + 1, i * nz + j + 1)
            q = q if sx < 0 else q[::-1]
            f.append(q)
            zm = (v[i * nz + j][2] + v[i * nz + j + 1][2]) / 2
            fm_.append('Lamp_Amber' if zm < 1.09 else ('Plate_White' if zm < 1.24 else 'Lamp_Red'))
    n0 = len(v)
    # skirt from lens edge back to the panel (bevels the silhouette)
    edge = []
    for i, s in enumerate(sv): edge.append((s, cols_z[i][0]))
    for s, zt in zip([sv[-1]] * 0, []): pass
    for fr in frs[1:-1]: edge.append((sv[-1], cols_z[-1][0] + (cols_z[-1][1] - cols_z[-1][0]) * fr))
    for i in range(len(sv) - 1, -1, -1): edge.append((sv[i], cols_z[i][1]))
    for fr in frs[-2:0:-1]: edge.append((sv[0], cols_z[0][0] + (cols_z[0][1] - cols_z[0][0]) * fr))
    m = len(edge)
    for s, z in edge: v.append(P(s, z, .013))
    for s, z in edge: v.append(P(s, z, .001))
    for i in range(m):
        j = (i + 1) % m
        q = (n0 + i, n0 + j, n0 + m + j, n0 + m + i)
        f.append(q if sx > 0 else q[::-1])
        fm_.append('Rubber')
    for mt in set(fm_):
        ids = [k for k, t in enumerate(fm_) if t == mt]
        li.add(v, [f[k] for k in ids], mt)

cluster(1); cluster(-1)

# rear small lamps on the bumper, high stops at the top of the rear glass
def rear_rect(b, x0, x1, z0, z1, off, m):
    v = [(x0, rsurf(x0, z0) - off, z0), (x1, rsurf(x1, z0) - off, z0), (x1, rsurf(x1, z1) - off, z1), (x0, rsurf(x0, z1) - off, z1)]
    b.add(v, [(0, 1, 2, 3)], m)
for sx in (1, -1):
    x0, x1 = sorted((sx * .80, sx * 1.0))
    rear_rect(li, x0, x1, .56, .655, .003, 'Lamp_Red')
    x0, x1 = sorted((sx * .62, sx * .74))
    rear_rect(li, x0, x1, .56, .655, .003, 'Lamp_Amber')
    x0, x1 = sorted((sx * .74, sx * .87))
    rear_rect(li, x0, x1, 2.61, 2.68, -.01, 'Lamp_Red')

lt = li.build('Bus_Lights', 'Bus_Lights', smooth=40)
print('lights', tris(lt), total_tris())
