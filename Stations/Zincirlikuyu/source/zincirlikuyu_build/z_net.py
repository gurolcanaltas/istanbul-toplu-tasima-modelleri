#!/usr/bin/env python3
"""Road network and bus paths from the map one-way roads.  python3 -I z_net.py <W>
Writes export/zincirlikuyu_network.json (input of z_build.py) and export/zincirlikuyu_bus_path.json.
Every piece runs in the map's digitised (one-way) direction; nothing is reversed except the two-way corridor."""
import json, math, os, sys
W = sys.argv[1]
sys.path.insert(0, os.path.join(W, 'zincirlikuyu_build'))
import z_frame as ZF
DECK = 7.0
M = json.load(open(os.path.join(W, 'export/zincirlikuyu_map_roads.json')))['features']
def feat(a, b, tol=2.5):
    best = None
    for f in M:
        if f['class'] != 'service': continue
        p = f['en']
        if math.dist(p[0], a) < tol and math.dist(p[-1], b) < tol: best = p
    if best is None: raise SystemExit('no feature %s %s' % (a, b))
    return [tuple(q) for q in best]
def dedupe(p):
    o = [p[0]]
    for q in p[1:]:
        if math.dist(q, o[-1]) > 0.05: o.append(q)
    return o
def length(p): return sum(math.dist(a, b) for a, b in zip(p, p[1:]))
def resample(p, step):
    p = dedupe(p); out = [p[0]]; left = step
    for a, b in zip(p, p[1:]):
        L = math.dist(a, b); t = left
        while t < L:
            out.append(tuple(a[i] + (b[i] - a[i]) * t / L for i in range(len(a)))); t += step
        left = t - L
    if math.dist(out[-1], p[-1]) > step * .2: out.append(p[-1])
    else: out[-1] = p[-1]
    return out
def nearest_s(p, q):
    "(s, index) of the projection of q on p."
    best, s0 = (1e18, 0, 0), 0
    for i, (a, b) in enumerate(zip(p, p[1:])):
        dx, dy = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dy * dy or 1e-9
        t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / L2))
        d = math.hypot(a[0] + dx * t - q[0], a[1] + dy * t - q[1])
        if d < best[0]: best = (d, s0 + t * math.sqrt(L2), i)
        s0 += math.sqrt(L2)
    return best[1], best[2]
def cut(p, a=None, b=None):
    p = dedupe(p); L = length(p)
    s0 = nearest_s(p, a)[0] if a else 0; s1 = nearest_s(p, b)[0] if b else L
    return sub(p, s0, s1)
def at(p, s):
    for a, b in zip(p, p[1:]):
        L = math.dist(a, b)
        if s <= L and L > 0: return tuple(a[i] + (b[i] - a[i]) * s / L for i in range(len(a)))
        s -= L
    return p[-1]
def sub(p, s0, s1):
    o = [at(p, s0)]; c = 0
    for a, b in zip(p, p[1:]):
        c += math.dist(a, b)
        if s0 < c < s1: o.append(b)
    o.append(at(p, s1)); return dedupe(o)
def gauss(p, sigma, pin=True):
    "Gaussian along arc at about 1 m spacing; first and last stay fixed (taper)."
    n = len(p); r = int(3 * sigma); w = [math.exp(-.5 * (k / sigma) ** 2) for k in range(-r, r + 1)]
    out = []
    for i in range(n):
        rr = min(r, i, n - 1 - i) if pin else r
        v = [0.0] * len(p[0]); tw = 0
        for k in range(-rr, rr + 1):
            j = max(0, min(n - 1, i + k)); ww = w[k + r]
            for d in range(len(v)): v[d] += p[j][d] * ww
            tw += ww
        out.append(tuple(x / tw for x in v))
    return out
def with_z(p, knots):
    L = length(p); s = 0; out = [(p[0][0], p[0][1], knots[0][1])]
    kn = [(k if k >= 0 else L + k, z) for k, z in knots]
    def Z(t):
        if t <= kn[0][0]: return kn[0][1]
        for (a, za), (b, zb) in zip(kn, kn[1:]):
            if t <= b: return za + (zb - za) * (t - a) / max(b - a, 1e-6)
        return kn[-1][1]
    for a, b in zip(p, p[1:]):
        s += math.dist(a, b); out.append((b[0], b[1], Z(s)))
    return out
