# Builds collection Stop_LOD0: one object per material so one draw call per material.
# Convention: +X along kerb (CLP end -X, column end +X), road on -Y, shelter opening faces -Y, z=0 road surface.
def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c
def wipe(c):
    for o in list(c.objects):
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0: bpy.data.meshes.remove(me)
LOD0 = coll('Stop_LOD0'); wipe(LOD0)
ST, MA, GL, RF, LI = MB(), MB(), MB(), MB(), MB()
S = {'cell':'STEEL','mat':'Stop_Steel'}
def vert(x, y, z0, z1):
    return [(x, y, Z(z0)), (x, y, Z(z1))]
def plate(x, y, w=.22, d=.22, t=.012, bolts=True):
    ST.box((x-w/2, y-d/2, Z(0)), (x+w/2, y+d/2, Z(t)), skip=('-z',), **S)
    if bolts:
        for sx in (-1, 1):
            for sy in (-1, 1):
                bx, by = x+sx*(w/2-.025), y+sy*(d/2-.025)
                ST.tube(vert(bx, by, t, t+.012), .011, sides=6, caps=(False, True), **S)
def weld(x, y, z, r, h=.012, sides=16):
    ST.tube(vert(x, y, z, z+h), r+.005, sides=sides, caps=(False, True), **S)

# ---- platform (concrete / tiles, kerb band)
PX, PD = 3.2, 2.40
MA.quad((-PX, .15, H), (PX, .15, H), (PX, PD, H), (-PX, PD, H), 'PAVE', 'Stop_Matte')
MA.quad((-PX, 0, H), (PX, 0, H), (PX, .15, H), (-PX, .15, H), 'KERB', 'Stop_Matte')
MA.quad((-PX, 0, 0), (PX, 0, 0), (PX, 0, H), (-PX, 0, H), 'KERB', 'Stop_Matte')
MA.quad((PX, PD, 0), (-PX, PD, 0), (-PX, PD, H), (PX, PD, H), 'CONC', 'Stop_Matte')
MA.quad((-PX, PD, 0), (-PX, 0, 0), (-PX, 0, H), (-PX, PD, H), 'CONC', 'Stop_Matte')
MA.quad((PX, 0, 0), (PX, PD, 0), (PX, PD, H), (PX, 0, H), 'CONC', 'Stop_Matte')

# ---- CLP-end posts
for y, top in ((FRONT_Y, TUBE_Z - .01), (REAR_Y, rz(.915) - .02)):
    plate(POST_X, y)
    weld(POST_X, y, .012, POST_R)
    ST.tube(vert(POST_X, y, 0, top), POST_R, sides=16, caps=(False, True), **S)
    ST.tube(vert(POST_X, y, top - .22, top - .17), POST_R + .006, sides=16, **S)   # sleeve collar near the head

# ---- CLP box (end wall, between the posts, frame black, poster on both faces)
cx = POST_X + .02
x0, x1 = cx - CLP_T/2, cx + CLP_T/2
y0, y1 = CLP_Y0, CLP_Y1
z0, z1 = Z(CLP_Z0), Z(CLP_Z1)
F, R = .07, .012
yi0, yi1, zi0, zi1 = y0+F, y1-F, z0+F, z1-F
B = {'cell':'BLACK','mat':'Stop_Matte'}
MA.quad((x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0), **B)   # underside
MA.quad((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1), **B)   # top
MA.quad((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1), **B)   # front edge
MA.quad((x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1), **B)   # rear edge
for x, xr, sgn in ((x0, x0+R, -1), (x1, x1-R, 1)):
    ring = [((y0,z0),(y1,z0),(yi1,zi0),(yi0,zi0)), ((y1,z0),(y1,z1),(yi1,zi1),(yi1,zi0)), ((y1,z1),(y0,z1),(yi0,zi1),(yi1,zi1)), ((y0,z1),(y0,z0),(yi0,zi0),(yi0,zi1))]
    for q in ring:
        pts = [(x, a, b) for a, b in q]
        if sgn < 0: pts = pts[::-1]
        MA.quad(*pts, **B)
    rev = [((yi0,zi0),(yi1,zi0)), ((yi1,zi0),(yi1,zi1)), ((yi1,zi1),(yi0,zi1)), ((yi0,zi1),(yi0,zi0))]
    for (a, b) in rev:
        pts = [(x, *a), (x, *b), (xr, *b), (xr, *a)]
        if sgn > 0: pts = pts[::-1]
        MA.quad(*pts, **B)
    if sgn < 0:   # outer face, viewer looks along +X, right = -Y
        LI.quad((xr,yi1,zi0),(xr,yi0,zi0),(xr,yi0,zi1),(xr,yi1,zi1),'POSTER','Stop_Lit')
    else:         # inner face, viewer looks along -X, right = +Y
        LI.quad((xr,yi0,zi0),(xr,yi1,zi0),(xr,yi1,zi1),(xr,yi0,zi1),'POSTER','Stop_Lit')
