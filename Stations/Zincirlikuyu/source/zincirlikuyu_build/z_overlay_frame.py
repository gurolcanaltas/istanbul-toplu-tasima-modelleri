#!/usr/bin/env python3
"""Overlay map roads on a top-down video frame via a similarity from two loop centres.
python3 -I z_overlay_frame.py <W> <frame.jpg> <out.png> [scale_m_per_px azimuth_up cx cy]  (frame only, working check; do not ship)"""
import json, math, os, sys
from PIL import Image, ImageDraw
W, fr, out = sys.argv[1:4]
s, az, ox, oy = (float(a) for a in sys.argv[4:8]) if len(sys.argv) > 7 else (.319, 21.8, 0, 0)
d = json.load(open(os.path.join(W, 'export/zincirlikuyu_map_roads.json')))
im = Image.open(fr).convert('RGB'); k = 2
w, h = im.size
im = im.resize((w * k, h * k), Image.LANCZOS); dr = ImageDraw.Draw(im)
a = math.radians(az)
ur = (math.cos(a), -math.sin(a)); up = (math.sin(a), math.cos(a))
def px(q):
    x, y = q[0], q[1]
    return (k * (ox + (x * ur[0] + y * ur[1]) / s), k * (oy - (x * up[0] + y * up[1]) / s))
for f in d['features']:
    c = f['class']
    if c in ('major_rail', 'service_rail', 'construction', 'path', 'pedestrian') and not (c == 'path' and f.get('structure') == 'bridge'): continue
    col = {'service': (0, 255, 255), 'trunk': (255, 80, 0), 'trunk_link': (255, 160, 0), 'primary': (255, 255, 0), 'primary_link': (200, 220, 0)}.get(c, (255, 0, 255))
    if c == 'path': col = (120, 255, 120)
    dr.line([px(q) for q in f['en']], fill=col, width=2)
im.save(out); print(out)