# ---- map chains
F = dict(
 app0=feat((-368, 80), (-296, 78)), f419=feat((-296, 78), (-94, 28)), f421=feat((-94, 28), (-85, -2)), f423=feat((-60, 60), (-92, -22)),
 f420=feat((-69, 37), (-94, 28)), f425=feat((-92, -22), (122, -322)), f430=feat((-35, -45), (-37, -79)), f422=feat((-37, -79), (4, 29)),
 f427=feat((4, 29), (-60, 60)), f426=feat((52, 47), (21, -18)), f416=feat((20, 4), (52, 47)), f428=feat((33, -8), (20, 4)), f417=feat((70, -32), (33, -8)),
 f429=feat((80, -41), (70, -32)), f418=feat((122, -154), (80, -41)), f637=feat((146, -216), (94, -61)), f638=feat((94, -239), (139, -396)), f639=feat((181, -396), (146, -216)))
A = {}
app = F['app0'] + F['f419'][1:]
J_423 = (-85, -2); WR_END = (-99, -3); SR_ST = (-35, -45)
f425 = F['f425']
ring = cut(f425, None, WR_END)
wring_flat = nearest_s(ring, (-128, 1))[0]
eo = cut(F['f427'], None, (21, -18))
eo_flat = nearest_s(eo, (76, 38))[0]
nr = cut(F['f427'], (-83, 47), None)
inner = cut(F['f416'], (27, 42), None) + F['f426'][1:]
rise = cut(F['f417'], (48, -18), None) + F['f428'][1:] + cut(F['f416'], None, (27, 42))[1:]
se = F['f639'] + cut(F['f637'], None, (122, -154))[1:] + cut(F['f418'], (122, -154), (99, -72))[1:]
tun = cut(F['f418'], (99, -72), None) + F['f429'][1:] + cut(F['f417'], None, (48, -18))[1:]
se_flat = length(F['f639']) + length(cut(F['f637'], None, (122, -154)))
# name: polyline, z knots, left width, right width, kind (seen facing travel)
PIECES = {
 'app_w': (app, [(0, 0), (72, 0), (172, DECK), (-1, DECK)], 4.6, 4.6, 'approach'),
 'j421': (F['f421'] + cut(F['f423'], J_423, None)[1:], [(0, DECK), (-1, DECK)], 5, 5, 'deck'),
 'deck_w': (F['f423'], [(0, DECK), (-1, DECK)], 9, 8, 'deck'),
 'j420': (F['f420'], [(0, DECK), (-1, DECK)], 4.6, 4.6, 'deck'),
 'wring': (ring, [(0, DECK), (wring_flat, 0), (-1, 0)], 10, 3.5, 'ramp'),
 'low_e': (cut(f425, WR_END, SR_ST), [(0, 0), (-1, 0)], 5, 3.5, 'low'),
 'low_se': (cut(f425, SR_ST, (94, -239)) + cut(F['f638'], (94, -239), None)[1:], [(0, 0), (-1, 0)], 4.5, 4.5, 'low'),
 'sring': (F['f430'], [(0, 0), (18, 0), (-1, DECK)], 4, 9, 'ramp'),
 'deck_e': (F['f422'], [(0, DECK), (-1, DECK)], 8, 9, 'deck'),
 'eout': (eo, [(0, DECK), (12, DECK), (eo_flat, 0), (-1, 0)], 4, 6, 'ramp'),
 'low_w': (cut(F['f427'], (21, -18), (-83, 47)), [(0, 0), (-1, 0)], 5, 5, 'low'),
 'nring': (nr, [(0, 0), (8, 0), (-1, DECK)], 5, 9, 'ramp'),
 'se_in': (se, [(0, 0), (se_flat, 0), (-1, -5.5)], 4.5, 4.5, 'cut'),
 'tun': (tun, [(0, -5.5), (-1, -5.5)], 4.5, 4.5, 'cut'),
 'rise': (rise, [(0, -5.5), (-1, 0)], 4.5, 4.5, 'cut'),
 'inner': (inner, [(0, 0), (-1, 0)], 6, 3.5, 'low'),
}
P = {}
for name, (pl, kn, wl, wr, kind) in PIECES.items():
    d = with_z(pl, kn)
    d = resample(d, 1.0)
    d = gauss(d, 4.0)
    P[name] = {'pts': d, 'wl': wl, 'wr': wr, 'kind': kind, 'length': length(d)}
# ---- paths: sequences (piece, start_cut, end_cut, reverse, lane offset right of travel)
LANE = 2.05
def seg(name, a=None, b=None, rev=False):
    p = P[name]['pts']
    p = cut(p, a, b) if (a or b) else p
    return p[::-1] if rev else p
