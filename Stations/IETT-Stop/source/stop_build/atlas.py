# Paints textures/iett_stop_atlas.png. Headless, never touches a .blend:
#   Blender -b --python stop_build/atlas.py
import bpy, os, math, zlib, struct
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'cells.py'), encoding='utf-8').read())
W = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(W, 'textures', 'iett_stop_atlas.png')
FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
font = bpy.data.fonts.load(FONT)

sc = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
def lin(c):
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
mats = {}
def mat(h):
    if h not in mats:
        m = bpy.data.materials.new(h)
        r, g, b = (lin(int(h[i:i+2], 16) / 255) for i in (0, 2, 4))
        m.diffuse_color = (r, g, b, 1)
        mats[h] = m
    return mats[h]
Z = [0.0]
def add(verts, faces, h):
    Z[0] += .02
    me = bpy.data.meshes.new('a')
    me.from_pydata([(x, ATLAS - y, Z[0]) for x, y in verts], [], faces)
    me.materials.append(mat(h))
    ob = bpy.data.objects.new('a', me)
    sc.collection.objects.link(ob)
def rect(a, b, c, d, h):
    add([(a, b), (c, b), (c, d), (a, d)], [(3, 2, 1, 0)], h)
def poly(pts, h):
    add(pts, [tuple(range(len(pts) - 1, -1, -1))], h)
def disc(cx, cy, r, h, seg=64, sy=1.0):
    poly([(cx + r * math.cos(2 * math.pi * i / seg), cy + sy * r * math.sin(2 * math.pi * i / seg)) for i in range(seg)], h)
def text(s, size, x, y, h, align='CENTER', space=1.0):
    Z[0] += .02
    cu = bpy.data.curves.new('t', 'FONT')
    cu.body = s; cu.font = font; cu.size = size; cu.align_x = align; cu.space_character = space
    cu.resolution_u = 4
    cu.materials.append(mat(h))
    ob = bpy.data.objects.new('t', cu)
    ob.location = (x, ATLAS - y, Z[0])
    sc.collection.objects.link(ob)

# ---- flat backgrounds
rect(0, 0, ATLAS, ATLAS, '101010')
# ---- poster (generic: stylised skyline, no brand)
a, b, c, d = CELL['POSTER']; w = c - a; h = d - b
rect(a, b, c, d, '0E5E86')
rect(a, b + h * .10, c, b + h * .36, '1A7FA6')
rect(a, b + h * .36, c, b + h * .62, '4FB3CE')
disc(a + w * .68, b + h * .40, w * .19, 'FFC53D')
disc(a + w * .68, b + h * .40, w * .14, 'FFD76E')
# skyline: dome + minarets + blocks (invented, not a real building)
base = b + h * .66
for x0, x1, top, col in ((.0, .14, .58, '12455F'), (.12, .24, .50, '164F6C'), (.74, .86, .54, '164F6C'), (.85, 1.0, .47, '12455F')):
    rect(a + w * x0, b + h * top, a + w * x1, base, col)
cx = a + w * .49
disc(cx, base - h * .06, w * .19, '0F3B52')
rect(cx - w * .24, base - h * .06, cx + w * .24, base, '0F3B52')
for dx in (-.28, .28):
    rect(cx + w * dx - 4, b + h * .42, cx + w * dx + 4, base, '0F3B52')
    poly([(cx + w * dx - 5, b + h * .42), (cx + w * dx, b + h * .385), (cx + w * dx + 5, b + h * .42)], '0F3B52')
rect(a, base, c, b + h * .80, '0B2C40')
for i in range(5):
    rect(a + w * (.06 + i * .19), base + 18 + (i % 2) * 14, a + w * (.17 + i * .19), base + 24 + (i % 2) * 14, '2E89A8')
text('ŞEHRİNİ', 44, a + w * .5, b + h * .115, 'FFFFFF', space=1.02)
text('KEŞFET', 56, a + w * .5, b + h * .225, 'FFC53D', space=1.02)
rect(a, b + h * .80, c, d, 'F4F4F0')
text('Toplu taşımayla', 26, a + w * .5, b + h * .875, '0E5E86')
text('her yere yakınsın', 26, a + w * .5, b + h * .935, '0E5E86')
# ---- etched glass cells: drawn black = clear, white = frosted; converted to alpha below
PX_M = 512 / 2.15          # panel 2.15 m tall
def stripes(c_name):
    a, b, c, d = CELL[c_name]
    yc = d - (1.25 - .25) * PX_M
    rect(a, yc - 17, c, yc - 7, 'FFFFFF')
    rect(a, yc + 7, c, yc + 17, 'FFFFFF')
    return yc
for name in ('GLASS_IBB', 'GLASS_IETT', 'GLASS_PLAIN'):
    stripes(name)
