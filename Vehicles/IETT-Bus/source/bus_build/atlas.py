exec(open(LIB).read())
# Paints swatches + hi-res decal cells; elevation cells are filled later by bake.py
FONT = "/Applications/Blender.app/Contents/Resources/5.2/datafiles/fonts/Inter.woff2"
font = bpy.data.fonts.get('Inter Variable Regular') or bpy.data.fonts.load(FONT)
sc = bpy.data.scenes.get('_atlas') or bpy.data.scenes.new('_atlas')
for o in list(sc.collection.objects):
    bpy.data.objects.remove(o, do_unlink=True)
tm = {}
def tmat(hexs):
    if hexs not in tm:
        m = bpy.data.materials.new('_am_' + hexs)
        m.diffuse_color = srgb(hexs) + (1.0,)
        tm[hexs] = m
    return tm[hexs]
LAYER = [0.0]
def add(verts, faces, hexs):
    LAYER[0] += .01
    me = bpy.data.meshes.new('_a')
    me.from_pydata([(x, ATLAS - y, LAYER[0]) for x, y in verts], [], faces)
    me.materials.append(tmat(hexs))
    o = bpy.data.objects.new('_a', me)
    sc.collection.objects.link(o)
def rect(x0, y0, x1, y1, hexs):
    add([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(3, 2, 1, 0)], hexs)

def text2d(s, size, align='LEFT', res=3, bold=0.0, space=1.0):
    cu = bpy.data.curves.new('_t', 'FONT')
    cu.body = s; cu.font = font; cu.size = size; cu.align_x = align
    cu.resolution_u = res; cu.fill_mode = 'BOTH'; cu.space_character = space; cu.offset = bold
    ob = bpy.data.objects.new('_t', cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    v = [(p.co.x, p.co.y) for p in me.vertices]; f = [tuple(pp.vertices) for pp in me.polygons]
    w = max(p[0] for p in v) - min(p[0] for p in v) if v else 0
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)
    return v, f, w

def put(s, size, px, py_base, hexs, align='LEFT', bold=0.0, space=1.0):
    v, f, w = text2d(s, size, align, bold=bold, space=space)
    add([(px + a, py_base - b) for a, b in v], f, hexs)
    return w

def disc(cx, cy, r, hexs, seg=40):
    add([(cx + r * math.cos(2*math.pi*i/seg), cy + r * math.sin(2*math.pi*i/seg)) for i in range(seg)], [tuple(range(seg - 1, -1, -1))], hexs)

def emblem(cx, cy, r, fg, bg):
    disc(cx, cy, r, fg); disc(cx, cy, r * .72, bg); disc(cx, cy, r * .42, fg)

Y, W_, B = SWATCH_HEX['yellow'], SWATCH_HEX['white'], SWATCH_HEX['black']
# base + swatches
rect(0, 0, ATLAS, ATLAS, '000000')
for n, (a, b, c, d) in SWATCH_PX.items():
    rect(a, b, c, d, SWATCH_HEX[n])
# checker tile: 8 x 2 squares, white on yellow
a, b, c, d = CELL['CHECK']
rect(a, b, c, d, Y)
sq = (c - a) / 8
for i in range(8):
    for r in range(2):
        if (i + r) % 2 == 0:
            rect(a + i * sq, d - (r + 1) * sq, a + (i + 1) * sq, d - r * sq, W_)
# fleet numbers
for nm, fg, bg in (('FLEET_Y', '23262B', Y), ('FLEET_B', 'F2F2EE', B)):
    a, b, c, d = CELL[nm]
    rect(a, b, c, d, bg)
    put('D2500', 30, a + 10, d - 9, fg, bold=.8)
# logos (generic round emblems + wordmarks, no copied logos)
for nm, fg, bg in (('LOGO_Y', '23262B', Y), ('LOGO_B', 'F2F2EE', B)):
    a, b, c, d = CELL[nm]
    rect(a, b, c, d, bg)
    h = (d - b) * .86; r = h / 2; cy = .5 * (b + d)
    emblem(a + 6 + r, cy, r, fg, bg)
    w1 = put('İETT', h * .72, a + 6 + h + 12, cy + h * .26, fg, bold=1.2)
    x = a + 6 + h + 12 + w1 + 18
    rect(x, cy - r, x + 2.5, cy + r, fg)
    x += 18
    emblem(x + r, cy, r, fg, bg)
    x += h + 12
    put('İSTANBUL', h * .26, x, cy - h * .10, fg)
    put('BÜYÜKŞEHİR', h * .34, x, cy + h * .30, fg, bold=.6)