for yy in (y0, y1):   # brackets frame-to-post
    pass
for z_ in (CLP_Z0 + .30, CLP_Z1 - .30):
    ST.box((cx-.02, CLP_Y0-.02, Z(z_)), (cx+.02, CLP_Y0+.01, Z(z_+.06)), **S)
    ST.box((cx-.02, CLP_Y1-.01, Z(z_)), (cx+.02, CLP_Y1+.02, Z(z_+.06)), **S)

# ---- roof: ribs, rim, beam, sheet, gutter, front tube
NR = 12
ts = [i / NR for i in range(NR + 1)]
for x in RIBS:
    MA.sweep([(x, ry(t), Z(rz(t) - .016)) for t in ts], [(-.02,-.015),(.02,-.015),(.02,.015),(-.02,.015)], cell='GREY', mat='Stop_Matte', up=(0,0,1))
    ST.box((x-.025, ROOF_Y0-.03, Z(rz(0)-.005)), (x+.025, ROOF_Y0+.03, Z(TUBE_Z-.005)), **S)  # saddle under the tube
for x in (ROOF_X0, ROOF_X1):
    ST.sweep([(x, ry(t), Z(rz(t) - .018)) for t in ts], [(-.004,-.03),(.004,-.03),(.004,.03),(-.004,.03)], up=(0,0,1), **S)
# front beam under the ribs (dark), roof tube on top
bz = rz(SHEET_T0)
MA.box((ROOF_X0, ry(SHEET_T0)-.03, Z(bz-.075)), (ROOF_X1, ry(SHEET_T0)+.03, Z(bz-.028)), 'GREY', 'Stop_Matte')
tube_y = ROOF_Y0
ST.tube([(ROOF_X0-.03, tube_y, Z(TUBE_Z)), (ROOF_X1+.03, tube_y, Z(TUBE_Z))], TUBE_R, sides=14, **S)
for x in (ROOF_X0-.03, ROOF_X1+.03):
    ST.tube([(x, tube_y, Z(TUBE_Z)), (x + (.012 if x > 0 else -.012), tube_y, Z(TUBE_Z))], TUBE_R-.004, sides=14, caps=(False, True), **S)
# gutter: rolled-lip channel along the rear edge
gp = [(-.008,-.005),(0,-.04),(.02,-.058),(.06,-.058),(.078,-.04),(.085,.015),(.092,.018),(.092,.03),(.078,.03),(.072,-.025),(.058,-.045),(.024,-.045),(.012,-.03),(.004,0)]
ST.sweep([(ROOF_X0-.008, ROOF_Y1-.012, Z(rz(1)-.004)), (ROOF_X1+.008, ROOF_Y1-.012, Z(rz(1)-.004))], [(-a,-b) for a, b in gp], up=(0,0,1), **S)
# sheet: single layer, translucent, bays split at the ribs
xs = [ROOF_X0] + RIBS + [ROOF_X1]
tt = [SHEET_T0 + (1 - SHEET_T0) * i / 9 for i in range(10)]
L = ROOF_X1 - ROOF_X0
for xa, xb in zip(xs, xs[1:]):
    for ta, tb in zip(tt, tt[1:]):
        ua, ub = (xa-ROOF_X0)/L, (xb-ROOF_X0)/L
        va, vb = (ta-SHEET_T0)/(1-SHEET_T0), (tb-SHEET_T0)/(1-SHEET_T0)
        # winding so the normal points up
        RF.quad((xa, ry(tb), Z(rz(tb)+.002)), (xb, ry(tb), Z(rz(tb)+.002)), (xb, ry(ta), Z(rz(ta)+.002)), (xa, ry(ta), Z(rz(ta)+.002)), 'DUST', 'Stop_Roof', uv=((ua,vb),(ub,vb),(ub,va),(ua,va)))

