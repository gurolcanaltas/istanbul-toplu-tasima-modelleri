exec(open(LIB).read())
# ---------- Outer loft, one closed manifold with zone materials
SIDE = [5.43, 5.33, 4.5, 3.2, 1.8, .49, -.81, -2.0, -2.7, -3.88, -4.8, -5.62]
cols = make_cols(SIDE)
N = len(cols)
ncol_full = 2 * N - 2   # mirrored, centre columns not doubled

FIX_ROWS_LOW = [.33, .37, .40, .46, .52, .565, .66, .72, .745]
UP_F = [.25, .5, .75, 1.0]   # rows blending belt row up to 1.62
ROWS_UP = [2.0, 2.4, BAND_TOP, 2.86]
ROOF = [(2.92, .975, .997), (2.975, .88, .975), (3.01, .68, .94), (3.03, .40, .90), (3.035, .12, .88)]

def row_z(i, col):
    nlow = len(FIX_ROWS_LOW)
    if i < nlow: return FIX_ROWS_LOW[i]
    i -= nlow
    if i == 0: return belt_z(col)
    if i <= len(UP_F):
        return belt_z(col) + (1.62 - belt_z(col)) * UP_F[i - 1]
    i -= len(UP_F) + 1
    if i < len(ROWS_UP): return ROWS_UP[i]
    i -= len(ROWS_UP)
    return ROOF[i][0]

BELT_ROW = len(FIX_ROWS_LOW)
NROWS = len(FIX_ROWS_LOW) + 1 + len(UP_F) + len(ROWS_UP) + len(ROOF)

def pt(i, col, inset=0):
    z = row_z(i, col)
    if i >= NROWS - len(ROOF):
        z0, kx, ky = ROOF[i - (NROWS - len(ROOF))]
        x, y = col_xy(col, 2.86, inset)
        return (x * kx, y * ky, z0)
    x, y = col_xy(col, z, inset)
    return (x, y, z)

verts, faces, fm = [], [], []
def vid(r, c):
    return r * ncol_full + c

for r in range(NROWS):
    for c in range(ncol_full):
        if c < N:
            verts.append(pt(r, cols[c]))
        else:
            mc = 2 * N - 2 - c
            x, y, z = pt(r, cols[mc])
            verts.append((-x, y, z))

def zone(r, c):
    """Material for quad r..r+1 between columns c..c+1 (full ring index)."""
    cc = c if c < N - 1 else 2 * N - 3 - c   # left edge col in right-half terms
    a, b = cols[cc], cols[cc + 1]
    if r < 2 and a[0] in ('F', 'FA') and b[0] in ('F', 'FA'): return 'Rubber'
    if r < BELT_ROW: return 'Livery_Yellow'
    zm = .5 * (row_z(r, a) + row_z(r + 1, a))
    ka, kb = a[0], b[0]
    front = ka in ('F', 'FA') and kb in ('F', 'FA')
    if r >= NROWS - len(ROOF): return 'Roof_Ivory'
    if r == NROWS - len(ROOF) - 1 and not front: return 'Roof_Ivory'
    aside = (ka == 'S' and a[1] == 5.43)
    if ka == 'FA' and kb == 'S':
        return 'Frame_Black' if zm < 2.92 else 'Roof_Ivory'
    if aside: return 'Roof_Ivory'
    if front:
        return 'Frame_Black'
    # rear face
    if ka in ('R',) and kb == 'R':
        xmax = max(a[1], b[1]) * (1.275 - RCR)
        if xmax > .96: return 'Roof_Ivory'
        return 'Frame_Black'
    if ka in ('RA',) or kb in ('RA',) : return 'Roof_Ivory'
    if ka == 'S' and a[1] <= -5.6: return 'Roof_Ivory'
    if zm > BAND_TOP: return 'Roof_Ivory'
    return 'Frame_Black'

for r in range(NROWS - 1):
    for c in range(ncol_full):
        d = (c + 1) % ncol_full
        # CCW seen from outside: ring goes front->right->rear->left (clockwise from above)
        faces.append((vid(r, c), vid(r + 1, c), vid(r + 1, d), vid(r, d)))
        fm.append(zone(r, c))
bot = [vid(0, c) for c in range(ncol_full)]
top = [vid(NROWS - 1, c) for c in range(ncol_full - 1, -1, -1)]
faces.append(tuple(bot)); fm.append('Rubber')
faces.append(tuple(top)); fm.append('Roof_Ivory')