# accessibility tile (generic pictogram)
a, b, c, d = CELL['ACC']
rect(a, b, c, d, SWATCH_HEX['blue'])
s_ = (c - a)
def AP(u, v): return (a + u * s_, d - v * s_)
disc(a + .47 * s_, d - .80 * s_, .075 * s_, W_, 20)
pts = [(.42, .70), (.52, .70), (.52, .46), (.72, .46), (.80, .22), (.72, .19), (.65, .38), (.42, .38)]
add([AP(*p) for p in pts], [tuple(range(len(pts) - 1, -1, -1))], W_)
disc(a + .44 * s_, d - .30 * s_, .20 * s_, W_, 28); disc(a + .44 * s_, d - .30 * s_, .15 * s_, SWATCH_HEX['blue'], 28)
# plate
a, b, c, d = CELL['PLATE']
rect(a, b, c, d, SWATCH_HEX['plate'])
rect(a + 2, b + 2, c - 2, b + 4, 'C8CACC'); rect(a + 2, d - 4, c - 2, d - 2, 'C8CACC')
rect(a + 2, b + 2, a + 4, d - 2, 'C8CACC'); rect(c - 4, b + 2, c - 2, d - 2, 'C8CACC')
put('34 IET 025', 34, .5 * (a + c), d - 17, 'E8EAEA', align='CENTER', bold=.5)
# LED dot text (5x7)
FNT = {
 '2': ['01110','10001','00001','00110','01000','10000','11111'],
 '5': ['11111','10000','11110','00001','00001','10001','01110'],
 'G': ['01110','10001','10000','10111','10001','10001','01110'],
 'S': ['01111','10000','10000','01110','00001','00001','11110'],
 'A': ['01110','10001','10001','11111','10001','10001','10001'],
 'R': ['11110','10001','10001','11110','10100','10010','10001'],
 'I': ['01110','00100','00100','00100','00100','00100','01110'],
 'Y': ['10001','10001','01010','00100','00100','00100','00100'],
 'E': ['11111','10000','10000','11110','10000','10000','11111'],
 ' ': ['00000'] * 7,
}
AMB = 'FF7A10'
def led(s, x0, ybase, p, fill=.76):
    x = x0
    for ch in s:
        for r, row_ in enumerate(FNT[ch]):
            for c, bit in enumerate(row_):
                if bit == '1':
                    px, py = x + c * p, ybase - (6 - r) * p
                    rect(px, py - p * fill, px + p * fill, py, AMB)
        x += 6 * p
    return x
a, b, c, d = CELL['LED_F']
rect(a, b, c, d, '050506')
S_ = (c - a) / 1.84
ux = led('25G', a + .06 * S_, d - .035 * S_, .034 * S_)
led('SARIYER', ux + .06 * S_, d - .06 * S_, .0245 * S_)
a, b, c, d = CELL['LED_S']
rect(a, b, c, d, '050506')
S_ = (c - a) / .66
led('25G', a + .07 * S_, d - .05 * S_, .026 * S_, fill=.8)

# render
camd = bpy.data.cameras.new('_acam'); camd.type = 'ORTHO'; camd.ortho_scale = ATLAS
cam_ = bpy.data.objects.new('_acam', camd); sc.collection.objects.link(cam_)
cam_.location = (ATLAS / 2, ATLAS / 2, 50); cam_.rotation_euler = (0, 0, 0)
sc.camera = cam_
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'FLAT'; sc.display.shading.color_type = 'MATERIAL'
sc.display.shading.show_shadows = False; sc.display.shading.show_cavity = False; sc.display.shading.show_object_outline = False
sc.display.render_aa = '32'
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.resolution_x = sc.render.resolution_y = ATLAS; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'; sc.render.film_transparent = False
sc.render.filepath = ATLAS_PATH
bpy.ops.render.render(write_still=True, scene='_atlas')
# cleanup
for o in list(sc.collection.objects):
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    if isinstance(me, bpy.types.Mesh) and me.users == 0: bpy.data.meshes.remove(me)
bpy.data.cameras.remove(camd)
bpy.data.scenes.remove(sc)
for m in list(bpy.data.materials):
    if m.name.startswith('_am_'): bpy.data.materials.remove(m)
print('atlas written', ATLAS_PATH)
