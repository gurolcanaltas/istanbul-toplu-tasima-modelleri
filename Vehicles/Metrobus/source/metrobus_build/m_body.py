exec(open(__import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/mlib.py").read())
ensure_build_mats()
# Clean out whatever a previous run or the 12 m bus left.
for cn in ('Bus_LOD0', 'Bus_LOD1', 'Bus_LOD2', 'Bus_Body', 'Bus_Glass', 'Bus_Interior', 'Bus_Lights', 'Bus_Wheels'):
    c = bpy.data.collections.get(cn)
    if c:
        del_objs([o for o in c.all_objects if o.type == 'MESH'])
        bpy.data.collections.remove(c)

FIX_ROWS_LOW = [.33, .37, .40, .46, .52, .565, .66, .72, .745]
UP_F = [.25, .5, .75, 1.0]
ROWS_UP = [2.0, 2.4, BAND_TOP, 2.86]

def build_section(name, side, axles, cutters_fn):
    set_section(name)
    cols = make_cols(side)
    N = len(cols); ncf = 2 * N - 2
    def row_z(i, col):
        nlow = len(FIX_ROWS_LOW)
        if i < nlow: return FIX_ROWS_LOW[i]
        i -= nlow
        if i == 0: return belt_z(col)
        if i <= len(UP_F): return belt_z(col) + (1.62 - belt_z(col)) * UP_F[i - 1]
        i -= len(UP_F) + 1
        if i < len(ROWS_UP): return ROWS_UP[i]
        return ROOF[i - len(ROWS_UP)][0]
    BR = len(FIX_ROWS_LOW)
    NR = BR + 1 + len(UP_F) + len(ROWS_UP) + len(ROOF)
    def pt(i, col):
        z = row_z(i, col)
        if i >= NR - len(ROOF):
            z0, kx, ky = ROOF[i - (NR - len(ROOF))]
            x, y = roof_xy(col, kx, ky)
            return (x, y, z0)
        x, y = col_xy(col, z)
        return (x, y, z)
    verts, faces, fm = [], [], []
    for r in range(NR):
        for c in range(ncf):
            if c < N:
                verts.append(pt(r, cols[c]))
            else:
                x, y, z = pt(r, cols[2 * N - 2 - c]); verts.append((-x, y, z))
    def vid(r, c): return r * ncf + c
    aside_y = 5.43 + SHIFT_F
    tail_y = -5.6 + SHIFT_R
    def zone(r, c):
        cc = c if c < N - 1 else 2 * N - 3 - c
        a, b = cols[cc], cols[cc + 1]
        ka, kb = a[0], b[0]
        flat = (name == 'front' and ka in ('R', 'RA') and kb in ('R', 'RA')) or (name == 'rear' and ka in ('F', 'FA') and kb in ('F', 'FA'))
        if flat: return 'Frame_Black'
        if r >= NR - len(ROOF): return 'Roof_Ivory'
        if r < BR:
            if r < 2 and name == 'front' and ka in ('F', 'FA') and kb in ('F', 'FA'): return 'Rubber'
            return 'Livery_White'
        zm = .5 * (row_z(r, a) + row_z(r + 1, a))
        front = name == 'front' and ka in ('F', 'FA') and kb in ('F', 'FA')
        if r == NR - len(ROOF) - 1 and not front: return 'Roof_Ivory'
        if name == 'front':
            if ka == 'S' and abs(a[1] - aside_y) < 1e-6: return 'Roof_Ivory'
            if ka == 'FA' and kb == 'S': return 'Frame_Black' if zm < 2.92 else 'Roof_Ivory'
            if front: return 'Frame_Black'
        if name == 'rear':
            if ka == 'R' and kb == 'R':
                xmax = max(a[1], b[1]) * (1.275 - RCR)
                return 'Roof_Ivory' if xmax > .96 else 'Frame_Black'
            if ka == 'RA' or kb == 'RA': return 'Roof_Ivory'
            if ka == 'S' and a[1] <= tail_y: return 'Roof_Ivory'
        if zm > BAND_TOP: return 'Roof_Ivory'
        return 'Frame_Black'
    for r in range(NR - 1):
        for c in range(ncf):
            d = (c + 1) % ncf
            faces.append((vid(r, c), vid(r + 1, c), vid(r + 1, d), vid(r, d)))
            fm.append(zone(r, c))
    faces.append(tuple(vid(0, c) for c in range(ncf))); fm.append('Rubber')
    faces.append(tuple(vid(NR - 1, c) for c in range(ncf - 1, -1, -1))); fm.append('Roof_Ivory')
    names = ['Livery_White', 'Frame_Black', 'Roof_Ivory', 'Rubber']
    oname = 'MB_%s_Body' % ('F' if name == 'front' else 'R')
    part = lod0('Front' if name == 'front' else 'Rear')
    body = new_obj(oname, verts, faces, names, part, [names.index(m) for m in fm])

    # ---- cavity: stops short of the plate; that solid block hides the bellows ends
    set_section(name, end=F_SOLID if name == 'front' else R_SOLID)
    CI = .05
    CAV_Z = [.405, 1.0, 1.62, 2.4, BAND_TOP, 2.83]
    st = [y for y in side[1:-1]]
    if name == 'front': st = [y for y in st if y > F_SOLID + .2]
    else: st = [y for y in st if y < R_SOLID - .2]
    cc_ = make_cols(st)
    nc = len(cc_); nf = 2 * nc - 2
    cv, cf = [], []
    for z in CAV_Z:
        for c in range(nf):
            k = c if c < nc else 2 * nc - 2 - c
            x, y = col_xy(cc_[k], z, CI)
            cv.append((-x if c >= nc else x, y, z))
    nr = len(CAV_Z)
    for r in range(nr - 1):
        for c in range(nf):
            d = (c + 1) % nf
            cf.append((r * nf + c, (r + 1) * nf + c, (r + 1) * nf + d, r * nf + d))
    cf.append(tuple(range(nf)))
    cf.append(tuple((nr - 1) * nf + c for c in range(nf - 1, -1, -1)))
    cavity = new_obj('_cavity', cv, cf, 'Interior_Wall')
    tmp = []
    for ay in axles:
        for sx in (-1, 1):
            x0, x1 = (0.60, 1.6) if sx > 0 else (-1.6, -0.60)
            tmp.append(box_obj('_wh%g%d' % (ay, sx), x0, x1, ay - .82, ay + .82, .2, 1.30, 'Interior_Wall'))
    for t in tmp: apply_bool(cavity, t)
    del_objs(tmp)
    apply_bool(body, cavity)
    del_objs([cavity])
    set_section(name)
    print(oname, 'after cavity', len(body.data.polygons))

    # ---- cutters
    cc = bpy.data.collections.new('_cutters_' + name)
    CUT = 'Bus_Cut'
    def C(nm, poly, axis, d0, d1, m=CUT):
        o = prism('_c_' + nm, poly, axis, d0, d1, m)
        bpy.context.scene.collection.objects.unlink(o)
        cc.objects.link(o)
        return o
    def seam(nm, pts, m=CUT):
        v, f = tube_mesh(pts, .0062, 4)
        o = new_obj('_c_seam' + nm, v, f, m)
        bpy.context.scene.collection.objects.unlink(o)
        cc.objects.link(o)
    def arch_poly(cy, r=WELL_R, cz=ROLL_R, bottom=.15, seg=20):
        p = [(cy + r, bottom)]
        for i in range(seg + 1):
            t = math.pi * i / seg
            p.append((cy + r * math.cos(t), cz + r * math.sin(t)))
        p.append((cy - r, bottom))
        return p
    for ay in axles:
        for sx, xa, xb in ((1, .66, 1.6), (-1, -1.6, -.66)):
            C('arch%g_%d' % (ay, sx), arch_poly(ay), 'x', xa, xb, 'Rubber')
    def win(nm, y0, y1, sd, z0=WIN_Z0, z1=WIN_Z1):
        xa, xb = (1.0, 1.6) if sd > 0 else (-1.6, -1.0)
        C('win' + nm, rrect(y0, y1, z0, z1, .045, 3), 'x', xa, xb)
    cutters_fn(C, win, seam)
    for o in sorted(cc.objects, key=lambda k: k.name):
        before = len(body.data.polygons)
        ymax0 = max(v.co.y for v in body.data.vertices)
        apply_bool(body, operand=o)
        ymax = max(v.co.y for v in body.data.vertices)
        if abs(ymax - ymax0) > .01 or len(body.data.polygons) < before * .7:
            print('BAD CUT', o.name, before, len(body.data.polygons), ymax0, ymax)
    del_objs(list(cc.objects)); bpy.data.collections.remove(cc)
    shade(body, 32)
    print(oname, 'tris', tris(body), [m.name for m in body.data.materials])
    return body

def front_cuts(C, win, seam):
    for nm in ('1', '2'):
        y0, y1 = DOORS[nm]
        C('door' + nm, rrect(y0, y1, DOOR_Z0, DOOR_Z1, .05, 3), 'x', 1.0, 1.6)
    for i, (a, b) in enumerate(WIN_R_F): win('R%d' % i, a, b, 1)
    for i, (a, b) in enumerate(WIN_L_F): win('L%d' % i, a, b, -1)
    win('Drv', DRIVER[0], DRIVER[1], -1, 1.63, 2.58)
    C('ws', rrect(-WS_X, WS_X, WS_Z0, WS_Z1, .09, 4), 'y', 5.2 + SHIFT_F, 6.4 + SHIFT_F)
    C('dest', rrect(-.92, .92, 2.565, 2.865, .03, 3), 'y', 5.2 + SHIFT_F, 6.4 + SHIFT_F)
    HL = [(.62, .572), (.90, .60), (1.17, .76), (1.175, .90), (1.05, .885), (.80, .74)]
    for s in (1, -1):
        poly = [(s * a, b) for a, b in HL]
        if s < 0: poly = poly[::-1]
        C('hl%d' % s, poly, 'y', 5.3 + SHIFT_F, 6.4 + SHIFT_F)
        fx = s * .93
        fog = [(fx + .05 * math.cos(2 * math.pi * i / 12), .445 + .05 * math.sin(2 * math.pi * i / 12)) for i in range(12)]
        C('fog%d' % s, fog, 'y', 5.3 + SHIFT_F, 6.4 + SHIFT_F)
    # skirt seam on the left only, mask crease; the rest of the 12 m seams stay out to save triangles
    seam('Lskirt', [(-1.275, y, .60) for y in (8.9, -1.0)])
    xs = [-.86, -.6, -.3, 0, .3, .6, .86]
    seam('mask', [(x, fsurf(x, 1.13), 1.13) for x in xs])

def rear_cuts(C, win, seam):
    for nm in ('3', '4'):
        y0, y1 = DOORS[nm]
        C('door' + nm, rrect(y0, y1, DOOR_Z0, DOOR_Z1, .05, 3), 'x', 1.0, 1.6)
    for i, (a, b) in enumerate(WIN_R_R): win('R%d' % i, a, b, 1)
    for i, (a, b) in enumerate(WIN_L_R): win('L%d' % i, a, b, -1)
    C('rearwin', rrect(-.93, .93, 1.66, 2.72, .08, 4), 'y', -6.4 + SHIFT_R, -5.2 + SHIFT_R)
    C('louver', rrect(LOUVRE[0], LOUVRE[1], 1.72, 2.58, .02, 3), 'x', -1.6, -1.0)
    seam('Lskirt', [(-1.275, y, .60) for y in (-2.4, -8.9)])
    ez0, ez1 = .86, 1.44
    for tag, a, b in (('b', (-.92, ez0), (.92, ez0)), ('t', (-.92, ez1), (.92, ez1)), ('l', (-.92, ez0), (-.92, ez1)), ('r', (.92, ez0), (.92, ez1))):
        seam('re' + tag, [(a[0], rear_y(a[0], a[1]), a[1]), (.5 * (a[0] + b[0]), rear_y(.5 * (a[0] + b[0]), .5 * (a[1] + b[1])), .5 * (a[1] + b[1])), (b[0], rear_y(b[0], b[1]), b[1])])

SIDE_F = [8.83, 8.73, 7.9, 6.6, 5.3, 4.25, 2.95, 1.6, .65, -.35, -.92]
SIDE_R = [-2.43, -3.0, -3.10, -4.35, -5.0, -5.95, -7.13, -8.05, -8.87]
fb = build_section('front', SIDE_F, AXLES_F, front_cuts)
rb = build_section('rear', SIDE_R, AXLES_R, rear_cuts)
print('bounds y', min(v.co.y for v in fb.data.vertices), max(v.co.y for v in fb.data.vertices), min(v.co.y for v in rb.data.vertices), max(v.co.y for v in rb.data.vertices))
print('x', max(abs(v.co.x) for v in fb.data.vertices), 'z', max(v.co.z for v in fb.data.vertices))
