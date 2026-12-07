# Mesh helpers for the shelter. exec() this inside Blender. All sizes in metres.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
SB = os.path.dirname(bpy.data.filepath) + '/stop_build'
exec(open(SB + '/cells.py', encoding='utf-8').read())

# ------- orientation contract, repeated into custom props in compose
H = 0.15            # platform top above road (z=0)
class MB:
    """Collects geometry for one object/material slot set."""
    def __init__(self):
        self.v = []; self.f = []; self.uv = []; self.m = []
        self.mats = []
    def slot(self, name):
        if name not in self.mats:
            self.mats.append(name)
        return self.mats.index(name)
    def face(self, pts, uvs, mat):
        i0 = len(self.v)
        self.v.extend([tuple(p) for p in pts])
        self.f.append(tuple(range(i0, i0 + len(pts))))
        self.uv.append(uvs); self.m.append(self.slot(mat))
    def quad(self, a, b, c, d, cell='WHITE', mat='Stop_Matte', uv=None):
        if uv is None:
            uv = ((0, 0), (1, 0), (1, 1), (0, 1))
        self.face((a, b, c, d), [cell_uv(cell, *p) for p in uv], mat)
    def box(self, lo, hi, cell='WHITE', mat='Stop_Matte', skip=(), uvrep=None):
        x0, y0, z0 = lo; x1, y1, z1 = hi
        P = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        F = {'-z':(3,2,1,0),'+z':(4,5,6,7),'-y':(0,1,5,4),'+y':(2,3,7,6),'-x':(3,0,4,7),'+x':(1,2,6,5)}
        for k, idx in F.items():
            if k in skip: continue
            pts = [Vector(P[i]) for i in idx]
            # physical UV span (1 cell = 1 m) so small parts do not squeeze the whole grain cell
            du = min(1.0, (pts[1] - pts[0]).length); dv = min(1.0, (pts[3] - pts[0]).length)
            self.quad(*[P[i] for i in idx], cell=cell, mat=mat, uv=((0, 0), (du, 0), (du, dv), (0, dv)))
    def ring(self, plane, a0, a1, b0, b1, ia0, ia1, ib0, ib1, cell='BLACK', mat='Stop_Matte', flip=False):
        """Picture frame of 4 quads around an inner rectangle in one plane: plane(a, b) -> 3D. Nothing behind the picture, so no z-fighting."""
        rects = (((a0,b0),(a1,b0),(ia1,ib0),(ia0,ib0)), ((a1,b0),(a1,b1),(ia1,ib1),(ia1,ib0)), ((a1,b1),(a0,b1),(ia0,ib1),(ia1,ib1)), ((a0,b1),(a0,b0),(ia0,ib0),(ia0,ib1)))
        for r in rects:
            pts = [plane(a, b) for a, b in r]
            if flip: pts = pts[::-1]
            self.quad(*pts, cell=cell, mat=mat)
    def sweep(self, path, profile, cell='STEEL', mat='Stop_Steel', closed=True, caps=(True, True), up=None, v_rep=1.0):
        """Sweep a closed 2D profile [(a,b)...] along 3D path. a along side, b along normal. Grain along v."""
        P = [Vector(p) for p in path]
        n = len(P)
        T = []
        for i in range(n):
            t = (P[min(i+1, n-1)] - P[max(i-1, 0)]).normalized()
            T.append(t)
        ref = Vector(up) if up else (Vector((0,0,1)) if abs(T[0].z) < .9 else Vector((1,0,0)))
        side = T[0].cross(ref).normalized()
        L = [0.0]
        for a, b in zip(P, P[1:]):
            L.append(L[-1] + (b-a).length)
        tot = L[-1] or 1
        rings = []
        for i in range(n):
            t = T[i]
            side = (side - t * side.dot(t)).normalized()
            nor = t.cross(side).normalized()
            # keep cross-section unsheared at bends
            rings.append([P[i] + side * a + nor * b for a, b in profile])
        m = len(profile)
        cnt = m if closed else m - 1
        perim = sum(math.hypot(profile[(k+1) % m][0]-profile[k][0], profile[(k+1) % m][1]-profile[k][1]) for k in range(cnt))
        uspan = min(1.0, perim / .6)
        vspan = min(1.0, tot / .9) * v_rep
        for i in range(n - 1):
            for j in range(cnt):
                j2 = (j + 1) % m
                u0, u1 = uspan * j / cnt, uspan * (j + 1) / cnt
                v0, v1 = L[i] / tot * vspan, L[i+1] / tot * vspan
                self.quad(rings[i][j], rings[i][j2], rings[i+1][j2], rings[i+1][j], cell, mat, ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
        if caps[0]:
            self.face(list(reversed(rings[0])), [cell_uv(cell, .1 + .1 * math.cos(2*math.pi*k/m), .1 + .1 * math.sin(2*math.pi*k/m)) for k in range(m)], mat)
        if caps[1]:
            self.face(rings[-1], [cell_uv(cell, .1 + .1 * math.cos(2*math.pi*k/m), .1 + .1 * math.sin(2*math.pi*k/m)) for k in range(m)], mat)
    def tube(self, path, r, sides=12, **kw):
        self.sweep(path, circle(r, sides), **kw)
    def build(self, name, coll, sharp_deg=50.0):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        me.update()
        uvl = me.uv_layers.new(name='UVMap')
        k = 0
        for p, uvs in zip(me.polygons, self.uv):
            for li, uv in zip(p.loop_indices, uvs):
                uvl.data[li].uv = uv
        for nm in self.mats:
            me.materials.append(bpy.data.materials[nm])
        for p, mi in zip(me.polygons, self.m):
            p.material_index = mi
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0002)
        bmesh.ops.recalc_face_normals(bm, faces=[]) if False else None
        bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(sharp_deg))
        me.validate()
        me.update()
        o = bpy.data.objects.new(name, me)
        coll.objects.link(o)
        return o

