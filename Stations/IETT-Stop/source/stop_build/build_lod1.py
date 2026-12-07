# Collection Stop_LOD1: one object, two materials (opaque atlas, translucent atlas). Same outer dimensions as LOD0.
LOD1 = coll('Stop_LOD1'); wipe(LOD1)
B1 = MB()
O, T = 'Stop_LOD1_Opaque', 'Stop_LOD1_Trans'
def t2(path, r, sides=6, caps=(False, False), cell='STEEL_L1'):
    B1.tube(path, r, sides=sides, caps=caps, cell=cell, mat=O)
# platform
PX, PD = 3.2, 2.40
B1.quad((-PX, .15, H), (PX, .15, H), (PX, PD, H), (-PX, PD, H), 'PAVE', O)
B1.quad((-PX, 0, H), (PX, 0, H), (PX, .15, H), (-PX, .15, H), 'KERB', O)
B1.quad((-PX, 0, 0), (PX, 0, 0), (PX, 0, H), (-PX, 0, H), 'KERB', O)
B1.quad((PX, PD, 0), (-PX, PD, 0), (-PX, PD, H), (PX, PD, H), 'CONC', O)
B1.quad((-PX, PD, 0), (-PX, 0, 0), (-PX, 0, H), (-PX, PD, H), 'CONC', O)
B1.quad((PX, 0, 0), (PX, PD, 0), (PX, PD, H), (PX, 0, H), 'CONC', O)
# posts
t2(vert(POST_X, FRONT_Y, 0, TUBE_Z - .01), POST_R, 8)
t2(vert(POST_X, REAR_Y, 0, rz(.915) - .02), POST_R, 8)
# CLP: frame ring plus poster, both faces
cx = POST_X + .02; x0, x1 = cx - CLP_T/2, cx + CLP_T/2
y0, y1, z0, z1 = CLP_Y0, CLP_Y1, Z(CLP_Z0), Z(CLP_Z1)
F = .07; yi0, yi1, zi0, zi1 = y0+F, y1-F, z0+F, z1-F
K = {'cell':'BLACK','mat':O}
B1.quad((x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0), **K); B1.quad((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1), **K)
B1.quad((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1), **K); B1.quad((x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1), **K)
for x, sgn in ((x0, -1), (x1, 1)):
    for q in (((y0,z0),(y1,z0),(yi1,zi0),(yi0,zi0)), ((y1,z0),(y1,z1),(yi1,zi1),(yi1,zi0)), ((y1,z1),(y0,z1),(yi0,zi1),(yi1,zi1)), ((y0,z1),(y0,z0),(yi0,zi0),(yi0,zi1))):
        pts = [(x, a, b) for a, b in q]
        if sgn < 0: pts = pts[::-1]
        B1.quad(*pts, **K)
    if sgn < 0:
        B1.quad((x,yi1,zi0),(x,yi0,zi0),(x,yi0,zi1),(x,yi1,zi1),'POSTER',O)
    else:
        B1.quad((x,yi0,zi0),(x,yi1,zi0),(x,yi1,zi1),(x,yi0,zi1),'POSTER',O)
# roof: ribs as thin 3-sided sweeps on 5 segments, rim, beam, tube, gutter, sheet (single layer)
ts1 = [i / 5 for i in range(6)]
tri = [(-.02, -.015), (.02, -.015), (0, .015)]
for x in RIBS:
    B1.sweep([(x, ry(t), Z(rz(t) - .016)) for t in ts1], tri, cell='GREY', mat=O, caps=(False, False), up=(0,0,1))
for x in (ROOF_X0, ROOF_X1):
    B1.sweep([(x, ry(t), Z(rz(t) - .018)) for t in ts1], [(-.004,-.03),(.004,-.03),(.004,.03),(-.004,.03)], cell='STEEL_L1', mat=O, caps=(False, False), up=(0,0,1))
