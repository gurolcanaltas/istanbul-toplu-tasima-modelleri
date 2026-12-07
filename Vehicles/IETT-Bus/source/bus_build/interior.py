exec(open(LIB).read())
seat = Builder(); fur = Builder(); poles = Builder()
FL = .41

def seat_unit(cx, y, base, sy=1, w=.43, m='Seat_Fabric'):
    """Forward (+Y for sy=1) moulded seat: extruded side profile plus a shell back and pedestal."""
    # profile (d, h): d = distance forward from seat back, h above base
    prof = [(-.02, .02), (.40, .02), (.44, .06), (.44, .11), (.40, .13), (.06, .10), (.02, .13),
            (-.05, .55), (-.075, .90), (-.05, .96), (-.11, .96), (-.14, .90), (-.11, .50), (-.06, .10)]
    n = len(prof)
    x0, x1 = cx - w / 2, cx + w / 2
    v = []
    for x in (x0, x1):
        for d, h in prof:
            v.append((x, y + sy * d, base + h))
    f = [tuple(range(n)) if sy < 0 else tuple(range(n - 1, -1, -1)),
         tuple(range(2 * n - 1, n - 1, -1)) if sy < 0 else tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        q = (i, j, j + n, i + n)
        f.append(q if sy > 0 else q[::-1])
    seat.add(v, f, m)
    # shell rear plate on the back
    seat.box(x0 + .02, x1 - .02, min(y - sy * .13, y - sy * .09), max(y - sy * .13, y - sy * .09), base + .25, base + .86, 'Seat_Shell')

def pedestal(cx, y, base, w=.86):
    fur.box(cx - w / 2 + .05, cx + w / 2 - .05, y - .05, y + .36, FL, base + .02, 'Seat_Shell')

# floor + ceiling + inner linings
fur.box(-.60, .60, -5.86, 5.70, FL - .004, FL + .002, 'Interior_Floor')
for sg in (-1, 1):
    x0, x1 = sorted((sg * .60, sg * 1.22))
    for y0, y1 in ((AXLE_F + .82, 5.50), (AXLE_R + .82, AXLE_F - .82), (-5.66, AXLE_R - .82)):
        fur.box(x0, x1, y0, y1, FL - .004, FL + .002, 'Interior_Floor')
fur.box(-1.17, 1.17, -5.66, 5.30, 2.682, 2.70, 'Interior_Ceiling')
# light strips on the ceiling
for sx in (-1, 1):
    fur.box(sx * .55 - .04, sx * .55 + .04, -5.2, 4.3, 2.672, 2.682, 'Lamp_White')

# Left (driver side) double seats, right double seats between doors
def row(cx, y, base=.79, seats=2):
    pedestal(cx, y, base, .43 * seats + .05)
    if seats == 2:
        seat_unit(cx - .22, y, base); seat_unit(cx + .22, y, base)
    else:
        seat_unit(cx, y, base)
    # grab bar on top of the back
    top = base + .985
    poles.tube([(cx - .215 * seats + .05, y - .09, top), (cx + .215 * seats - .05, y - .09, top)], .013, 6, 'Pole_Yellow')

LEFT = [3.7, 2.2, 1.42, .64, -.14, -.92, -1.70, -3.5, -4.28]
RIGHT = [3.36-1.2, 1.38, .60, -1.10, -1.88, -3.52 ]
for y in LEFT:
    if abs(y - AXLE_F) < .85 or abs(y - AXLE_R) < .85: continue
    row(-.72, y)
for y in RIGHT:
    if abs(y - AXLE_F) < .85 or abs(y - AXLE_R) < .85: continue
    if y < -3.3: continue
    row(.72, y)
# seats on the wheel housings (raised)
for cx, y in ((-.72, AXLE_F - .06), (.72, AXLE_F - .06), (-.72, AXLE_R - .1), (.72, AXLE_R - .1)):
    x0, x1 = sorted((cx * (.28 / .72), cx * (.60 / .72)))
    fur.box(x0, x1, y - .15, y + .50, FL, 1.30, 'Seat_Shell')
    seat_unit(cx - .22, y, 1.30, w=.42); seat_unit(cx + .22, y, 1.30, w=.42)
# rear bench on a podium
fur.box(-1.20, 1.20, -5.66, -5.25, FL, .98, 'Seat_Shell')
fur.box(-1.0, 1.0, -5.86, -5.66, FL, .98, 'Seat_Shell')
for k in range(5):
    seat_unit(-.92 + .46 * k, -5.40, .98, w=.43)
# rear bulkhead above the bench so the rear glass reads dark
fur.box(-1.0, 1.0, -5.84, -5.80, .98, 2.68, 'Rubber')

# Driver cab: dash, partition, seat, steering wheel
fur.box(-1.0, 1.0, 5.40, 5.70, FL, 1.03, 'Seat_Shell')
fur.box(-1.17, -.20, 5.20, 5.42, FL, 1.26, 'Seat_Shell')
fur.box(-1.0, -.30, 5.30, 5.58, 1.26, 1.30, 'Rubber')
fur.box(.30, 1.0, 5.45, 5.70, 1.03, 1.14, 'Rubber')
fur.box(-1.20, -.22, 4.28, 4.32, FL, 1.60, 'Interior_Wall')
fur.box(-.25, -.22, 4.28, 4.32, 1.60, 2.68, 'Pole_Yellow')
seat_unit(-.72, 4.72, .78, w=.50, m='Seat_Shell')
fur.box(-.88, -.56, 4.62, 4.98, FL, .79, 'Rubber')
# steering wheel ring tilted
pts = []
sc = Vector((-.72, 5.12, 1.28))
for i in range(13):
    a = 2 * math.pi * i / 12
    pts.append(sc + Vector((.23 * math.cos(a), .23 * math.sin(a) * .35, .23 * math.sin(a) * .94)))
poles.tube(pts, .016, 6, 'Rubber', caps=False)
poles.tube([sc + Vector((0, .0, 0)), Vector((-.72, 5.42, 1.05))], .03, 6, 'Rubber')
# ticket validator + yellow poles
poles.tube([(-.20, 5.30, FL), (-.20, 5.30, 2.68)], .019, 8, 'Pole_Yellow')
for y in (3.88, .56, -.88, -3.82):
    poles.tube([(.84, y, FL), (.84, y, 2.68)], .019, 8, 'Pole_Yellow')
for y in (2.9, -.5, -2.3, -4.6):
    poles.tube([(-.20, y, FL), (-.20, y, 2.68)], .019, 8, 'Pole_Yellow')
for y in (1.0, -1.4):
    poles.tube([(.22, y, FL), (.22, y, 2.68)], .019, 8, 'Pole_Yellow')
# overhead rails both sides
for x in (-.48, .48):
    poles.tube([(x, 4.25, 2.2), (x, 4.25, 2.68)], .015, 6, 'Pole_Yellow')
    poles.tube([(x, 4.25, 2.2), (x, -5.0, 2.2)], .015, 6, 'Pole_Yellow')
    poles.tube([(x, -5.0, 2.2), (x, -5.0, 2.68)], .015, 6, 'Pole_Yellow')
# low rails at the door zones
for y0, y1 in ((3.98, 4.15), (.46, .62), (-.92, -.75)):
    pass

a = seat.build('Bus_Interior_Seats', 'Bus_Interior', smooth=45)
b = fur.build('Bus_Interior_Fittings', 'Bus_Interior')
c = poles.build('Bus_Interior_Poles', 'Bus_Interior', smooth=60)
print('interior', tris(a), tris(b), tris(c), total_tris())
