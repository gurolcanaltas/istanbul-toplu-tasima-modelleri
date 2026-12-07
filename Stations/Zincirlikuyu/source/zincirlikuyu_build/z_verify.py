#!/usr/bin/env python3
"""Numbers for the exported path: direction against map one-way arrows, offset from the map line, sampling, radius, tangent continuity, overlay plot.  python3 -I z_verify.py <W>"""
import json, math, os, subprocess, sys
W = sys.argv[1]; sys.path.insert(0, W + '/zincirlikuyu_build'); import z_frame as ZF
M = [f for f in json.load(open(W + '/export/zincirlikuyu_map_roads.json'))['features'] if f['class'] == 'service' and f['name'] == 'Metrobüs']
P = json.load(open(W + '/export/zincirlikuyu_bus_path.json'))
def nearest(q):
    best = (1e18, None, 0)
    for f in M:
        p = f['en']
        for a, b in zip(p, p[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dy * dy or 1e-9
            t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / L2))
            d = math.hypot(a[0] + dx * t - q[0], a[1] + dy * t - q[1])
            if d < best[0]: best = (d, f, (dx / math.sqrt(L2), dy / math.sqrt(L2)))
    return best
overlay = []
for p in P['paths']:
    L = [(a[0] - ZF.O_SCENE_X, ZF.O_SCENE_Z - a[2]) for a in p['points']]; Y = [a[1] for a in p['points']]
    n = len(L); wrong = 0; checked = 0; maxoff = 0; oneway_off = 0
    for i in range(0, n - 1, 2):
        d, f, u = nearest(L[i]); maxoff = max(maxoff, d)
        if f['oneway'] != 'true': continue
        oneway_off = max(oneway_off, d)
        t = (L[i + 1][0] - L[i][0], L[i + 1][1] - L[i][1]); checked += 1
        if t[0] * u[0] + t[1] * u[1] < 0: wrong += 1
    steps = [math.dist(a, b) for a, b in zip(p['points'], p['points'][1:])]
    turn = 0
    for i in range(1, n - 1):
        a1 = math.atan2(L[i][1] - L[i - 1][1], L[i][0] - L[i - 1][0]); a2 = math.atan2(L[i + 1][1] - L[i][1], L[i + 1][0] - L[i][0]); turn = max(turn, abs((a2 - a1 + math.pi) % (2 * math.pi) - math.pi))
    print('%-20s L %.0f m, step max %.2f, rmin %.1f, max turn/sample %.1f deg, grade %.3f, y %.1f..%.1f | against arrows %d/%d wrong | offset from map max %.1f m (one-way roads %.1f m) | stops %s' % (
        p['id'], p['length_m'], max(steps), p['min_radius_m'], math.degrees(turn), p['max_grade'], min(Y), max(Y), wrong, checked, maxoff, oneway_off, [(s['name'], s['s']) for s in p['stops']]))
    overlay.append([p['id'], L, {'through_east': (230, 30, 30), 'through_west': (20, 150, 40), 'turnback_from_west': (150, 30, 200), 'turnback_from_east': (240, 150, 0)}[p['id']]])
json.dump(overlay, open(W + '/export/zincirlikuyu_path_overlay.json', 'w'))
# mesh loop against map: centre of the road ribbon comes from the same pieces. Check asphalt reaches each path sample.
subprocess.run([sys.executable, '-I', W + '/zincirlikuyu_build/z_plot.py', W, '230', W + '/renders_zincirlikuyu/map_paths_overlay.png', '-20', '-10', W + '/export/zincirlikuyu_path_overlay.json'])
# ends versus the app corridor
c = json.load(open(W + '/corridor.json'))  # corridor data comes from the app and is not included
RC = [ZF.local(*q) for q in c['coordinates']]
def d_to(q, line):
    b = 1e18
    for a1, b1 in zip(line, line[1:]):
        dx, dy = b1[0] - a1[0], b1[1] - a1[1]; L2 = dx * dx + dy * dy or 1e-9
        t = max(0, min(1, ((q[0] - a1[0]) * dx + (q[1] - a1[1]) * dy) / L2)); b = min(b, math.hypot(a1[0] + dx * t - q[0], a1[1] + dy * t - q[1]))
    return b
for r in c['directionalRoutes']:
    q = [ZF.local(*x) for x in r['coordinates']]
    for p in P['paths']:
        e = p['entry']['local']; x = p['exit']['local']
        print(r['direction'], p['id'], 'entry to route %.1f m, exit to route %.1f m' % (d_to(e, q), d_to(x, q)))
for p in P['paths']:
    e = p['entry']['local']; x = p['exit']['local']
    print('corridor centre', p['id'], 'entry %.1f, exit %.1f' % (d_to(e, RC), d_to(x, RC)))
