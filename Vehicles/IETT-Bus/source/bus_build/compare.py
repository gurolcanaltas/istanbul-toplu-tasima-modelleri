exec(open(LIB).read())
exec(open(D+"render_setup.py").read())
def lc_find(lc, name):
    if lc.name == name: return lc
    for k in lc.children:
        r = lc_find(k, name)
        if r: return r
vl = bpy.context.view_layer.layer_collection
def setex(lc, v):
    lc.exclude = v
    for k in lc.children: setex(k, v)
def only(n):
    for x in ('Bus_LOD0', 'Bus_LOD1', 'Bus_LOD2'):
        setex(lc_find(vl, x), x != n)
for n, loc, tgt, lens in (('A', (10.5, 12.0, 2.2), (0, .9, 1.45), 42), ('B', (-11, -11, 2.2), (0, -.7, 1.45), 42)):
    for x in ('Bus_LOD0', 'Bus_LOD1', 'Bus_LOD2'):
        only(x)
        shot('_cmp_%s_%s' % (x, n), loc, tgt, lens=lens, res=(1280, 720), sun_side=30 if n == 'A' else -30)
only('Bus_LOD0')
s.render.resolution_x, s.render.resolution_y = 1600, 900
print('ok')