bz = rz(SHEET_T0)
B1.box((ROOF_X0, ry(SHEET_T0)-.03, Z(bz-.075)), (ROOF_X1, ry(SHEET_T0)+.03, Z(bz-.028)), 'GREY', O, skip=('-x','+x'))
B1.tube([(ROOF_X0-.03, ROOF_Y0, Z(TUBE_Z)), (ROOF_X1+.03, ROOF_Y0, Z(TUBE_Z))], TUBE_R, sides=6, caps=(True, True), cell='STEEL_L1', mat=O)
B1.box((ROOF_X0-.008, ROOF_Y1-.02, Z(rz(1)-.062)), (ROOF_X1+.008, ROOF_Y1+.08, Z(rz(1)+.026)), 'STEEL_L1', O)
tt1 = [SHEET_T0 + (1 - SHEET_T0) * i / 5 for i in range(6)]
for ta, tb in zip(tt1, tt1[1:]):
    va, vb = (ta-SHEET_T0)/(1-SHEET_T0), (tb-SHEET_T0)/(1-SHEET_T0)
    B1.quad((ROOF_X0, ry(tb), Z(rz(tb)+.002)), (ROOF_X1, ry(tb), Z(rz(tb)+.002)), (ROOF_X1, ry(ta), Z(rz(ta)+.002)), (ROOF_X0, ry(ta), Z(rz(ta)+.002)), 'DUST', T, uv=((0,vb),(1,vb),(1,va),(0,va)))
# glass + joints (single layer)
for i, c in enumerate(('GLASS_PLAIN', 'GLASS_IBB', 'GLASS_IETT', 'GLASS_PLAIN')):
    a = WALL_X0 + PANEL_W * i; b = a + PANEL_W
    B1.quad((a, WALL_Y, Z(GLASS_Z0)), (b, WALL_Y, Z(GLASS_Z0)), (b, WALL_Y, Z(GLASS_Z1)), (a, WALL_Y, Z(GLASS_Z1)), c, T)
for x in JOINTS + [WALL_X1]:
    B1.box((x-.016, WALL_Y-.012, Z(0)), (x+.016, WALL_Y+.012, Z(rz(.915)-.03)), 'STEEL_L1', O, skip=('-z','+z'))
# bench: tray and back flange, cheeks, dividers, leg, rails
xb0, xb1 = BENCH_X0, BENCH_X1
prof = [(1.505,.436),(1.505,.462),(1.522,.474),(1.90,.442),(1.945,.565)]
for i in range(len(prof) - 1):
    (ya, za), (yb, zb) = prof[i], prof[i+1]
    B1.quad((xb0,ya,Z(za)),(xb1,ya,Z(za)),(xb1,yb,Z(zb)),(xb0,yb,Z(zb)), 'STEEL_L1', O)
B1.quad((xb1,1.505,Z(.436)),(xb0,1.505,Z(.436)),(xb0,1.945,Z(.42)),(xb1,1.945,Z(.42)),'STEEL_L1',O)
B1.quad((xb1,1.945,Z(.42)),(xb0,1.945,Z(.42)),(xb0,1.945,Z(.60)),(xb1,1.945,Z(.60)),'STEEL_L1',O)
for x, sgn in ((xb0, -1), (xb1, 1)):
    pts = [(1.505,.436),(1.505,.462),(1.80,.56),(1.945,.60),(1.945,.42)]
    pp = [(x, y, Z(z)) for y, z in pts]
    B1.face(pp if sgn > 0 else pp[::-1], [cell_uv('STEEL_L1', .5, .5)] * 5, O)
for x in (xb0 + .02, xb0 + (xb1-xb0)*.25, xb0 + (xb1-xb0)*.5, xb0 + (xb1-xb0)*.75, xb1 - .02):
    B1.sweep([(x, RAIL_Y, Z(RAIL_Z)), (x, 1.83, Z(.70)), (x, 1.68, Z(.575)), (x, 1.555, Z(.492))], circle(.011, 3), cell='STEEL_L1', mat=O, caps=(False, False))