# ---- rear wall: 4 glass panels, single layer, atlas alpha
cells = ['GLASS_PLAIN', 'GLASS_IBB', 'GLASS_IETT', 'GLASS_PLAIN']
for i, c in enumerate(cells):
    a = WALL_X0 + PANEL_W * i + .004; b = WALL_X0 + PANEL_W * (i + 1) - .004
    GL.quad((a, WALL_Y, Z(GLASS_Z0)), (b, WALL_Y, Z(GLASS_Z0)), (b, WALL_Y, Z(GLASS_Z1)), (a, WALL_Y, Z(GLASS_Z1)), c, 'Stop_Glass')
for x in JOINTS + [WALL_X1]:
    ST.box((x-.016, WALL_Y-.012, Z(GLASS_Z0-.02)), (x+.016, WALL_Y+.012, Z(GLASS_Z1+.005)), **S)      # joint strip
    ST.tube(vert(x, WALL_Y, 0, GLASS_Z0-.02), .013, sides=8, caps=(False, False), **S)                # short leg
    plate(x, WALL_Y, w=.07, d=.07, t=.008, bolts=False)
ST.box((WALL_X0-.03, WALL_Y-.01, Z(GLASS_Z0+.12)), (WALL_X0+.03, WALL_Y+.01, Z(GLASS_Z0+.18)), **S)  # clips to the rear post
ST.box((WALL_X0-.03, WALL_Y-.01, Z(GLASS_Z1-.18)), (WALL_X0+.03, WALL_Y+.01, Z(GLASS_Z1-.12)), **S)
# hangers: hook rods from the rib down to a clamp on the glass head
RAILZ = 2.55
ST.tube([(WALL_X0, 2.05, Z(RAILZ)), (WALL_X1, 2.05, Z(RAILZ))], .0125, sides=8, **S)
for x in RIBS[:4] + [WALL_X1]:
    z0_ = rz((WALL_Y - ROOF_Y0) / (ROOF_Y1 - ROOF_Y0)) - .03
    hook = catmull([(x, WALL_Y, Z(z0_)), (x, WALL_Y+.022, Z(z0_-.03)), (x, WALL_Y-.018, Z(z0_-.075)), (x, WALL_Y-.022, Z(z0_-.115)), (x, WALL_Y, Z(GLASS_Z1+.015))], per=2)
    ST.tube(hook, .007, sides=6, **S)
    ST.box((x-.03, WALL_Y-.017, Z(GLASS_Z1-.03)), (x+.03, WALL_Y+.017, Z(GLASS_Z1+.018)), **S)

# ---- bench: pressed tray, scooped seats, end cheeks
xb0, xb1 = BENCH_X0, BENCH_X1
top = [(1.505,.436),(1.505,.462),(1.522,.474),(1.60,.468),(1.70,.458),(1.80,.449),(1.90,.442),(1.925,.450),(1.935,.56),(1.945,.565)]
SEATS = 4; NX = 6
stations = [xb0 + (xb1-xb0) * i / (SEATS*NX) for i in range(SEATS*NX + 1)]
def scoop(x):
    f = ((x - xb0) / (xb1 - xb0) * SEATS) % 1.0
    return -.012 * math.sin(math.pi * f) ** 2
for i in range(len(top) - 1):
    (ya, za), (yb, zb) = top[i], top[i+1]
    seat = 2 <= i <= 5
    for xa, xc in zip(stations, stations[1:]):
        sa, sc = (scoop(xa), scoop(xc)) if 3 <= i <= 4 else (0, 0)
        sb_a, sb_c = (scoop(xa), scoop(xc)) if 2 <= i+1-1 <= 4 and i+1 in (3,4,5) else (0, 0)
        # front station (a) and rear station (b) of this strip take their own scoop depth
        def dz(k, x):
            return scoop(x) if k in (3, 4, 5) else 0
        pa = (xa, ya, Z(za + dz(i, xa))); pb = (xc, ya, Z(za + dz(i, xc)))
        pc = (xc, yb, Z(zb + dz(i+1, xc))); pd = (xa, yb, Z(zb + dz(i+1, xa)))
        if seat:
            ua, uc = (xa-xb0)/(xb1-xb0), (xc-xb0)/(xb1-xb0)
            va, vb = (ya-top[2][0])/(top[6][0]-top[2][0]), (yb-top[2][0])/(top[6][0]-top[2][0])
            ST.quad(pa, pb, pc, pd, 'BENCH', 'Stop_Steel', uv=((ua,va),(uc,va),(uc,vb),(ua,vb)))
        else:
            ST.quad(pa, pb, pc, pd, 'STEEL', 'Stop_Steel', uv=(((xa-xb0)/(xb1-xb0),0),((xc-xb0)/(xb1-xb0),0),((xc-xb0)/(xb1-xb0),.1),((xa-xb0)/(xb1-xb0),.1)))
