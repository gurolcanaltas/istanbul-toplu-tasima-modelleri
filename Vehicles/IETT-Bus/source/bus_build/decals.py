exec(open(LIB).read())
FONT = "/Applications/Blender.app/Contents/Resources/5.2/datafiles/fonts/Inter.woff2"
font = bpy.data.fonts.get('Inter Variable Regular') or bpy.data.fonts.load(FONT)

def text2d(s, size, align='LEFT', res=1, extrude=0.0, space=1.0, bold_offset=0.0):
    cu = bpy.data.curves.new('_t', 'FONT')
    cu.body = s; cu.font = font; cu.size = size; cu.align_x = align
    cu.resolution_u = res; cu.fill_mode = 'BOTH'; cu.space_character = space; cu.offset = bold_offset
    ob = bpy.data.objects.new('_t', cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    v = [(p.co.x, p.co.y) for p in me.vertices]
    f = [tuple(pp.vertices) for pp in me.polygons]
    w = max(p[0] for p in v) - min(p[0] for p in v) if v else 0
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)
    return v, f, w

# surface mappers (u,v in metres on the surface; offset off outward)
def map_right(y0, z0, off=.0025):  return lambda u, v: (hw(z0 + v) + off, y0 + u, z0 + v)
def map_left(y0, z0, off=.0025):   return lambda u, v: (-(hw(z0 + v) + off), y0 - u, z0 + v)
def map_front(x0, z0, off=.0025):  return lambda u, v: (x0 - u, fsurf(x0 - u, z0 + v) + off, z0 + v)
def map_rear(x0, z0, off=.0025):   return lambda u, v: (x0 + u, rsurf(x0 + u, z0 + v) - off, z0 + v)

def put_text(b, s, size, mapper, mname, align='LEFT', res=1, ox=0.0, oy=0.0, bold=0.0, space=1.0):
    v, f, w = text2d(s, size, align, res, bold_offset=bold, space=space)
    b.add([mapper(p[0] + ox, p[1] + oy) for p in v], f, mname)
    return w

def disc(b, cu, cv, r, mapper, mname, seg=16):
    v = [mapper(cu, cv)] + [mapper(cu + r * math.cos(2*math.pi*i/seg), cv + r * math.sin(2*math.pi*i/seg)) for i in range(seg)]
    f = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    b.add(v, f, mname)

def ring(b, cu, cv, r0, r1, mapper, mname, seg=20):
    v = []
    for i in range(seg):
        a = 2*math.pi*i/seg
        v.append(mapper(cu + r0*math.cos(a), cv + r0*math.sin(a)))
        v.append(mapper(cu + r1*math.cos(a), cv + r1*math.sin(a)))
    f = []
    for i in range(seg):
        j = (i + 1) % seg
        f.append((2*i, 2*i+1, 2*j+1, 2*j))
    b.add(v, f, mname)

def quad(b, u0, u1, v0, v1, mapper, mname):
    b.add([mapper(u0, v0), mapper(u1, v0), mapper(u1, v1), mapper(u0, v1)], [(0, 1, 2, 3)], mname)

def logos(b, mapper, h, mname):
    """Generic round emblems + wordmarks. h = emblem height. Origin = left baseline centre."""
    r = h / 2
    ring(b, r, 0, r * .72, r, mapper, mname, 18)
    disc(b, r, 0, r * .42, mapper, mname, 10)
    w1 = put_text(b, 'İETT', h * .78, mapper, mname, ox=h + r * .35, oy=-h * .28, res=1, bold=h * .012)
    x = h + r * .35 + w1 + h * .28
    quad(b, x, x + h * .03, -r, r, mapper, mname)
    x += h * .30
    ring(b, x + r, 0, r * .72, r, mapper, mname, 18)
    disc(b, x + r, 0, r * .42, mapper, mname, 10)
    x += h + r * .3
    put_text(b, 'İSTANBUL', h * .30, mapper, mname, ox=x, oy=h * .06, res=1)
    w2 = put_text(b, 'BÜYÜKŞEHİR', h * .36, mapper, mname, ox=x, oy=-h * .30, res=1, bold=h * .006)
    return x + w2

