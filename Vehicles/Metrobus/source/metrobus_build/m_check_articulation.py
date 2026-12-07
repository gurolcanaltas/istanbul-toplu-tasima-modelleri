# Numeric check at +-0.35 and +-0.6 rad: where the skins of one node pass the other node's plate they must stay inside its solid block and its side walls.
exec(open(__import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/mlib.py").read())
pv = bpy.data.objects['MB_Rear_Hinge']; pv.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
def verts(n, zmin=.46):
    return [v.co.copy() for v in bpy.data.objects[n].data.vertices if v.co.z >= zmin]
def rot(p, a):
    x, y = p.x, p.y - HINGE_Y
    c, s = math.cos(a), math.sin(a)
    return Vector((c * x - s * y, HINGE_Y + s * x + c * y, p.z))
def rotinv(p, a): return rot(p, -a)
outer, inner = verts('MB_R_BellowsOuter'), verts('MB_Bellows')
frontb = [v.co.copy() for v in bpy.data.objects['MB_F_Body'].data.vertices]
rearb = [v.co.copy() for v in bpy.data.objects['MB_R_Body'].data.vertices]
for a in (.35, -.35, .6, -.6):
    # outer skin (rear node) in the front's frame
    o = [rot(p, a) for p in outer]
    past = [p for p in o if p.y > F_END]
    deep = max((p.y for p in o), default=0)
    side = max((abs(p.x) - hw(p.z) for p in past), default=-9)
    # inner skin (bellows node) in the rear's frame
    i = [rotinv(p, a) for p in inner]
    past2 = [p for p in i if p.y < R_END]
    deep2 = min((p.y for p in i), default=0)
    side2 = max((abs(p.x) - hw(p.z) for p in past2), default=-9)
    # rear plate corners vs front plate: gap along the front's axis
    rc = [rot(Vector((sx * 1.275, R_END, .9)), a) for sx in (1, -1)]
    gap = min(F_END - p.y for p in rc)
    print('angle %+.2f | outer skin furthest y %.3f (solid ends %.2f), past plate margin to side wall %.3f | inner skin furthest y %.3f (solid ends %.2f), margin %.3f | plate corner gap %.3f' % (a, deep, F_SOLID, -side, deep2, R_SOLID, -side2, gap))
# radial clearance between the skins, and between the lids
print('radial clearance 1.237-1.222 = 0.015 m; lids 2.955-2.935 = 0.020 m')