names = ['Livery_Yellow', 'Frame_Black', 'Roof_Ivory', 'Rubber']
body = new_obj('Bus_Body', verts, faces, names, 'Bus_Body', [names.index(m) for m in fm])
print('loft', len(body.data.polygons), 'rows', NROWS, 'cols', ncol_full)

# ---------- Cavity (inner volume), slightly inset; wheel housings stay solid
CAV_Z = [.405, 1.0, 1.62, 2.4, BAND_TOP, 2.83]
CI = .05
cav_cols = make_cols([5.0, 3.2, 1.0, -1.0, -2.7, -4.5])
nc = len(cav_cols); ncf = 2 * nc - 2
cv, cf = [], []
for z in CAV_Z:
    for c in range(ncf):
        if c < nc:
            x, y = col_xy(cav_cols[c], z, CI); cv.append((x, y, z))
        else:
            x, y = col_xy(cav_cols[2 * nc - 2 - c], z, CI); cv.append((-x, y, z))
nr = len(CAV_Z)
for r in range(nr - 1):
    for c in range(ncf):
        d = (c + 1) % ncf
        cf.append((r * ncf + c, (r + 1) * ncf + c, (r + 1) * ncf + d, r * ncf + d))
cf.append(tuple(range(ncf)))
cf.append(tuple((nr - 1) * ncf + c for c in range(ncf - 1, -1, -1)))
cavity = new_obj('_cavity', cv, cf, 'Interior_Wall')
tmp = []
for ay, nm in ((AXLE_F, 'f'), (AXLE_R, 'r')):
    for sx in (-1, 1):
        x0, x1 = (0.60, 1.6) if sx > 0 else (-1.6, -0.60)
        tmp.append(box_obj('_wh' + nm + str(sx), x0, x1, ay - .82, ay + .82, .2, 1.30, 'Interior_Wall'))
for t in tmp:
    apply_bool(cavity, t)
del_objs(tmp)
apply_bool(body, cavity)
del_objs([cavity])
print('after cavity', len(body.data.polygons))

# ---------- Cutters
cc = bpy.data.collections.get('_cutters') or bpy.data.collections.new('_cutters')
for o in list(cc.objects): del_objs([o])

def arch_poly(cy, r=WELL_R, cz=ROLL_R, bottom=.15, seg=28):
    p = [(cy + r, bottom)]
    for i in range(seg + 1):
        t = math.pi * i / seg
        p.append((cy + r * math.cos(t), cz + r * math.sin(t)))
    p.append((cy - r, bottom))
    return p

CUT = 'Bus_Cut'
def C(name, poly, axis, d0, d1, m=CUT):
    o = prism('_c_' + name, poly, axis, d0, d1, m)
    bpy.context.scene.collection.objects.unlink(o)
    cc.objects.link(o)
    return o

for nm, ay in (('f', AXLE_F), ('r', AXLE_R)):
    for sx, xa, xb in ((1, .66, 1.6), (-1, -1.6, -.66)):
        C('arch%s%d' % (nm, sx), arch_poly(ay), 'x', xa, xb, 'Rubber')

for nm, (y0, y1) in DOORS.items():
    C('door' + nm, rrect(y0, y1, DOOR_Z0, DOOR_Z1, .05, 3), 'x', 1.0, 1.6)

# right-side windows between doors, left-side bays
def win(nm, y0, y1, side, z0=WIN_Z0, z1=WIN_Z1):
    xa, xb = (1.0, 1.6) if side > 0 else (-1.6, -1.0)
    C('win' + nm, rrect(y0, y1, z0, z1, .045, 3), 'x', xa, xb)

WIN_R = [(2.33, 3.98), (.57, 2.25), (-2.32, -.89), (-3.80, -2.40)]
WIN_L = [(3.10, 4.42), (1.40, 3.02), (-.32, 1.32), (-2.04, -.40), (-3.76, -2.12)]
for i, (a, b) in enumerate(WIN_R): win('R%d' % i, a, b, 1)
for i, (a, b) in enumerate(WIN_L): win('L%d' % i, a, b, -1)
win('Drv', 4.50, 5.28, -1, 1.63, 2.58)

# windscreen, destination recess, rear window: prisms along y
C('ws', rrect(-WS_X, WS_X, WS_Z0, WS_Z1, .09, 4), 'y', 5.2, 6.4)
C('rearwin', rrect(-.93, .93, 1.66, 2.72, .08, 4), 'y', -6.4, -5.2)