def wheelchair(b, u0, v0, s, mapper):
    """Blue tile with a generic white access pictogram (geometry only)."""
    quad(b, u0, u0 + s, v0, v0 + s, mapper, 'Accessibility')
    def M(u, v): return mapper(u0 + u * s, v0 + v * s)
    off = lambda u, v: M(u, v)
    disc(b, .47, .80, .07, off, 'Lettering', 8)
    b_pts = [(.42, .70), (.52, .70), (.52, .46), (.72, .46), (.80, .22), (.72, .19), (.65, .38), (.42, .38)]
    b.add([off(*p) for p in b_pts], [tuple(range(len(b_pts)))], 'Lettering')
    ring(b, .44, .30, .15, .20, off, 'Lettering', 12)

deco = Builder()
# ---------- checker band: two staggered rows of white quads on yellow
SQ = .07
ROWS = 2
def checker(y0, y1, sx):
    n = int(round((y1 - y0) / SQ))
    y_step = (y1 - y0) / n
    for i in range(n):
        for r in range(ROWS):
            if (i + r) % 2: continue
            ya = y0 + i * y_step; yb = ya + y_step
            z0 = BELT - (r + 1) * SQ; z1 = BELT - r * SQ
            x0 = sx * (hw(z0) + .0025); x1 = sx * (hw(z1) + .0025)
            q = [(x0, ya, z0), (x0, yb, z0), (x1, yb, z1), (x1, ya, z1)]
            deco.add(q, [(0, 1, 2, 3) if sx > 0 else (3, 2, 1, 0)], 'Checker_White')
# right side: door to door to rear corner; left side: full length
for a, b_ in ((.51, 4.04), (-3.86, -.83), (-5.60, -5.14)): checker(a, b_, 1)
checker(-5.60, 5.32, -1)

# ---------- side logos, fleet numbers, access icons
logos(deco, map_right(1.05, 1.02), .17, 'Lettering_Dark')       # between mid door and front wheel
logos(deco, map_left(4.12, 1.02), .17, 'Lettering_Dark')
logos(deco, map_left(-.2, 1.02), .17, 'Lettering_Dark')
put_text(deco, 'D2500', .075, map_right(3.84 - .30, 1.27), 'Lettering_Dark', res=1, bold=.002)
put_text(deco, 'D2500', .075, map_left(3.88 + .0, 1.27), 'Lettering_Dark', res=1, bold=.002)
# ---------- access icons, doors
wheelchair(deco, 0, 1.20, .10, map_right(3.90, 0))
wheelchair(deco, 0, 1.20, .10, map_right(.55, 0))

# ---------- front panel
wf = logos(deco, map_front(.40, .885), .12, 'Lettering')
put_text(deco, 'D2500', .075, map_front(.68, 1.15, .003), 'Lettering', res=1, bold=.002, align='LEFT')
wheelchair(deco, -.96, 1.20, .095, map_front(0, 0, .004))
wheelchair(deco, -.85, 1.20, .095, map_front(0, 0, .004))

# ---------- rear panel
logos(deco, map_rear(-.72, 1.20), .17, 'Lettering_Dark')
put_text(deco, 'D2500', .09, map_rear(.56, 1.32), 'Lettering_Dark', res=1, bold=.003)

# ---------- plates (reused CapaCity plate meshes, baked and repositioned) + new text
def bake(name, newname, loc):
    src = bpy.data.objects.get(name)
    if not src:
        return bpy.data.objects.get(newname)
    me = src.data
    mw = src.matrix_world.copy()
    me.transform(mw)
    if mw.determinant() < 0: me.flip_normals()
    src.location = (0, 0, 0); src.rotation_euler = (0, 0, 0); src.scale = (1, 1, 1)
    cen = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
    me.transform(Matrix.Translation(Vector(loc) - cen))
    src.name = newname; me.name = newname
    src.hide_viewport = False; src.hide_render = False
    for c in list(src.users_collection): c.objects.unlink(src)
    coll('Bus_Body').objects.link(src)
    me.update()
    return src

