#!/usr/bin/env python3
"""Flat colour palette plus sign band. python3 -I z_atlas.py <W>. Generic text only, no reference pixels used."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
W = sys.argv[1]; S = 1024; N = 8
CELLS = ['conc_light', 'conc_mid', 'conc_dark', 'plaza', 'roof_white', 'facade', 'facade_glass', 'steel_dark',
         'steel_light', 'rail_blue', 'grass', 'grass_dry', 'hedge', 'tree_a', 'tree_b', 'trunk',
         'mark_white', 'mark_yellow', 'frame_red', 'lamp', 'tile_dark', 'pit', 'dome', 'kerb']
RGB = dict(conc_light=(198,196,188), conc_mid=(160,158,152), conc_dark=(112,110,106), plaza=(186,178,164), roof_white=(232,232,228), facade=(120,142,152), facade_glass=(64,88,104),
           steel_dark=(58,62,66), steel_light=(168,174,178), rail_blue=(62,104,146), grass=(86,128,58), grass_dry=(120,134,70), hedge=(52,92,44), tree_a=(66,110,50), tree_b=(84,124,54), trunk=(84,66,50),
           mark_white=(238,238,232), mark_yellow=(232,178,44), frame_red=(160,62,52), lamp=(255,232,176), tile_dark=(70,74,78), pit=(40,42,44), dome=(226,226,220), kerb=(176,174,168))
im = Image.new('RGB', (S, S), (128, 128, 128)); d = ImageDraw.Draw(im); c = S // N
UV = {}
for i, name in enumerate(CELLS):
    x, y = (i % N) * c, (i // N) * c
    d.rectangle([x, y, x + c - 1, y + c - 1], fill=RGB[name])
    UV[name] = [(x + c / 2) / S, 1 - (y + c / 2) / S]
y0 = 3 * c  # sign band: full width, one row
d.rectangle([0, y0, S, y0 + c * 2], fill=(26, 74, 112))
F = None
for path in ('/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/System/Library/Fonts/Helvetica.ttc'):
    if os.path.exists(path):
        F = ImageFont.truetype(path, 118); break
t = 'ZİNCİRLİKUYU'; b = d.textbbox((0, 0), t, font=F)
d.text(((S - (b[2] - b[0])) / 2 - b[0], y0 + (2 * c - (b[3] - b[1])) / 2 - b[1]), t, fill=(255, 255, 255), font=F)
UV['sign'] = [0.0, 1 - (y0 + 2 * c) / S, 1.0, 1 - y0 / S]
out = os.path.join(W, 'textures/zincirlikuyu_atlas.png'); im.save(out)
json.dump(UV, open(os.path.join(W, 'textures/zincirlikuyu_atlas.json'), 'w'))
print(out, len(CELLS))
