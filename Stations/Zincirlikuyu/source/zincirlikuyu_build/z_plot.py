#!/usr/bin/env python3
"""Plot map roads with oneway arrows (PIL). python3 z_plot.py <W> [halfwidth_m] [out.png] [cx cy] [overlay.json]
East is right, north is up. Bridge solid and thick, tunnel thin dotted. Numbers = feature index of one-way service roads."""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont
W = sys.argv[1]; HW = float(sys.argv[2]) if len(sys.argv) > 2 else 450
out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(W, 'renders_zincirlikuyu/map_arrows.png')
cx = float(sys.argv[4]) if len(sys.argv) > 4 else 0; cy = float(sys.argv[5]) if len(sys.argv) > 5 else 0
overlay = sys.argv[6] if len(sys.argv) > 6 else None
d = json.load(open(os.path.join(W, 'export/zincirlikuyu_map_roads.json')))
COL = {'motorway':(192,57,43),'trunk':(211,84,0),'trunk_link':(230,126,34),'primary':(183,149,11),'primary_link':(212,172,13),'secondary':(39,174,96),'secondary_link':(88,214,141),
       'tertiary':(22,160,133),'tertiary_link':(72,201,176),'street':(149,165,166),'street_limited':(149,165,166),'service':(26,100,190),'path':(215,215,215),'pedestrian':(190,190,190),'construction':(245,183,177)}
S = 1400; M = 50
sc = (S - 2 * M) / (2 * HW)
def P(q): return (M + (q[0] - cx + HW) * sc, M + (cy + HW - q[1]) * sc)
im = Image.new('RGB', (S, S), 'white'); dr = ImageDraw.Draw(im)
try:
    F = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 15); F2 = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 12)
except Exception:
    F = F2 = ImageFont.load_default()
grid = 50 if HW < 300 else 100
g = -3000
while g <= 3000:
    a = P((g, cy-HW)); b = P((g, cy+HW)); dr.line([a, b], fill=(240,240,240))
    if cx-HW < g < cx+HW: dr.text((a[0]+2, S-M+4), str(g), fill=(120,120,120), font=F2)
    a = P((cx-HW, g)); b = P((cx+HW, g)); dr.line([a, b], fill=(240,240,240))
    if cy-HW < g < cy+HW: dr.text((6, a[1]-6), str(g), fill=(120,120,120), font=F2)
    g += grid
def arrow(a, b, col):
    L = math.hypot(b[0]-a[0], b[1]-a[1]);
    if L < 1e-6: return
    ux, uy = (b[0]-a[0])/L, (b[1]-a[1])/L
    s = 11
    dr.polygon([(a[0]+ux*s, a[1]+uy*s), (a[0]-uy*s*.55, a[1]+ux*s*.55), (a[0]+uy*s*.55, a[1]-ux*s*.55)], fill=col)
order = sorted(range(len(d['features'])), key=lambda i: {'tunnel':0,'none':1,'bridge':2}.get(d['features'][i].get('structure') or 'none', 1))
step_px = 95
for i in order:
    f = d['features'][i]
    if f['class'] in ('major_rail', 'service_rail'): continue
    p = f['en']; st = f.get('structure') or 'none'; col = COL.get(f['class'], (160,160,160))
    w = 4 if f['class'] in ('motorway','trunk','primary','service') else 2
    if f['class'] in ('path','pedestrian'): w = 1
    if st == 'bridge' and f['class'] not in ('path',): w += 2
    if st == 'tunnel':
        col = tuple(int(c*.6+255*.4) for c in col)
    pts = [P(q) for q in p]
    if st == 'tunnel':
        for a, b in zip(pts, pts[1:]):
            L = math.dist(a, b); n = int(L/9)
            for k in range(n):
                if k % 2 == 0:
                    dr.line([(a[0]+(b[0]-a[0])*k/max(n,1), a[1]+(b[1]-a[1])*k/max(n,1)), (a[0]+(b[0]-a[0])*(k+1)/max(n,1), a[1]+(b[1]-a[1])*(k+1)/max(n,1))], fill=col, width=w)
    else:
        dr.line(pts, fill=col, width=w, joint='curve')
    if str(f.get('oneway')).lower() == 'true' and f['class'] not in ('path',):
        c = step_px * .35
        for a, b in zip(pts, pts[1:]):
            L = math.dist(a, b)
            while c < L:
                t = c/L
                q = (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
                if M < q[0] < S-M and M < q[1] < S-M:
                    arrow(q, b, tuple(int(k*.7) for k in COL.get(f['class'], (130,130,130))))
                c += step_px
            c -= L
        if f['class'] == 'service':
            m = pts[len(pts)//2]
            if M < m[0] < S-M and M < m[1] < S-M:
                dr.text((m[0]+6, m[1]+2), str(i), fill=(20,60,110), font=F2)
if overlay:
    o = json.load(open(overlay))
    for name, en, col in o:
        dr.line([P(q) for q in en], fill=tuple(col), width=3)
        for k in range(0, len(en)-1, 20): arrow(P(en[k]), P(en[k+1]), tuple(col))
dr.rectangle([0, 0, S, 34], fill='white')
dr.text((M, 8), 'Zincirlikuyu streets-v8 z16, N up. Triangles = oneway direction, blue = service (metrobus), thick = bridge, dotted = tunnel. Metres from (29.013607, 41.066211)', fill=(0,0,0), font=F)
y = 40
for k in ('motorway','trunk','trunk_link','primary','primary_link','secondary','service'):
    dr.line([(S-180, y+7), (S-150, y+7)], fill=COL[k], width=4); dr.text((S-145, y), k, fill=(0,0,0), font=F2); y += 16
im.save(out); print(out)