# underside and back of the sheet, plain
under = [(y, z - .020) for y, z in top]
for i in range(len(under) - 1):
    (ya, za), (yb, zb) = under[i], under[i+1]
    ST.quad((xb1,ya,Z(za)),(xb0,ya,Z(za)),(xb0,yb,Z(zb)),(xb1,yb,Z(zb)), **S)
# front closing face of the lip and top closing face of the back flange
ST.quad((xb1,top[0][0],Z(top[0][1])),(xb0,top[0][0],Z(top[0][1])),(xb0,under[0][0],Z(under[0][1])),(xb1,under[0][0],Z(under[0][1])), **S)
ST.quad((xb0,top[-1][0],Z(top[-1][1])),(xb1,top[-1][0],Z(top[-1][1])),(xb1,under[-1][0],Z(under[-1][1])),(xb0,under[-1][0],Z(under[-1][1])), **S)
# end cheeks: raked plate joining seat to back flange, both faces
cheek = [(1.505,.416),(1.505,.462),(1.60,.50),(1.80,.56),(1.945,.60),(1.945,.40),(1.70,.41)]
CU = [cell_uv('STEEL', .5+.3*math.cos(i), .5+.3*math.sin(i)) for i in range(len(cheek))]
for x, inward in ((xb0, .006), (xb1, -.006)):
    outer = [(x, y, Z(z)) for y, z in cheek]
    inner = [(x + inward, y, Z(z)) for y, z in cheek]
    # listed order faces -X
    ST.face(outer if inward > 0 else outer[::-1], CU, 'Stop_Steel')
    ST.face(inner[::-1] if inward > 0 else inner, CU, 'Stop_Steel')
# S-curve scoop dividers from the back rail down to the seat
DIV = [xb0 + .02, xb0 + (xb1-xb0)*.25, xb0 + (xb1-xb0)*.5, xb0 + (xb1-xb0)*.75, xb1 - .02]
for x in DIV:
    pts = catmull([(x, RAIL_Y, Z(RAIL_Z)), (x, 1.90, Z(.775)), (x, 1.83, Z(.70)), (x, 1.76, Z(.61)), (x, 1.68, Z(.575)), (x, 1.60, Z(.545)), (x, 1.555, Z(.492))], per=2)
    ST.tube(pts, .011, sides=8, **S)
    ST.tube(vert(x, 1.555, .462, .50), .014, sides=8, caps=(False, False), **S)   # foot sleeve on the seat
# centre leg, base plate, cross arm
LX = JOINTS[1]; LY = 1.72
plate(LX, LY, w=.20, d=.20)
weld(LX, LY, .012, .03)
ST.tube(vert(LX, LY, 0, .44), .03, sides=14, caps=(False, False), **S)
ST.box((LX-.025, 1.54, Z(.415)), (LX+.025, RAIL_Y, Z(.44)), **S)
ST.tube([(LX, RAIL_Y, Z(.43)), (LX, RAIL_Y, Z(RAIL_Z))], .012, sides=8, caps=(False, False), **S)