def circle(r, sides, rot=0.0):
    return [(r * math.cos(rot + 2*math.pi*i/sides), r * math.sin(rot + 2*math.pi*i/sides)) for i in range(sides)]
def rrect(w, h, r, seg=2):
    """Rounded rectangle profile, width w along a, height h along b."""
    pts = []
    for cx, cy, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(seg + 1):
            t = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r*math.cos(t), cy + r*math.sin(t)))
    return pts
def bez(p0, p1, p2, n):
    A, B, C = Vector(p0), Vector(p1), Vector(p2)
    return [tuple((1-t)**2*A + 2*(1-t)*t*B + t*t*C) for t in (i/n for i in range(n+1))]
def catmull(pts, per=3):
    P = [Vector(p) for p in pts]
    P = [P[0] + (P[0]-P[1])] + P + [P[-1] + (P[-1]-P[-2])]
    out = []
    for i in range(1, len(P)-2):
        for k in range(per):
            t = k/per
            a,b,c,d = P[i-1],P[i],P[i+1],P[i+2]
            out.append(tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)))
    out.append(tuple(P[-2]))
    return out

# ------- key dimensions (metres, platform top = h, heights given above platform unless Z())
def Z(z):  # height above platform -> scene z
    return H + z
POST_R = .05
FRONT_Y, REAR_Y = .80, 2.10            # post lines
POST_X = -2.37                         # CLP-end posts
WALL_X0, WALL_X1 = -2.30, 2.02         # glass wall
WALL_Y = REAR_Y
GLASS_Z0, GLASS_Z1 = .25, 2.40
PANEL_W = (WALL_X1 - WALL_X0) / 4
JOINTS = [WALL_X0 + PANEL_W * i for i in (1, 2, 3)]
COL_X, COL_Y = 2.26, 1.15              # column centre
COL_W, COL_D = .32, .38                # along X, along Y
COL_TOP = 2.74
ROOF_X0, ROOF_X1 = -2.50, 2.93
ROOF_Y0, ROOF_Y1 = FRONT_Y, 2.22
TUBE_Z, TUBE_R = 2.85, .024
RIBS = [WALL_X0, JOINTS[0], JOINTS[1], JOINTS[2], COL_X]
SHEET_T0 = .24                         # sheet starts behind the open slot under the front tube
CLP_Y0, CLP_Y1 = FRONT_Y + .05, REAR_Y - .05
CLP_Z0, CLP_Z1 = .38, 2.46
CLP_T = .14
BENCH_X0, BENCH_X1 = JOINTS[1] - 1.20, JOINTS[1] + 1.20
RAIL_Y, RAIL_Z, RAIL_R = 1.98, .80, .024
UP_X = 1.90
def rz(t):
    """Top of rib, scene height above platform, t 0 = front tip, 1 = rear edge."""
    return 2.82 + (2.52 - 2.82) * t + 4 * .11 * t * (1 - t)
def ry(t):
    return ROOF_Y0 + (ROOF_Y1 - ROOF_Y0) * t