for name, u, label, url, sy in (('GLASS_IBB', .60, 'İBB', 'www.ibb.gov.tr', 1.0), ('GLASS_IETT', .40, 'İETT', 'www.iett.gov.tr', 1.22)):
    a, b, c, d = CELL[name]
    yc = d - (1.25 - .25) * PX_M
    cx = a + (c - a) * u
    disc(cx, yc, 49, '101010', sy=sy)          # clear keyline around the emblem
    disc(cx, yc, 45, 'FFFFFF', sy=sy)
    disc(cx, yc, 38, '101010', sy=sy)
    if name == 'GLASS_IBB':
        disc(cx, yc, 33, 'FFFFFF')             # plain roundel, deliberately not the real emblem
        text(label, 26, cx, yc + 9, '101010')
    else:
        text(label, 24, cx, yc + 9, 'FFFFFF')
        rect(cx - 24, yc - 26, cx + 24, yc - 22, 'FFFFFF'); rect(cx - 24, yc + 22, cx + 24, yc + 26, 'FFFFFF')
    text(url, 13, cx, yc + 76, 'FFFFFF')
# ---- info panel
a, b, c, d = CELL['INFO']; w = c - a; h = d - b
rect(a, b, c, d, 'F7F5EE')
rect(a, b, c, b + 38, 'C8102E')
text('HAT BİLGİ', 13, a + w / 2, b + 25, 'FFFFFF')
for i in range(5):
    rect(a + 8, b + 48 + i * 9, a + w * (.82 - .06 * (i % 3)), b + 51 + i * 9, '8E8E8E')
rect(a + 8, b + 100, c - 8, d - 42, 'E6E9E2')
for pts, col, t in (([(.14, .90), (.32, .68), (.32, .44), (.62, .28), (.82, .08)], 'C8102E', 2.2),
                    ([(.86, .86), (.58, .62), (.20, .50), (.14, .16)], '6E7E94', 1.3),
                    ([(.14, .30), (.50, .36), (.86, .50)], '6E7E94', 1.3)):
    mx0, my0, mx1, my1 = a + 8, b + 100, c - 8, d - 42
    pp = [(mx0 + (mx1 - mx0) * u, my0 + (my1 - my0) * (1 - v)) for u, v in pts]
    for (x0, y0), (x1, y1) in zip(pp, pp[1:]):
        L = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / L * t, (x1 - x0) / L * t
        poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], col)
    for x0, y0 in pp:
        disc(x0, y0, t + 1.8, col, seg=16)
for i in range(3):
    rect(a + 8, d - 34 + i * 10, a + w * (.86 - .14 * i), d - 31 + i * 10, '8E8E8E')
# ---- top sign
a, b, c, d = CELL['SIGN']; w = c - a; h = d - b
rect(a, b, c, d, 'F2F4F5')
disc(a + w / 2, b + h * .42, 30, '143A7B'); disc(a + w / 2, b + h * .42, 24, 'F2F4F5')
text('İETT', 15, a + w / 2, b + h * .42 + 5, '143A7B')
text('DURAK', 15, a + w / 2, b + h * .90, '143A7B')
# ---- swatches
for n, h_ in (('BLACK', '0B0C0D'), ('GREY', '35383B'), ('WHITE', 'F2F2EE'), ('NAVY', '12306E'), ('RUBBER', '0A0A0A'), ('STEEL_L1', '8E9398')):
    rect(*CELL[n], h_)
for n in ('STEEL', 'STEEL2', 'BENCH'):
    rect(*CELL[n], 'D8DADB')

cam = bpy.data.objects.new('c', bpy.data.cameras.new('c'))
cam.data.type = 'ORTHO'; cam.data.ortho_scale = ATLAS; cam.data.clip_end = 400
cam.location = (ATLAS / 2, ATLAS / 2, 200)
sc.collection.objects.link(cam); sc.camera = cam
r = sc.render
r.engine = 'BLENDER_WORKBENCH'
r.resolution_x = r.resolution_y = ATLAS; r.resolution_percentage = 100
sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'MATERIAL'
sc.display.shading.show_shadows = False; sc.display.shading.show_cavity = False; sc.display.shading.show_object_outline = False
sc.display.render_aa = '32'
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
tmp = OUT + '.flat.png'
r.filepath = tmp
bpy.ops.render.render(write_still=True)

im = bpy.data.images.load(tmp)
px = np.array(im.pixels[:], dtype=np.float32).reshape(ATLAS, ATLAS, 4)[::-1].copy()   # row 0 = top
os.remove(tmp)
rng = np.random.default_rng(7)
A = np.ones((ATLAS, ATLAS), dtype=np.float32)
RGB = px[:, :, :3]

def blur1(x, n, axis):
    k = np.ones(n) / n
    return np.apply_along_axis(lambda m: np.convolve(np.r_[m[-n:], m, m[:n]], k, 'same')[n:-n], axis, x)