# ---- back rail and hand rail
ST.tube([(POST_X+POST_R-.005, RAIL_Y, Z(RAIL_Z)), (UP_X, RAIL_Y, Z(RAIL_Z))], RAIL_R, sides=12, caps=(False, False), **S)
plate(UP_X, RAIL_Y, w=.18, d=.18)
weld(UP_X, RAIL_Y, .012, RAIL_R)
HZ = .98
hand = [(UP_X, RAIL_Y, Z(0)), (UP_X, RAIL_Y, Z(HZ-.14))] + bez((UP_X, RAIL_Y, Z(HZ-.14)), (UP_X, RAIL_Y, Z(HZ)), (UP_X, RAIL_Y-.14, Z(HZ)), 5)[1:] + \
       [(UP_X, 1.48, Z(HZ))] + bez((UP_X, 1.48, Z(HZ)), (UP_X, COL_Y, Z(HZ)), (COL_X-COL_W/2+.005, COL_Y, Z(HZ)), 6)[1:]
ST.tube(hand, RAIL_R, sides=12, caps=(False, False), **S)
ST.tube([(COL_X-COL_W/2-.012, COL_Y, Z(HZ)), (COL_X-COL_W/2+.002, COL_Y, Z(HZ))], RAIL_R+.012, sides=12, caps=(True, False), **S)   # wall flange

# ---- column
ST.sweep(vert(COL_X, COL_Y, 0, COL_TOP), rrect(COL_D, COL_W, .025, seg=2), cell='STEEL2', mat='Stop_Steel', caps=(False, True))
ST.box((COL_X-COL_W/2-.03, COL_Y-COL_D/2-.03, Z(0)), (COL_X+COL_W/2+.03, COL_Y+COL_D/2+.03, Z(.014)), skip=('-z',), cell='STEEL2', mat='Stop_Steel')
ST.box((COL_X-.05, COL_Y-.05, Z(COL_TOP)), (COL_X+.05, COL_Y+.05, Z(rz((COL_Y-ROOF_Y0)/(ROOF_Y1-ROOF_Y0))-.02)), skip=('-z','+z'), **S)   # neck to the rib
fy = COL_Y - COL_D/2
fx = COL_X - COL_W/2
# road-facing panel: dark band with a flush lit window (ring, nothing behind the lit quad)
py = fy - .012
MA.ring(lambda a, b: (a, py, Z(b)), COL_X-.14, COL_X+.14, .74, 2.24, COL_X-.12, COL_X+.12, .90, 1.72, 'BLACK', 'Stop_Matte')
for q in (((COL_X-.14, fy, .74),(COL_X+.14, fy, .74),(COL_X+.14, py, .74),(COL_X-.14, py, .74)),
          ((COL_X-.14, py, 2.24),(COL_X+.14, py, 2.24),(COL_X+.14, fy, 2.24),(COL_X-.14, fy, 2.24)),
          ((COL_X+.14, py, .74),(COL_X+.14, fy, .74),(COL_X+.14, fy, 2.24),(COL_X+.14, py, 2.24)),
          ((COL_X-.14, fy, .74),(COL_X-.14, py, .74),(COL_X-.14, py, 2.24),(COL_X-.14, fy, 2.24))):
    MA.quad(*[(x_, y_, Z(z_)) for x_, y_, z_ in q], 'BLACK', 'Stop_Matte')
LI.quad((COL_X-.12, py, Z(.90)), (COL_X+.12, py, Z(.90)), (COL_X+.12, py, Z(1.72)), (COL_X-.12, py, Z(1.72)), 'INFO', 'Stop_Lit')
# bench-facing panel
px_ = fx - .012
MA.ring(lambda a, b: (px_, a, Z(b)), COL_Y+.15, COL_Y-.15, 1.08, 2.02, COL_Y+.12, COL_Y-.12, 1.14, 1.96, 'BLACK', 'Stop_Matte')
for q in (((fx, COL_Y-.15, 1.08),(px_, COL_Y-.15, 1.08),(px_, COL_Y+.15, 1.08),(fx, COL_Y+.15, 1.08)),
          ((px_, COL_Y-.15, 2.02),(fx, COL_Y-.15, 2.02),(fx, COL_Y+.15, 2.02),(px_, COL_Y+.15, 2.02)),
          ((fx, COL_Y-.15, 1.08),(fx, COL_Y-.15, 2.02),(px_, COL_Y-.15, 2.02),(px_, COL_Y-.15, 1.08)),
          ((px_, COL_Y+.15, 1.08),(px_, COL_Y+.15, 2.02),(fx, COL_Y+.15, 2.02),(fx, COL_Y+.15, 1.08))):
    MA.quad(*[(x_, y_, Z(z_)) for x_, y_, z_ in q], 'BLACK', 'Stop_Matte')
