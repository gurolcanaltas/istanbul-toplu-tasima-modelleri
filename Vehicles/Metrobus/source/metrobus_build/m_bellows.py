# Bellows: two nested rigid pleated drums, both surfaces of revolution about the hinge axis. No skinning.
# Inner drum + lower lid + turntable: node "bellows" (stays with the front). Outer drum + upper lid + draw arm: in "rear".
# Everything rotates about the hinge axis, so at any angle the skins slide over each other with constant clearance
# and the tips that would pass a plate go into the solid end blocks (F_SOLID / R_SOLID).
# phi: angle at the hinge from +X/-X toward the rear. R = radius from the hinge axis (x=0, y=HINGE_Y).
exec(open(__import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/mlib.py").read())
ensure_build_mats()
for k, h in (('Fold_Ridge', '4A4C50'), ('Fold_Valley', '17181A')):
    if k not in bpy.data.materials: get_mat(k, color=srgb(h))

PITCH = 4.6                     # degrees per pleat: 0.10 m
Z_BOT = .47
INNER = dict(phi0=-36., phi1=24., rv=1.185, rr=1.222, top=2.80, rlid=1.075, zlid=2.93, lv=2.915, lr=2.935, dmin=-.80, dmax=.40)
OUTER = dict(phi0=-21., phi1=39., rv=1.237, rr=1.272, top=2.83, rlid=1.105, zlid=2.965, lv=2.955, lr=2.985, dmin=-.42, dmax=.82)

def P(sx, r, phi, z):
    a = math.radians(phi)
    return (sx * r * math.cos(a), HINGE_Y - r * math.sin(a), z)

def drum(b, c, sx, pitch=PITCH, zrows=None, flange=True):
    """One side wall + chamfer. Pleats run up the wall; 3 columns per pleat: valley, ridge, ridge."""
    phis = []
    n = int(round((c['phi1'] - c['phi0']) / pitch))
    for i in range(n):
        t = c['phi0'] + (c['phi1'] - c['phi0']) * i / n
        phis += [(t, 'v'), (t + pitch * .36, 'r'), (t + pitch * .64, 'r')]
    phis.append((c['phi1'], 'v'))
    def rr(kind): return c['rr'] if kind == 'r' else c['rv']
    rows = zrows or [Z_BOT, c['top']]
    for (pa, ka), (pb, kb) in zip(phis, phis[1:]):
        ridge = ka == 'r' and kb == 'r'
        m = 'Fold_Ridge' if ridge else 'Fold_Valley'
        for z0, z1 in zip(rows, rows[1:]):
            q = [P(sx, rr(ka), pa, z0), P(sx, rr(kb), pb, z0), P(sx, rr(kb), pb, z1), P(sx, rr(ka), pa, z1)]
            b.add(q, [(0, 1, 2, 3) if sx < 0 else (3, 2, 1, 0)], m)
        # chamfer to the lid, also pleated
        q = [P(sx, rr(ka), pa, rows[-1]), P(sx, rr(kb), pb, rows[-1]), P(sx, c['rlid'], pb, c['zlid']), P(sx, c['rlid'], pa, c['zlid'])]
        b.add(q, [(0, 1, 2, 3) if sx < 0 else (3, 2, 1, 0)], m)
    if flange:
        # closes the open tip of a skin against the one nested inside it
        ptip = c['phi0'] if c is OUTER else c['phi1']
        ri = INNER['rv'] - .01 if c is OUTER else c['rv'] - .05
        q = [P(sx, ri, ptip, rows[0]), P(sx, c['rr'] + .001, ptip, rows[0]), P(sx, c['rr'] + .001, ptip, rows[-1]), P(sx, ri, ptip, rows[-1])]
        front_facing = c is OUTER
        b.add(q, [(0, 1, 2, 3) if (sx > 0) != front_facing else (3, 2, 1, 0)], 'Grey_Trim')

def lid(b, c, pitch=.062):
    """Top: ribs straight across in the section's own frame, clipped to the disc."""
    n = int(round((c['dmax'] - c['dmin']) / pitch))
    ds = [c['dmin'] + (c['dmax'] - c['dmin']) * i / n for i in range(n + 1)]
    R = c['rlid']
    for i, (d0, d1) in enumerate(zip(ds, ds[1:])):
        z0 = c['lr'] if i % 2 else c['lv']; z1 = c['lv'] if i % 2 else c['lr']
        x0 = math.sqrt(max(R * R - d0 * d0, .0001)); x1 = math.sqrt(max(R * R - d1 * d1, .0001))
        y0, y1 = HINGE_Y - d0, HINGE_Y - d1
        q = [(-x0, y0, z0), (x0, y0, z0), (x1, y1, z1), (-x1, y1, z1)]
        b.add(q, [(3, 2, 1, 0)], 'Fold_Ridge' if i % 2 else 'Fold_Valley')

def disc(b, r, z0, z1, m, seg=28, y=HINGE_Y, top=True):
    ring = [(r * math.cos(2 * math.pi * i / seg), y + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    v = [(a, c, z0) for a, c in ring] + [(a, c, z1) for a, c in ring]
    f = [(i, (i + 1) % seg, (i + 1) % seg + seg, i + seg) for i in range(seg)]
    f.append(tuple(range(seg, 2 * seg)))
    f.append(tuple(range(seg - 1, -1, -1)))
    b.add(v, f, m)

set_section('front')
for n in ('MB_Bellows', 'MB_R_BellowsOuter'): replace_obj(n)
bi = Builder()
for sx in (1, -1): drum(bi, INNER, sx)
lid(bi, INNER)
# turntable: lower ring on the front section's frame, bolts, hub
disc(bi, 1.14, .405, .445, 'Steel')
disc(bi, .46, .445, .478, 'Grey_Trim', seg=20)
for i in range(16):
    a = 2 * math.pi * (i + .5) / 16
    bi.box(1.03 * math.cos(a) - .018, 1.03 * math.cos(a) + .018, HINGE_Y + 1.03 * math.sin(a) - .018, HINGE_Y + 1.03 * math.sin(a) + .018, .445, .458, 'Grey_Trim')
# front frame arms from the front section into the ring
for sx in (1, -1):
    x0, x1 = sorted((sx * .34, sx * .62))
    bi.box(x0, x1, HINGE_Y + .45, F_END - .001 + .25, .40, .47, 'Steel')
o_in = bi.build('MB_Bellows', lod0('Bellows'), smooth=None)

bo = Builder()
for sx in (1, -1): drum(bo, OUTER, sx)
lid(bo, OUTER)
# upper ring and draw arm carried by the rear section
disc(bo, .98, .355, .395, 'Steel')
disc(bo, .30, .395, .405, 'Grey_Trim', seg=16)
for sx in (1, -1):
    x0, x1 = sorted((sx * .30, sx * .62))
    bo.box(x0, x1, R_END - .25, HINGE_Y - .30, .345, .40, 'Steel')
o_out = bo.build('MB_R_BellowsOuter', lod0('Rear'), smooth=None)
for o in (o_in, o_out):
    print(o.name, tris(o))