def offset(p, off_fn):
    n = len(p); out = []
    for i in range(n):
        a, b = p[max(0, i - 1)], p[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
        o = off_fn(i, n); out.append((p[i][0] + dy / L * o, p[i][1] - dx / L * o) + tuple(p[i][2:]))
    return out
def lane_in(p):  # right of travel, tapers to the deck centreline over the last 40 m
    return offset(p, lambda i, n: LANE * min(1, (n - 1 - i) / 40))
def lane_out(p): return offset(p, lambda i, n: LANE * min(1, i / 40))
def join(*parts):
    o = []
    for q in parts:
        q = dedupe(q)
        if o and math.dist(o[-1][:2], q[0][:2]) < 0.6: q = q[1:]
        o += q
    return o
K = (-69, 37)
deck_n = cut(P['deck_w']['pts'], None, K)
PATHS = {
 'through_east': dict(desc='Corridor from the west (Mecidiyeköy) to the SE lane (Bridge). 34G eastbound.',
    parts=[lane_in(resample(seg('app_w'), 1)), seg('j421'), seg('wring'), seg('low_e'), seg('low_se')], stops=[('platform_west', (-112, 2))]),
 'through_west': dict(desc='SE lane (Bridge) to the corridor west. 34G westbound.',
    parts=[seg('se_in'), seg('tun'), seg('rise'), seg('inner'), seg('low_w'), seg('nring'), deck_n, seg('j420'), lane_out(resample(seg('app_w', rev=True), 1))], stops=[('platform_east', (60, -7))]),
 'turnback_from_west': dict(desc='Arrives from the west, returns west: 34BZ, 34. Uses S ring, east deck, E ring outer lane then the inner lane at the platform, N ring.',
    parts=[lane_in(resample(seg('app_w'), 1)), seg('j421'), seg('wring'), seg('low_e'), seg('sring'), seg('deck_e'), cut(P['eout']['pts'], None, (76, 38)), cut(P['inner']['pts'], (68, 8), None), seg('low_w'), seg('nring'), deck_n, seg('j420'), lane_out(resample(seg('app_w', rev=True), 1))],
    stops=[('platform_west', (-112, 2)), ('platform_east', (60, -7))]),
 'turnback_from_east': dict(desc='Arrives from the SE, returns SE: 34Z, 34U. Inner E ring, N ring, west deck, W ring.',
    parts=[seg('se_in'), seg('tun'), seg('rise'), seg('inner'), seg('low_w'), seg('nring'), seg('deck_w'), seg('wring'), seg('low_e'), seg('low_se')],
    stops=[('platform_east', (60, -7)), ('platform_west', (-112, 2))]),
}
def curvature_radius(p, i, h=4):
    a, b, c = p[i - h], p[i], p[i + h]
    A1 = math.dist(a[:2], b[:2]); B1 = math.dist(b[:2], c[:2]); C1 = math.dist(a[:2], c[:2])
    area = abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / 2
    return 1e9 if area < 1e-6 else A1 * B1 * C1 / (4 * area)
def seg_dist(q, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dy * dy or 1e-9
    t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / L2))
    return math.hypot(a[0] + dx * t - q[0], a[1] + dy * t - q[1])
MAP_LINES = [f['en'] for f in M if f['class'] == 'service' and f['name'] in ('Metrobüs',)]
def map_off(q): return min(seg_dist(q, a, b) for l in MAP_LINES for a, b in zip(l, l[1:]))
SAMPLE = 1.5
out = {'format': 'zincirlikuyu_bus_path v1', 'frame': {
    'note': 'points are app scene metres: [x east, y up above baseHeight, z south]. App frame GeoFrame origin 41.0674,28.98 (TransitData.swift:85). Add baseHeight to y; y=0 is D100 level, y=7.0 is the bus deck.',
    'o_scene_x': ZF.O_SCENE_X, 'o_scene_z': ZF.O_SCENE_Z, 'o_lat': ZF.O_LAT, 'o_lon': ZF.O_LON, 'sample_m': SAMPLE, 'deck_y': DECK}, 'bus': {'length_m': 18.65, 'door_side': '+x right of travel, platforms are on the right'}, 'paths': []}
