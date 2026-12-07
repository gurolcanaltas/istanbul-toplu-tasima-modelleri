exec(open(LIB).read())
SEG = 36
def lathe(profile, sign=1, seg=SEG):
    """profile: (r, x) around X axis; sign mirrors x (left wheels)."""
    v, f = [], []
    n = len(profile)
    for s in range(seg):
        a = 2 * math.pi * s / seg
        for r, x in profile:
            v.append((sign * x, r * math.cos(a), r * math.sin(a)))
    for s in range(seg):
        t = (s + 1) % seg
        for i in range(n - 1):
            q = (s * n + i, s * n + i + 1, t * n + i + 1, t * n + i)
            f.append(q if sign > 0 else q[::-1])
    return v, f

def tyre_profile(xc=0.0):
    half = [(.30, .112), (.335, .125), (.40, .135), (.455, .133), (.495, .122), (.518, .106), (.53, .090)]
    tread = [(.53, .058), (.521, .056), (.521, .046), (.53, .044), (.53, .012), (.521, .010), (.521, -.010), (.53, -.012),
             (.53, -.044), (.521, -.046), (.521, -.056), (.53, -.058)]
    back = [(r, -x) for r, x in reversed(half)]
    return [(r, x + xc) for r, x in half + tread + back]

RIM = [(.298, .112), (.306, .118), (.300, .125), (.286, .124), (.272, .100), (.258, .060), (.248, .040),
       (.236, .040), (.226, .058), (.205, .066), (.120, .066), (.108, .076), (.100, .098), (.080, .108), (.070, .118), (.0, .122)]

def make_wheel(sign, name_mesh):
    b = Builder()
    v, f = lathe(tyre_profile(), sign); b.add(v, f, 'Rubber')
    # rim barrel + back drum
    v, f = lathe(RIM, sign); b.add(v, f, 'Aluminium')
    # barrel back and drum: dark inner face behind the vents
    back = [(.298, .112), (.298, -.11), (.0, -.11)]
    v, f = lathe(back, sign, 24); b.add(v, f[::1], 'Bus_Cut')
    v, f = lathe([(.24, .03), (.0, .03)], sign, 24); b.add(v, f, 'Bus_Cut')
    # lug nuts
    for i in range(10):
        a = 2 * math.pi * (i + .5) / 10
        cy, cz = .142 * math.cos(a), .142 * math.sin(a)
        ring = [(cy + .021 * math.cos(2*math.pi*k/6), cz + .021 * math.sin(2*math.pi*k/6)) for k in range(6)]
        n = len(b.v)
        vs = [(sign * .062, y, z) for y, z in ring] + [(sign * .094, y, z) for y, z in ring]
        fs = [tuple(range(6, 12))] if sign > 0 else [tuple(range(11, 5, -1))]
        for k in range(6):
            j = (k + 1) % 6
            q = (k, j, j + 6, k + 6)
            fs.append(q if sign > 0 else q[::-1])
        b.add(vs, fs, 'Lamp_Chrome')
    # vent openings: dark ovals on the rim face (read as hand holes; rim stays closed for export)
    for i in range(10):
        a = 2 * math.pi * i / 10
        cy, cz = .186 * math.cos(a), .186 * math.sin(a)
        ring = [(cy + .024 * math.cos(2*math.pi*k/10), cz + .024 * math.sin(2*math.pi*k/10)) for k in range(10)]
        vs = [(sign * .0675, y, z) for y, z in ring]
        b.add(vs, [tuple(range(10)) if sign > 0 else tuple(range(9, -1, -1))], 'Bus_Cut')
    o = b.build(name_mesh, 'Bus_Wheels')
    return o

def vent_cutters(sign):
    objs = []
    for i in range(10):
        a = 2 * math.pi * i / 10
        cy, cz = .186 * math.cos(a), .186 * math.sin(a)
        ring = [(cy + .026 * math.cos(2*math.pi*k/10), cz + .026 * math.sin(2*math.pi*k/10)) for k in range(10)]
        o = prism('_v%d' % i, ring, 'x', .03 if sign > 0 else -.1, .1 if sign > 0 else -.03, 'Bus_Cut')
        objs.append(o)
    return objs

for o in [o for o in bpy.data.objects if o.name.startswith(('Front_Tyre','Front_Rim','Front_Hub','Rear_Tyre'))]:
    del_objs([o])

for nm in ('Wheel_FR', 'Wheel_RR', 'Wheel_FL', 'Wheel_RL', 'Wheel_RR_Inner', 'Wheel_RL_Inner'):
    replace_obj(nm)

meshes = {}
for sign, tag in ((1, 'Wheel_R'), (-1, 'Wheel_L')):
    o = make_wheel(sign, tag)
    cuts = vent_cutters(sign)
    # holes through the rim only: boolean with separated rim would be cleaner, but exact solver handles it
    meshes[sign] = o
    tmpc = bpy.data.collections.new('_vc')
    for c in cuts:
        bpy.context.scene.collection.objects.unlink(c)
        tmpc.objects.link(c)
    # non-manifold lathe input: use hole-tolerant mode via fast-free approach: delete faces inside vents instead
    del_objs(cuts)
    bpy.data.collections.remove(tmpc)
    shade(o, 40)
    o.data.name = tag

def place(name, sign, y):
    me = meshes[sign].data
    o = bpy.data.objects.get(name)
    if not o:
        o = bpy.data.objects.new(name, me); coll('Bus_Wheels').objects.link(o)
    o.data = me
    return o

XC = 1.100        # outer wheel centre |x|; tyre shoulder stays inside body side
FR = meshes[1]; FR.name = 'Wheel_FR'; FR.location = (XC, AXLE_F, ROLL_R)
FL = meshes[-1]; FL.name = 'Wheel_FL'; FL.location = (-XC, AXLE_F, ROLL_R)
RR = bpy.data.objects.new('Wheel_RR', FR.data); coll('Bus_Wheels').objects.link(RR); RR.location = (XC, AXLE_R, ROLL_R)
RL = bpy.data.objects.new('Wheel_RL', FL.data); coll('Bus_Wheels').objects.link(RL); RL.location = (-XC, AXLE_R, ROLL_R)
# Rear inner duals: plain tyres (static in export, merged into body; hidden from side view)
for nm, sign in (('Wheel_RR_Inner', 1), ('Wheel_RL_Inner', -1)):
    v, f = lathe(tyre_profile() + [(.29, -.112)][:0], sign, 28)
    o = new_obj(nm, v, f, 'Rubber', 'Bus_Wheels', smooth=40)
    o.location = (sign * (XC - .30), AXLE_R, ROLL_R)
for o in (FR, FL, RR, RL):
    o['rolling_radius_m'] = ROLL_R
print([ (o.name, tris(o)) for o in coll('Bus_Wheels').objects])
