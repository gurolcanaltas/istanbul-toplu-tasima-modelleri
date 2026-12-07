import bpy
def show(lod):
    def setex(lc, v):
        lc.exclude = v
        for k in lc.children: setex(k, v)
    def find(lc, name):
        if lc.name == name: return lc
        for k in lc.children:
            r = find(k, name)
            if r: return r
    root = bpy.context.view_layer.layer_collection
    for n in ('MB_LOD0', 'MB_LOD1', 'MB_LOD2'):
        c = find(root, n)
        if c: setex(c, n != lod)
    bpy.context.view_layer.update()
