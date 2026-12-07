# Writes textures/iett_metrobus_atlas.png: swatches and LED cells; elevation rows are kept if already baked.
exec(open(__import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/mlib.py").read())
import numpy as np, os
def hexc(h): return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
A = np.zeros((ATLAS_H, ATLAS_W, 4), dtype=np.float32); A[..., 3] = 1
A[..., :3] = hexc('101113')
if os.path.exists(ATLAS_PATH):
    im = bpy.data.images.load(ATLAS_PATH, check_existing=False)
    if tuple(im.size) == (ATLAS_W, ATLAS_H):
        p = np.empty(ATLAS_W * ATLAS_H * 4, dtype=np.float32); im.pixels.foreach_get(p)
        A = p.reshape(ATLAS_H, ATLAS_W, 4)[::-1].copy()
    bpy.data.images.remove(im)
def rect(x0, y0, x1, y1, h): A[int(round(y0)):int(round(y1)), int(round(x0)):int(round(x1)), :3] = hexc(h)
for n, (a, b, c, d) in SWATCH_PX.items(): rect(a, b, c, d, SWATCH_HEX[n])
FNT = {'M': ['10001','11011','10101','10101','10001','10001','10001'], 'E': ['11111','10000','10000','11110','10000','10000','11111'],
       'T': ['11111','00100','00100','00100','00100','00100','00100'], 'R': ['11110','10001','10001','11110','10100','10010','10001'],
       'O': ['01110','10001','10001','10001','10001','10001','01110'], 'B': ['11110','10001','10001','11110','10001','10001','11110'],
       'U': ['10001','10001','10001','10001','10001','10001','01110'], 'S': ['01111','10000','10000','01110','00001','00001','11110']}
def led(s, x0, ybase, p, fill=.76):
    x = x0
    for ch in s:
        for r, row_ in enumerate(FNT[ch]):
            for c, bit in enumerate(row_):
                if bit == '1':
                    px, py = x + c * p, ybase - (6 - r) * p
                    rect(px, py - p * fill, px + p * fill, py, 'FF7A10')
        x += 6 * p
a, b, c, d = CELL['LED_F']; rect(a, b, c, d, '050506'); S_ = (c - a) / 1.84
led('METROBUS', a + .19 * S_, d - .065 * S_, .030 * S_)
a, b, c, d = CELL['LED_S']; rect(a, b, c, d, '050506'); S_ = (c - a) / .66
led('METRO', a + .03 * S_, d - .05 * S_, .02 * S_, fill=.8)
img = bpy.data.images.get(ATLAS_NAME)
if img and tuple(img.size) != (ATLAS_W, ATLAS_H):
    bpy.data.images.remove(img); img = None
if not img:
    img = bpy.data.images.new(ATLAS_NAME, ATLAS_W, ATLAS_H, alpha=False)
img.pixels.foreach_set(A[::-1].ravel())
img.filepath_raw = ATLAS_PATH; img.file_format = 'PNG'
img.save()
img.source = 'FILE'; img.filepath = ATLAS_PATH; img.reload()
img.filepath = '//textures/' + ATLAS_NAME
print('atlas written', ATLAS_PATH, img.size[:])
