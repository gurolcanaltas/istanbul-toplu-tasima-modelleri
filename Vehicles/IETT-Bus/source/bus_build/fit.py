exec(open(LIB).read())
Y0F = {'F': 'Bus_Door_Front', 'M': 'Bus_Door_Mid', 'R': 'Bus_Door_Rear'}
RECESS = .032
MULL_Z = 2.26

seals = Builder(); glass_r = Builder(); glass_l = Builder(); frames = Builder()
glass_d = Builder(); doors = Builder(); ws = Builder(); rear = Builder()

# ---------- side windows
WIN_R = [(2.33, 3.98), (.57, 2.25), (-2.32, -.89), (-3.80, -2.40)]
WIN_L = [(3.10, 4.42), (1.40, 3.02), (-.32, 1.32), (-2.04, -.40), (-3.76, -2.12)]
def window(g, y0, y1, sx, z0=WIN_Z0, z1=WIN_Z1, split=True):
    seal_side(seals, y0, y1, z0, z1, .045, sx)
    if split:
        side_pane(g, y0 - .01, y1 + .01, z0 - .01, MULL_Z, .03, sx, .02, 'Glass_Blue')
        side_pane(g, y0 - .01, y1 + .01, MULL_Z + .03, z1 + .01, .03, sx, .02, 'Glass_Dark')
        # mullion
        zc = MULL_Z + .015
        for yy0, yy1 in ((y0 - .01, y1 + .01),):
            xa = sx * (hw(zc) - .012); xb = sx * (hw(zc) - .05)
            frames.box(min(xa, xb), max(xa, xb), yy0, yy1, MULL_Z - .004, MULL_Z + .034, 'Frame_Black')
    else:
        side_pane(g, y0 - .01, y1 + .01, z0 - .01, z1 + .01, .03, sx, .02, 'Glass_Blue')

for a, b in WIN_R: window(glass_r, a, b, 1)
for a, b in WIN_L: window(glass_l, a, b, -1)
# driver window: sliding pane with vertical bar
window(glass_l, 4.50, 5.28, -1, 1.63, 2.58, split=False)
xa, xb = -(hw(2.1) - .012), -(hw(2.1) - .05)
frames.box(min(xa, xb), max(xa, xb), 4.86, 4.895, 1.62, 2.59, 'Frame_Black')

# ---------- doors (3 double leaf units, closed, recessed)
def leaf_frame(b, y0, y1, z0, z1, sx, wst, wtop, wbot, depth=.035, inset=RECESS, m='Door_Frame'):
    """Frame ring with real depth and a chamfered inner edge following the tumblehome."""
    ch = .006
    O = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
    I = [(y0 + wst, z0 + wbot), (y1 - wst, z0 + wbot), (y1 - wst, z1 - wtop), (y0 + wst, z1 - wtop)]
    I2 = [(y0 + wst + ch, z0 + wbot + ch), (y1 - wst - ch, z0 + wbot + ch), (y1 - wst - ch, z1 - wtop - ch), (y0 + wst + ch, z1 - wtop - ch)]
    def X(zz, ins): return sx * (hw(zz) - ins)
    v = [(X(z, inset), y, z) for y, z in O] + [(X(z, inset), y, z) for y, z in I] + [(X(z, inset + ch), y, z) for y, z in I2] + \
        [(X(z, inset + depth), y, z) for y, z in I2] + [(X(z, inset + depth), y, z) for y, z in O]
    f = []
    for i in range(4):
        j = (i + 1) % 4
        rows = [(0, 4), (4, 8), (8, 12)]
        for a, c in rows:
            q = (a + i, a + j, c + j, c + i)
            f.append(q if sx > 0 else q[::-1])
        q = (16 + i, 16 + j, 0 + j, 0 + i)
        f.append(q if sx > 0 else q[::-1])
    b.add(v, f, m)

def grab(b, yh, yc, sx, x_in=RECESS + .075, side=1):
    """Curved yellow rail fixed to the inside of a door leaf (from hinge side bottom to centre top)."""
    pts = []
    for i in range(9):
        t = i / 8
        y = yh + (yc - yh) * (.5 - .5 * math.cos(math.pi * t)) 
        z = .95 + .70 * t ** 1.15
        pts.append((sx * (hw(z) - x_in), y, z))
    pts = [(pts[0][0], yh, .85)] + pts + [(pts[-1][0], yc, 1.72)]
    b.tube(pts, .016, 6, 'Pole_Yellow')