LI.quad((px_, COL_Y+.12, Z(1.14)), (px_, COL_Y-.12, Z(1.14)), (px_, COL_Y-.12, Z(1.96)), (px_, COL_Y+.12, Z(1.96)), 'INFO', 'Stop_Lit')
# top sign above the roof
tz0, tz1 = 2.92, 3.24
ST.tube(vert(COL_X, COL_Y, rz((COL_Y-ROOF_Y0)/(ROOF_Y1-ROOF_Y0))-.02, tz0), .02, sides=10, caps=(False, False), **S)
ST.box((COL_X-.20, COL_Y-.07, Z(tz0)), (COL_X+.20, COL_Y+.07, Z(tz1)), cell='STEEL2', mat='Stop_Steel', skip=('-y', '+y'))
ST.ring(lambda a, b: (a, COL_Y-.07, Z(b)), COL_X-.20, COL_X+.20, tz0, tz1, COL_X-.15, COL_X+.15, tz0+.01, tz1-.01, cell='STEEL2', mat='Stop_Steel')
ST.ring(lambda a, b: (a, COL_Y+.07, Z(b)), COL_X+.20, COL_X-.20, tz0, tz1, COL_X+.15, COL_X-.15, tz0+.01, tz1-.01, cell='STEEL2', mat='Stop_Steel')
LI.quad((COL_X-.15, COL_Y-.07, Z(tz0+.01)), (COL_X+.15, COL_Y-.07, Z(tz0+.01)), (COL_X+.15, COL_Y-.07, Z(tz1-.01)), (COL_X-.15, COL_Y-.07, Z(tz1-.01)), 'SIGN', 'Stop_Lit')
LI.quad((COL_X+.15, COL_Y+.07, Z(tz0+.01)), (COL_X-.15, COL_Y+.07, Z(tz0+.01)), (COL_X-.15, COL_Y+.07, Z(tz1-.01)), (COL_X+.15, COL_Y+.07, Z(tz1-.01)), 'SIGN', 'Stop_Lit')

# ---- name plate: hook rods, steel backing, plain quad with uv 0..1 (runtime texture in the app)
PL_X, PL_Y, PL_W, PL_H, PL_Z = (JOINTS[0]+JOINTS[1])/2, 2.03, .70, .16, 2.42
ST.box((PL_X-PL_W/2-.006, PL_Y-.001, Z(PL_Z-PL_H/2-.006)), (PL_X+PL_W/2+.006, PL_Y+.008, Z(PL_Z+PL_H/2+.006)), skip=('-y',), **S)
ST.ring(lambda a, b: (a, PL_Y-.001, Z(b)), PL_X-PL_W/2-.006, PL_X+PL_W/2+.006, PL_Z-PL_H/2-.006, PL_Z+PL_H/2+.006, PL_X-PL_W/2, PL_X+PL_W/2, PL_Z-PL_H/2, PL_Z+PL_H/2, cell='STEEL', mat='Stop_Steel')
for sx in (-.25, .25):
    ST.tube(catmull([(PL_X+sx, 2.05, Z(RAILZ-.014)), (PL_X+sx, 2.052, Z(RAILZ-.03)), (PL_X+sx, 2.038, Z(PL_Z+PL_H/2+.02)), (PL_X+sx, PL_Y+.005, Z(PL_Z+PL_H/2))], per=2), .004, sides=6, **S)

for b, name in ((ST, 'Stop_LOD0_Steel'), (MA, 'Stop_LOD0_Matte'), (GL, 'Stop_LOD0_Glass'), (RF, 'Stop_LOD0_Roof'), (LI, 'Stop_LOD0_Lit')):
    b.build(name, LOD0, sharp_deg=62)
PL = MB()
PL.face(((PL_X-PL_W/2, PL_Y-.001, Z(PL_Z-PL_H/2)), (PL_X+PL_W/2, PL_Y-.001, Z(PL_Z-PL_H/2)), (PL_X+PL_W/2, PL_Y-.001, Z(PL_Z+PL_H/2)), (PL_X-PL_W/2, PL_Y-.001, Z(PL_Z+PL_H/2))), ((0,0),(1,0),(1,1),(0,1)), 'Stop_NamePlate')
PL.build('Stop_NamePlate_Text', LOD0)