t2(vert(JOINTS[1], 1.72, 0, .44), .03, 6)
t2([(POST_X+POST_R-.005, RAIL_Y, Z(RAIL_Z)), (UP_X, RAIL_Y, Z(RAIL_Z))], RAIL_R, 5)
HZ = .98
hand = [(UP_X, RAIL_Y, Z(0)), (UP_X, RAIL_Y, Z(HZ-.12))] + bez((UP_X, RAIL_Y, Z(HZ-.14)), (UP_X, RAIL_Y, Z(HZ)), (UP_X, RAIL_Y-.14, Z(HZ)), 2)[1:] + \
       [(UP_X, 1.48, Z(HZ))] + bez((UP_X, 1.48, Z(HZ)), (UP_X, COL_Y, Z(HZ)), (COL_X-COL_W/2+.005, COL_Y, Z(HZ)), 3)[1:]
t2(hand, RAIL_R, 5)
# column, panels, sign
cx0, cx1, cy0, cy1 = COL_X-COL_W/2, COL_X+COL_W/2, COL_Y-COL_D/2, COL_Y+COL_D/2
B1.box((cx0, cy0, Z(0)), (cx1, cy1, Z(COL_TOP)), 'STEEL_L1', O, skip=('-z',))
B1.box((COL_X-.05, COL_Y-.05, Z(COL_TOP)), (COL_X+.05, COL_Y+.05, Z(rz((COL_Y-ROOF_Y0)/(ROOF_Y1-ROOF_Y0))-.02)), 'STEEL_L1', O, skip=('-z','+z'))
# panels stand 20 mm proud so the app's depth buffer keeps them apart at 300 m; rings, nothing behind the lit quad
py = cy0 - .020; px_ = cx0 - .020
B1.ring(lambda a, b: (a, py, Z(b)), COL_X-.14, COL_X+.14, .74, 2.24, COL_X-.12, COL_X+.12, .90, 1.72, 'BLACK', O)
B1.quad((COL_X-.12, py, Z(.90)), (COL_X+.12, py, Z(.90)), (COL_X+.12, py, Z(1.72)), (COL_X-.12, py, Z(1.72)), 'INFO', O)
B1.ring(lambda a, b: (px_, a, Z(b)), COL_Y+.15, COL_Y-.15, 1.08, 2.02, COL_Y+.12, COL_Y-.12, 1.14, 1.96, 'BLACK', O)
B1.quad((px_, COL_Y+.12, Z(1.14)), (px_, COL_Y-.12, Z(1.14)), (px_, COL_Y-.12, Z(1.96)), (px_, COL_Y+.12, Z(1.96)), 'INFO', O)
tz0, tz1 = 2.92, 3.24
t2(vert(COL_X, COL_Y, rz((COL_Y-ROOF_Y0)/(ROOF_Y1-ROOF_Y0))-.02, tz0), .02, 4)
B1.box((COL_X-.20, COL_Y-.07, Z(tz0)), (COL_X+.20, COL_Y+.07, Z(tz1)), 'STEEL_L1', O, skip=('-y','+y'))
B1.quad((COL_X-.20, COL_Y-.07, Z(tz0)), (COL_X+.20, COL_Y-.07, Z(tz0)), (COL_X+.20, COL_Y-.07, Z(tz1)), (COL_X-.20, COL_Y-.07, Z(tz1)), 'SIGN', O)
B1.quad((COL_X+.20, COL_Y+.07, Z(tz0)), (COL_X-.20, COL_Y+.07, Z(tz0)), (COL_X-.20, COL_Y+.07, Z(tz1)), (COL_X+.20, COL_Y+.07, Z(tz1)), 'SIGN', O)
# plate as a plain white quad, hangers as thin sticks
PL_X, PL_Y, PL_W, PL_H, PL_Z = (JOINTS[0]+JOINTS[1])/2, 2.03, .70, .16, 2.42
B1.quad((PL_X-PL_W/2, PL_Y, Z(PL_Z-PL_H/2)), (PL_X+PL_W/2, PL_Y, Z(PL_Z-PL_H/2)), (PL_X+PL_W/2, PL_Y, Z(PL_Z+PL_H/2)), (PL_X-PL_W/2, PL_Y, Z(PL_Z+PL_H/2)), 'WHITE', O)
B1.build('Stop_LOD1_Body', LOD1, sharp_deg=66)