for nm, (y0, y1) in DOORS.items():
    z0, z1 = DOOR_Z0 + .005, DOOR_Z1 - .005
    yc = .5 * (y0 + y1); gap = .006
    for ya, yb, hinge in ((y0 + .008, yc - gap, y0), (yc + gap, y1 - .008, y1)):
        leaf_frame(doors, ya, yb, z0, z1, 1, .048, .075, .22)
        side_pane(glass_d, ya + .03, yb - .03, z0 + .205, z1 - .06, .02, 1, RECESS + .018, 'Glass_Blue', seg=2)
        # upper black ceramic band on glass, as seen in the references
        hinge_y = ya + .10 if hinge == y0 else yb - .10
        ctr_y = yb - .11 if hinge == y0 else ya + .11
        grab(doors, hinge_y, ctr_y, 1)
        # lower rail on the leaf
        zr = 1.02
        xr = hw(zr) - RECESS - .07
        doors.tube([(xr, ya + .06, zr), (xr, yb - .06, zr)], .012, 6, 'Pole_Yellow')
    # centre rubber seals (proud of the leaves) and kick plate detail
    for dy, ww in ((-gap - .012, .012), (gap, .012)):
        v = []; f = []
        zs = (z0 + .02, .5 * (z0 + z1), z1 - .02)
        for k, zz in enumerate(zs):
            xo = hw(zz) - RECESS + .005; xi = hw(zz) - RECESS - .02
            v += [(xo, yc + dy, zz), (xo, yc + dy + ww, zz), (xi, yc + dy + ww, zz), (xi, yc + dy, zz)]
        for k in range(2):
            for i in range(4):
                j = (i + 1) % 4
                f.append((k * 4 + i, k * 4 + j, (k + 1) * 4 + j, (k + 1) * 4 + i))
        doors.add(v, f, 'Rubber')
    seal_side(seals, y0, y1, DOOR_Z0 + .03, DOOR_Z1, .05, 1, w_out=.02, w_in=.012, deep=RECESS + .01)
    # aluminium threshold: slightly proud of the skirt, runs the door width
    x_out = 1.281
    frames.box(1.12, x_out, y0 - .02, y1 + .02, .365, DOOR_Z0 + .018, 'Aluminium')
    frames.box(x_out - .015, x_out + .001, y0 + .03, y1 - .03, DOOR_Z0 + .018, DOOR_Z0 + .03, 'Rubber')

# ---------- windscreen, destination recess, rear window
grid_end(ws, -WS_X - .01, WS_X + .01, WS_Z0 - .01, WS_Z1 + .01, .09, fsurf, 1, .016, 'Glass_Blue', nx=14, nz=4)
seal_end(seals, -WS_X, WS_X, WS_Z0, WS_Z1, .09, fsurf, 1)
seal_end(seals, -.92, .92, 2.565, 2.865, .03, fsurf, 1, seg=3, w_out=.012, w_in=.008, lip=.005, deep=.025)
grid_end(rear, -.94, .94, 1.655, 2.73, .08, rsurf, -1, .016, 'Glass_Dark', nx=6, nz=3)
seal_end(seals, -.93, .93, 1.66, 2.72, .08, rsurf, -1, m='Rubber')

objs = []
objs.append(seals.build('Bus_Seals', 'Bus_Body', smooth=55))
objs.append(frames.build('Bus_Frames', 'Bus_Body', smooth=30))
objs.append(doors.build('Bus_Doors', 'Bus_Body', smooth=40))
objs.append(glass_r.build('Bus_Glass_Right', 'Bus_Glass'))
objs.append(glass_l.build('Bus_Glass_Left', 'Bus_Glass'))
objs.append(glass_d.build('Bus_Glass_Doors', 'Bus_Glass'))
objs.append(ws.build('Bus_Glass_Windscreen', 'Bus_Glass', smooth=60))
objs.append(rear.build('Bus_Glass_Rear', 'Bus_Glass', smooth=60))
print([(o.name, tris(o)) for o in objs], total_tris())