C('louver', rrect(-5.56, -4.62, 1.72, 2.58, .02, 3), 'x', -1.6, -1.0)
C('dest', rrect(-.92, .92, 2.565, 2.865, .03, 3), 'y', 5.2, 6.4)

# headlamp + fog + rear lamp openings
HL = [(.62, .572), (.90, .60), (1.17, .76), (1.175, .90), (1.05, .885), (.80, .74)]
for s in (1, -1):
    poly = [(s * a, b) for a, b in HL]
    if s < 0: poly = poly[::-1]
    C('hl%d' % s, poly, 'y', 5.3, 6.4)
    fx = s * .93
    fog = [(fx + .05 * math.cos(2 * math.pi * i / 12), .445 + .05 * math.sin(2 * math.pi * i / 12)) for i in range(12)]
    C('fog%d' % s, fog, 'y', 5.3, 6.4)

# V-groove panel seams, cut by diamond-section tubes running on the surface
SEAM_R = .0062
def seam(name, pts):
    v, f = tube_mesh(pts, SEAM_R, 4)
    o = new_obj('_c_seam' + name, v, f, CUT)
    bpy.context.scene.collection.objects.unlink(o)
    cc.objects.link(o)

def vseam(tag, y, sx, z0=.31, z1=BELT - .012):
    seam(tag, [(sx * hw(z), y, z) for z in (z0, .38, .46, z1)])

for sx, tag in ((1, 'R'), (-1, 'L')):
    # long horizontal skirt line (door side keeps it only between openings)
    seam(tag + 'skirt', [(sx * 1.275, y, .60) for y in (5.5, -5.68)])
    seam(tag + 'belt', [(sx * 1.275, y, BELT - .165) for y in (5.45, -5.68)])
for y in (1.72, -2.05):
    vseam('Ra%g' % y, y, 1)
vseam('Rc', 5.46, 1)
vseam('Rd', -5.3, 1)
for y in (4.44, 1.3, -.4, -1.9):
    vseam('La%g' % y, y, -1)
# left service hatch outline
for sx, tag, y0, y1, z0, z1 in ((-1, 'Lh', -5.45, -3.72, .66, 1.32), (-1, 'Lf', 4.55, 5.35, .66, 1.32)):
    seam(tag + 'b', [(sx * 1.275, y0, z0), (sx * 1.275, y1, z0)])
    seam(tag + 't', [(sx * 1.275, y0, z1), (sx * 1.275, y1, z1)])
    seam(tag + 'a', [(sx * 1.275, y0, z0), (sx * 1.275, y0, z1)])
    seam(tag + 'c', [(sx * 1.275, y1, z0), (sx * 1.275, y1, z1)])
# wrap-around lines on the nose
def ring_path(z, fr):
    pts = []
    for c in fr: pts.append(col_xy(c, z))
    return pts
fc = [c for c in cols if c[0] in ('F', 'FA')]
rc = [c for c in cols if c[0] in ('RA', 'R')]
for zz, tag in ((.565, 'fb'),):
    p = [(x, y, zz) for x, y in ring_path(zz, fc)]
    p = [(-x, y, z) for x, y, z in p[:0:-1]] + p
    seam(tag, p)
for zz, tag in ((.745, 'rb'),):
    p = [(x, y, zz) for x, y in ring_path(zz, rc)]
    p = p + [(-x, y, z) for x, y, z in p[-2::-1]]
    seam(tag, p)
# mask crease under the wipers
_xs = [-.86, -.6, -.3, 0, .3, .6, .86]
seam('mask', [(x, fsurf(x, 1.13), 1.13) for x in _xs])
# rear engine door outline
ez0, ez1 = .86, 1.44
for tag, a, b in (('b', (-.92, ez0), (.92, ez0)), ('t', (-.92, ez1), (.92, ez1)), ('l', (-.92, ez0), (-.92, ez1)), ('r', (.92, ez0), (.92, ez1))):
    seam('re' + tag, [(a[0], rear_y(a[0], a[1]), a[1]), (.5 * (a[0] + b[0]), rear_y(.5 * (a[0] + b[0]), .5 * (a[1] + b[1])), .5 * (a[1] + b[1])), (b[0], rear_y(b[0], b[1]), b[1])])

apply_bool(body, op='DIFFERENCE', collection=cc)
print('after cutters', len(body.data.polygons), [m.name for m in body.data.materials])
shade(body, 32)
print('tris', tris(body))