report = {}
for name, d in PATHS.items():
    raw = join(*d['parts'])
    r1 = resample(raw, 1.0)
    # only joints need work, pieces are already smooth
    sm = gauss(r1, 3.5)
    RMIN = 13.0
    for it in range(40):
        bad = [i for i in range(8, len(sm) - 8) if curvature_radius(sm, i, 6) < RMIN]
        if not bad: break
        g = gauss(sm, 5.0); mark = [0.0] * len(sm)
        for i in bad:
            for j in range(max(0, i - 25), min(len(sm), i + 26)): mark[j] = max(mark[j], 1 - abs(i - j) / 26)
        sm = [tuple(a[k] * (1 - m) + b[k] * m for k in range(len(a))) for a, b, m in zip(sm, g, mark)]
    pts = resample(sm, SAMPLE)
    rmin = min(curvature_radius(pts, i) for i in range(4, len(pts) - 4))
    # tangent turn per sample, in degrees
    turn = 0
    for i in range(1, len(pts) - 1):
        a1 = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0]); a2 = math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0])
        turn = max(turn, abs(math.degrees((a2 - a1 + math.pi) % (2 * math.pi) - math.pi)))
    gr = 0
    for i in range(10, len(pts)):
        gr = max(gr, abs(pts[i][2] - pts[i - 10][2]) / max(math.dist(pts[i][:2], pts[i - 10][:2]), .1))
    offs = [map_off(q) for q in pts[::3]]
    stops = []
    for sname, anchor in d['stops']:
        s, i = nearest_s(pts, anchor); q = at(pts, s); q2 = at(pts, s + 1.0)
        L = math.dist(q[:2], q2[:2]) or 1; sx, sz = ZF.local_to_scene(q[0], q[1])
        stops.append({'name': sname, 's': round(s, 1), 'point': [round(sx, 3), round(q[2], 3), round(sz, 3)], 'tangent': [round((q2[0] - q[0]) / L, 4), round(-(q2[1] - q[1]) / L, 4)], 'doors': 'right of travel'})
    S = []; c = 0
    for i, q in enumerate(pts):
        if i: c += math.dist(pts[i - 1], q)
        S.append(round(c, 2))
    sc = [ZF.local_to_scene(q[0], q[1]) for q in pts]
    out['paths'].append({'id': name, 'description': d['desc'], 'length_m': round(S[-1], 1), 'min_radius_m': round(rmin, 1), 'max_grade': round(gr, 3), 'stops': stops,
                         'entry': {'local': list(map(lambda v: round(v, 2), pts[0][:2]))}, 'exit': {'local': list(map(lambda v: round(v, 2), pts[-1][:2]))},
                         's': S, 'points': [[round(a[0], 3), round(q[2], 3), round(a[1], 3)] for a, q in zip(sc, pts)]})
    report[name] = dict(n=len(pts), L=S[-1], rmin=round(rmin, 1), maxturn=round(turn, 2), grade=round(gr, 3), off_max=round(max(offs), 1), off_95=round(sorted(offs)[int(len(offs) * .95)], 1), stops=[(a['name'], a['s']) for a in stops])
    d['local'] = pts
json.dump(out, open(os.path.join(W, 'export/zincirlikuyu_bus_path.json'), 'w'), ensure_ascii=False)
# platforms
def off_curve(p, off):
    return [(a[0], a[1], a[2]) for a in offset(p, lambda i, n: off)]
pw_base = join(P['wring']['pts'], P['low_e']['pts'])
pw = off_curve(cut(pw_base, (-133, -10), (-38, -51)), 5.7)
pe = off_curve(cut(P['inner']['pts'], (59, 27), (26, -12)), 5.6)
net = {'deck': DECK, 'pieces': {k: dict(v, pts=[[round(c, 3) for c in q] for q in resample(v['pts'], 2.0)]) for k, v in P.items()},
       'platform_west': [[round(c, 3) for c in q] for q in resample(pw, 2.0)], 'platform_east': [[round(c, 3) for c in q] for q in resample(pe, 2.0)],
       'o_scene': [ZF.O_SCENE_X, ZF.O_SCENE_Z],
       'trunk': [f['en'] for f in M if f['class'] in ('trunk', 'motorway')]}
json.dump(net, open(os.path.join(W, 'export/zincirlikuyu_network.json'), 'w'))
json.dump([[k, [q[:2] for q in d['local']], c] for (k, d), c in zip(PATHS.items(), [(230, 30, 30), (20, 150, 40), (150, 30, 200), (240, 150, 0)])], open(os.path.join(W, 'export/zincirlikuyu_path_overlay.json'), 'w'))
for k, v in report.items(): print(k, v)
for k, v in P.items(): print(k, round(v['length']), round(min(q[2] for q in v['pts']), 1), round(max(q[2] for q in v['pts']), 1), v['kind'])
