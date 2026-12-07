exec(open(LIB).read())
# Decals as a handful of UV-mapped quads into the atlas (no mesh text)
OFF = .003
def m_right(y0, z0): return lambda u, v: (hw(z0 + v) + OFF, y0 + u, z0 + v)
def m_left(y0, z0):  return lambda u, v: (-(hw(z0 + v) + OFF), y0 - u, z0 + v)
def m_front(x0, z0, off=OFF): return lambda u, v: (x0 - u, fsurf(x0 - u, z0 + v) + off, z0 + v)
def m_rear(x0, z0, off=OFF):  return lambda u, v: (x0 + u, rsurf(x0 + u, z0 + v) - off, z0 + v)

u = UVBuilder()
def dq(cell, mapper, wid, hei, nx=1, m='Bus_Paint'):
    for i in range(nx):
        a, b = i / nx, (i + 1) / nx
        u.add([mapper(a * wid, 0), mapper(b * wid, 0), mapper(b * wid, hei), mapper(a * wid, hei)],
              [cell_uv(cell, a, 0), cell_uv(cell, b, 0), cell_uv(cell, b, 1), cell_uv(cell, a, 1)], m)

# ---------- checker band, tile = 8 squares (0.56 m) x 2 rows (0.14 m)
TILE, BH = .56, .14
Z0 = BELT - BH
def checker(y0, y1, sx):
    y = y0
    while y < y1 - 1e-4:
        yb = min(y + TILE, y1)
        fr = (yb - y) / TILE
        p = [(sx * (hw(Z0) + OFF), y, Z0), (sx * (hw(Z0) + OFF), yb, Z0), (sx * (hw(BELT) + OFF), yb, BELT), (sx * (hw(BELT) + OFF), y, BELT)]
        uv = [cell_uv('CHECK', 0, 0), cell_uv('CHECK', fr, 0), cell_uv('CHECK', fr, 1), cell_uv('CHECK', 0, 1)]
        if sx < 0: p = p[::-1]; uv = uv[::-1]
        u.add(p, uv, 'Bus_Paint')
        y = yb
for a, b in ((.51, 4.04), (-3.86, -.83), (-5.60, -5.14)): checker(a, b, 1)
checker(-5.60, 5.32, -1)

# ---------- logos, fleet, access
LW, LH = .95, .95 * 88 / 480
dq('LOGO_Y', m_right(.62, .92), LW, LH)
dq('LOGO_Y', m_left(1.22, .92), LW, LH)
dq('LOGO_Y', m_rear(-.62, 1.08), LW * .95, LH * .95, nx=4)
FW, FH = .26, .08
dq('FLEET_Y', m_right(3.48, 1.26), FW, FH)
dq('FLEET_Y', m_left(3.92, 1.26), FW, FH)
dq('FLEET_Y', m_rear(.40, 1.27), FW, FH, nx=2)
dq('FLEET_B', m_front(.80, 1.015, .004), FW * .9, FH * .9, nx=2)
for fn in (m_right(3.86, 1.22), m_right(.55, 1.22)): dq('ACC', fn, .10, .10)
dq('ACC', m_front(1.0, 1.205, .004), .095, .095, nx=2)
dq('ACC', m_front(.89, 1.205, .004), .095, .095, nx=2)
dq('LOGO_B', m_front(.40, .83), .80, .80 * 88 / 480, nx=6)

# ---------- plates
PF = (0, fsurf(0, .44) + .006, .455)
PR = (0, rsurf(0, .60) - .006, .60)
pf = bpy.data.objects.get('Bus_Plate_Front'); pr = bpy.data.objects.get('Bus_Plate_Rear')
fm_y = max(v.co.y for v in pf.data.vertices) + .0015
rm_y = min(v.co.y for v in pr.data.vertices) - .0015
for sgn, yy, zc in ((-1, fm_y, PF[2]), (1, rm_y, PR[2])):
    p = [(sgn * -.345, yy, zc - .07), (sgn * .345, yy, zc - .07), (sgn * .345, yy, zc + .07), (sgn * -.345, yy, zc + .07)]
    u.add(p, [cell_uv('PLATE', 0, 0), cell_uv('PLATE', 1, 0), cell_uv('PLATE', 1, 1), cell_uv('PLATE', 0, 1)], 'Bus_Paint')

# ---------- LED signs: emissive quads onto atlas cells
xs = [-.92 + 1.84 * i / 8 for i in range(9)]
z0, z1 = 2.565, 2.865
for a, b in zip(xs, xs[1:]):
    p = [(-a, fsurf(a, z0) - .019, z0), (-b, fsurf(b, z0) - .019, z0), (-b, fsurf(b, z1) - .019, z1), (-a, fsurf(a, z1) - .019, z1)]
    fa, fb = (a + .92) / 1.84, (b + .92) / 1.84
    u.add(p, [cell_uv('LED_F', fa, 0), cell_uv('LED_F', fb, 0), cell_uv('LED_F', fb, 1), cell_uv('LED_F', fa, 1)], 'Led')
# side box in the first right-hand window's upper pane
yb0, yb1, zb0 = 3.20, 3.86, 2.334
zb1 = zb0 + .264
xs0, xs1 = hw(zb0) - .013, hw(zb1) - .013
u.add([(xs0, yb0, zb0), (xs0, yb1, zb0), (xs1, yb1, zb1), (xs1, yb0, zb1)],
      [cell_uv('LED_S', 0, 0), cell_uv('LED_S', 1, 0), cell_uv('LED_S', 1, 1), cell_uv('LED_S', 0, 1)], 'Led')
# rear box just outside the back glass
rb0, rb1 = 2.42, 2.684
xr = [-.33, 0, .33]
for a, b in zip(xr, xr[1:]):
    fa, fb = (a + .33) / .66, (b + .33) / .66
    ya0, yb0_ = rsurf(a, rb0) + .012, rsurf(b, rb0) + .012
    ya1, yb1_ = rsurf(a, rb1) + .012, rsurf(b, rb1) + .012
    u.add([(a, ya0, rb0), (b, yb0_, rb0), (b, yb1_, rb1), (a, ya1, rb1)],
          [cell_uv('LED_S', fa, 0), cell_uv('LED_S', fb, 0), cell_uv('LED_S', fb, 1), cell_uv('LED_S', fa, 1)], 'Led')

for n in ('Bus_Decals', 'Bus_Led_Boards'): replace_obj(n)
d = u.build('Bus_Decals', 'Bus_Body')
print('decals', tris(d), 'quads', len(d.data.polygons))