PF = (0, fsurf(0, .44) + .006, .455)
PR = (0, rsurf(0, .60) - .006, .60)
pf = bake('Front_Plate', 'Bus_Plate_Front', PF)
pr = bake('Rear_Plate', 'Bus_Plate_Rear', PR)
fm_y = max(v.co.y for v in pf.data.vertices)
rm_y = min(v.co.y for v in pr.data.vertices)
PLATE = '34 IET 025'
put_text(deco, PLATE, .085, lambda u, v: (-u, fm_y + .001, PF[2] + v), 'Lettering', align='CENTER', oy=-.03, res=1, bold=.002)
put_text(deco, PLATE, .085, lambda u, v: (u, rm_y - .001, PR[2] + v), 'Lettering', align='CENTER', oy=-.03, res=1, bold=.002)

# ---------- LED dots (5x7 bitmap font)
FNT = {
 '2': ['01110','10001','00001','00110','01000','10000','11111'],
 '5': ['11111','10000','11110','00001','00001','10001','01110'],
 'G': ['01110','10001','10000','10111','10001','10001','01110'],
 'S': ['01111','10000','10000','01110','00001','00001','11110'],
 'A': ['01110','10001','10001','11111','10001','10001','10001'],
 'R': ['11110','10001','10001','11110','10100','10010','10001'],
 'I': ['01110','00100','00100','00100','00100','00100','01110'],
 'Y': ['10001','10001','01010','00100','00100','00100','00100'],
 'E': ['11111','10000','10000','11110','10000','10000','11111'],
 ' ': ['00000'] * 7,
}
def led_text(b, s, u0, v0, p, mapper, mname='Led_Amber', fill=.74):
    u = u0
    for ch in s:
        g = FNT[ch]
        for r, row_ in enumerate(g):
            for c, bit in enumerate(row_):
                if bit == '1':
                    a = u + c * p; v = v0 + (6 - r) * p
                    quad(b, a, a + p * fill, v, v + p * fill, mapper, mname)
        u += 6 * p
    return u

# Front board: board plate inset .022 -> dots inset .019
def mf(u, v): return (-u, fsurf(-u, v) - .019, v)
pr_ = .034; pd = .0245
u_end = led_text(deco, '25G', -.86, 2.60, pr_, mf)
led_text(deco, 'SARIYER', u_end + .06, 2.625, pd, mf)

# Side box next to the front door, in the upper pane of the first window bay
SB = Builder()
yb0, yb1, zb0, zb1 = 3.20, 3.86, 2.33, 2.60
def ms(u, v, off=.012): return (hw(v) - off, u, v)
SB.add([ms(yb0, zb0, .014), ms(yb1, zb0, .014), ms(yb1, zb1, .014), ms(yb0, zb1, .014)], [(0, 1, 2, 3)], 'Led_Board')
led_text(deco, '25G', yb0 + .07, zb0 + .05, .026, lambda u, v: ms(u, v, .012), fill=.78)
# Rear box behind the back glass, top centre
def mr(u, v, off=.0): return (u, rsurf(u, v) + .012 + off, v)
SB.add([mr(-.42, 2.46, .002), mr(.42, 2.46, .002), mr(.42, 2.68, .002), mr(-.42, 2.68, .002)], [(0, 1, 2, 3)], 'Led_Board')
led_text(deco, '25G', -.30, 2.49, .03, mr, fill=.78)
sb = SB.build('Bus_Led_Boards', 'Bus_Lights')
d = deco.build('Bus_Decals', 'Bus_Body')
print('decals', tris(d), tris(sb), total_tris())