def lowfreq(h, w, scale):
    g = rng.random((h // scale + 2, w // scale + 2)).astype(np.float32)
    yi = np.linspace(0, g.shape[0] - 1.001, h); xi = np.linspace(0, g.shape[1] - 1.001, w)
    y0 = yi.astype(int); x0 = xi.astype(int); fy = (yi - y0)[:, None]; fx = (xi - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a_ = g[y0][:, x0]; b_ = g[y0][:, x0 + 1]; c_ = g[y0 + 1][:, x0]; d_ = g[y0 + 1][:, x0 + 1]
    return (a_ * (1 - fx) + b_ * fx) * (1 - fy) + (c_ * (1 - fx) + d_ * fx) * fy

def brushed(cellname, base, amp):
    a, b, c, d = CELL[cellname]; h, w = d - b, c - a
    cols = rng.normal(0, 1, (h, w)).astype(np.float32)
    grain = blur1(cols, 41, 0)                          # streaks along v
    grain = grain / grain.std()
    tone = lowfreq(h, w, 24) - .5
    val = base + amp * grain + tone * .02
    RGB[b:d, a:c] = np.stack([val * .985, val * .995, val * 1.0], 2)
    return val
brushed('STEEL', .84, .022)
v = brushed('STEEL2', .80, .016)
a, b, c, d = CELL['STEEL2']; h = d - b
grime = np.linspace(0, 1, h)[:, None] ** 6 * .10 * (.6 + lowfreq(h, c - a, 18))
RGB[b:d, a:c] -= grime[:, :, None]
# bench: steel with perforated fields between the dividers
a, b, c, d = CELL['BENCH']; h, w = d - b, c - a
grain = blur1(rng.normal(0, 1, (h, w)).astype(np.float32), 31, 1)      # grain runs along the seat
val = .80 + .018 * grain / grain.std()
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
pitch = 7.0
gx = (xx + (np.floor(yy / pitch) % 2) * pitch / 2) % pitch - pitch / 2
gy = (yy % pitch) - pitch / 2
dot = np.clip(2.2 - np.sqrt(gx * gx + gy * gy), 0, 1)
mask = np.zeros((h, w), dtype=np.float32)
for i in range(4):
    x0 = int(w * (i / 4 + .018)); x1 = int(w * ((i + 1) / 4 - .018))
    mask[int(h * .14):int(h * .86), x0:x1] = 1
val = val * (1 - dot * mask * .90)
RGB[b:d, a:c] = np.stack([val, val, val * 1.01], 2)
# paving: square tiles with joints, per-tile tint
a, b, c, d = CELL['PAVE']; h, w = d - b, c - a
T = 32
tint = rng.normal(0, .018, (h // T + 2, w // T + 2)).astype(np.float32)
yy, xx = np.mgrid[0:h, 0:w]
val = .61 + tint[yy // T, xx // T] + (lowfreq(h, w, 40) - .5) * .05 + rng.normal(0, .010, (h, w)).astype(np.float32)
val[(yy % T < 1) | (xx % T < 1)] *= .72
RGB[b:d, a:c] = np.stack([val * 1.0, val * .99, val * .965], 2)
a, b, c, d = CELL['CONC']; h, w = d - b, c - a
val = .60 + (lowfreq(h, w, 14) - .5) * .08 + rng.normal(0, .014, (h, w)).astype(np.float32)
RGB[b:d, a:c] = np.stack([val, val, val * .97], 2)
# kerb band: 6 yellow / white segments
a, b, c, d = CELL['KERB']; h, w = d - b, c - a
for i in range(6):
    x0 = a + w * i // 6; x1 = a + w * (i + 1) // 6
    RGB[b:d, x0:x1] = (.93, .75, .10) if i % 2 == 0 else (.90, .90, .87)
RGB[b:d, a:c] *= (.93 + (lowfreq(h, w, 10) - .5) * .12)[:, :, None]
# dusty polycarbonate
a, b, c, d = CELL['DUST']; h, w = d - b, c - a
d1 = lowfreq(h, w, 30); d2 = lowfreq(h, w, 7)
dust = np.clip((d1 * .6 + d2 * .4) - .22, 0, 1) * .50
base = np.array([0x5C, 0x6A, 0x85], dtype=np.float32) / 255
RGB[b:d, a:c] = base[None, None, :] * (1 - dust[:, :, None]) + np.array([.72, .72, .70], dtype=np.float32) * dust[:, :, None]
A[b:d, a:c] = .55
# glass: black=clear, white=frosted
for name in ('GLASS_IBB', 'GLASS_IETT', 'GLASS_PLAIN'):
    a, b, c, d = CELL[name]
    fro = np.clip((RGB[b:d, a:c, 0] - .07) / .85, 0, 1)
    A[b:d, a:c] = .13 + .47 * fro
    clear = np.array([.10, .14, .14], dtype=np.float32)
    RGB[b:d, a:c] = clear[None, None, :] * (1 - fro[:, :, None]) + np.array([.95, .96, .96], dtype=np.float32) * fro[:, :, None]

out8 = (np.clip(np.dstack([RGB, A]), 0, 1) * 255 + .5).astype(np.uint8)
def write_png(path, arr):
    h, w = arr.shape[:2]
    raw = b''.join(b'\x00' + arr[y].tobytes() for y in range(h))
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))
write_png(OUT, out8)
print('ATLAS WRITTEN', OUT, os.path.getsize(OUT))
