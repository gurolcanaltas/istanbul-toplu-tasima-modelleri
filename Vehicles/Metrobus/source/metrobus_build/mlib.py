# Metrobus build helpers. exec()'d by every stage in live Blender, on top of the 12 m bus lib.
# Frame: +Y forward, +X right (door side), z=0 ground. App/OBJ: x=x, y=z_blender, z=-y_blender.
W = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
D = W + "/metrobus_build/"
exec(open(W + "/../../IETT-Bus/source/bus_build/lib.py").read())

# ---- layout. 12 m nose and tail are moved rigidly, so the front and rear ends stay that bus.
SHIFT_F, SHIFT_R = 3.40, -3.25
NOSE_Y, TAIL_Y = 6.0 + SHIFT_F, -6.0 + SHIFT_R      # 9.40, -9.25: 18.65 m
HINGE_Y = -1.67                                     # app z = +1.67
F_END, R_END = -1.05, -2.30                         # flat end plates, app z 1.05 and 2.30 (as capacity_*)
F_SOLID, R_SOLID = -.42, -2.97                      # cavity stops here; the solid block hides the bellows ends
AXLE_A, AXLE_B, AXLE_C = 6.60, .65, -5.95           # app z -6.60, -0.65, +5.95
AXLES_F, AXLES_R = (AXLE_A, AXLE_B), (AXLE_C,)
DOORS = {'1': (7.46, 8.73), '2': (2.95, 4.25), '3': (-4.35, -3.10), '4': (-8.37, -7.13)}
WIN_R_F = [(5.73, 7.38), (4.33, 5.65), (1.37, 2.87), (-.35, 1.29)]
WIN_R_R = [(-5.85, -4.43), (-7.05, -5.93)]
WIN_L_F = [(6.50, 7.82), (4.80, 6.42), (3.08, 4.72), (1.36, 3.00), (-.35, 1.28)]
WIN_L_R = [(-4.50, -3.00), (-5.98, -4.58), (-7.01, -6.06)]
DRIVER = (7.90, 8.68)
LOUVRE = (-8.81, -7.87)
XC, XDUAL = 1.10, .80

_YF0, _YR0 = list(YF), list(YR)
FLAT_RC = .05
SECTION = 'front'
def set_section(name, end=None):
    """Point the lib's plan functions at a section. end overrides the flat end's y (for the cavity)."""
    global YF, YR, SF, SR, RCF, RCR, SECTION
    SECTION = name
    if name == 'front':
        e = F_END if end is None else end
        YF = [(z, y + SHIFT_F) for z, y in _YF0]; YR = [(.3, e), (3.1, e)]
        SF, SR, RCF, RCR = .15, 0.0, .20, FLAT_RC
    else:
        e = R_END if end is None else end
        YR = [(z, y + SHIFT_R) for z, y in _YR0]; YF = [(.3, e), (3.1, e)]
        SF, SR, RCF, RCR = 0.0, .05, FLAT_RC, .22

_belt_z0 = belt_z
def belt_z(col):
    if SECTION == 'rear' and col[0] in ('F', 'FA'): return BELT
    if SECTION == 'front' and col[0] in ('R', 'RA'): return BELT
    return _belt_z0(col)

ROOF = [(2.92, .975, .997), (2.975, .88, .975), (3.01, .68, .94), (3.03, .40, .90), (3.035, .12, .88)]
def roof_xy(col, kx, ky):
    """12 m roof rows scale y about the bus centre. Do the same in each end's own 12 m frame, and leave the middle and the flat plates alone."""
    x, y = col_xy(col, 2.86)
    if SECTION == 'front':
        y12 = y - SHIFT_F
        if y12 > 0: y = y12 * ky + SHIFT_F
    else:
        y12 = y - SHIFT_R
        if y12 < 0: y = y12 * ky + SHIFT_R
    return x * kx, y

def section_shell(cols, rows, roof=ROOF, cap_bottom=False):
    N = len(cols); nf = 2 * N - 2
    v = []
    for z in rows:
        for c in range(nf):
            k = c if c < N else 2 * N - 2 - c
            x, y = col_xy(cols[k], z)
            v.append((-x if c >= N else x, y, z))
    for z0, kx, ky in roof:
        for c in range(nf):
            k = c if c < N else 2 * N - 2 - c
            x, y = roof_xy(cols[k], kx, ky)
            v.append((-x if c >= N else x, y, z0))
    nr = len(rows) + len(roof)
    f = []
    for r in range(nr - 1):
        for c in range(nf):
            d = (c + 1) % nf
            f.append((r * nf + c, (r + 1) * nf + c, (r + 1) * nf + d, r * nf + d))
    f.append(tuple((nr - 1) * nf + c for c in range(nf - 1, -1, -1)))
    if cap_bottom: f.append(tuple(range(nf)))
    return v, f

# ---- collections
def mcoll(name, parent=None):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c
def lod0(part):
    top = mcoll('MB_LOD0')
    return mcoll('MB_LOD0_' + part, top).name

# ---- temporary build materials (mapped to the final set by convert.py)
BUILD_MATS = {'Livery_White': 'F4F4F0', 'Frame_Black': '101113', 'Roof_Ivory': 'F4F4F0', 'Interior_Wall': '74777B', 'Interior_Floor': '3A3D42',
              'Interior_Ceiling': 'A9ABAD', 'Seat_Fabric': '2E3B55', 'Seat_Shell': '2A2C30', 'Pole_Yellow': 'E9B400', 'Door_Frame': '1B1D20',
              'Grey_Trim': '8E9296', 'Lamp_Chrome': 'E2E4E6', 'Lamp_White': 'FFF6DF', 'Lamp_Red': 'C40E0E', 'Lamp_Amber': 'F07A10',
              'Plate_White': 'EDEEEE', 'Bus_Cut': '1B1C1E', 'Led_Board': '08090A', 'Plate': '0E1114', 'Fold_Ridge': '4A4C50', 'Fold_Valley': '17181A',
              'Steel': '55585C', 'Rubber': '1C1D1F', 'Aluminium': 'C8CBCE', 'Glass_Dark': '14161A'}
def ensure_build_mats():
    for k, h in BUILD_MATS.items():
        if k not in bpy.data.materials: get_mat(k, color=srgb(h))

# ---- metrobus atlas, 2048 x 1280, origin top-left. Elevations hold the LOD1/LOD2 look, the rest is colour swatches and LED.
ATLAS_W, ATLAS_H = 2048, 1280
ATLAS_NAME = 'iett_metrobus_atlas.png'
ATLAS_PATH = W + '/textures/' + ATLAS_NAME
EL_L, EL_W, EL_H, EL_YC = 19.2, 2.6, 3.40, .075
ELEV = {'RIGHT': (0, 0, 2048, 363), 'LEFT': (0, 363, 2048, 726), 'TOP': (0, 726, 2048, 1003),
        'FRONT': (0, 1003, 212, 1280), 'REAR': (212, 1003, 424, 1280)}
SWATCH_HEX = dict(white='F4F4F0', black='101113', grey='8E9296', plate='0E1114', wall='74777B', floor='3A3D42', ceil='A9ABAD', seat='2E3B55',
                  shell='2A2C30', pole='E9B400', red='C40E0E', amber='F07A10', lampw='FFF6DF', chrome='E2E4E6', yellow='F2C200',
                  foldr='4A4C50', foldv='17181A', steel='55585C')
SWATCH_PX = {n: (440 + 32 * i, 1003, 472 + 32 * i, 1035) for i, n in enumerate(SWATCH_HEX)}
CELL = {'LED_F': (440, 1040, 918, 1118), 'LED_S': (930, 1040, 1120, 1118)}
def px_uv(px, py): return (px / ATLAS_W, 1.0 - py / ATLAS_H)
def elev_uv(co, n):
    ax, ay, az = abs(n[0]), abs(n[1]), abs(n[2])
    x, y, z = co
    y -= EL_YC
    if az >= ax and az >= ay:
        if n[2] < 0: return swatch_uv('black')
        a, b, c, d = ELEV['TOP']
        return px_uv(a + (y + EL_L / 2) / EL_L * (c - a), b + (x + EL_W / 2) / EL_W * (d - b))
    if ax >= ay:
        a, b, c, d = ELEV['RIGHT'] if n[0] > 0 else ELEV['LEFT']
        t = (y + EL_L / 2) / EL_L if n[0] > 0 else (EL_L / 2 - y) / EL_L
        return px_uv(a + t * (c - a), d - z / EL_H * (d - b))
    a, b, c, d = ELEV['FRONT'] if n[1] > 0 else ELEV['REAR']
    t = (EL_W / 2 - x) / EL_W if n[1] > 0 else (x + EL_W / 2) / EL_W
    return px_uv(a + t * (c - a), d - z / EL_H * (d - b))
def atlas_mat(name, rough=.3, metal=0.0, emission=False, strength=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == 'TEX_IMAGE': nt.nodes.remove(n)
    img = bpy.data.images.get(ATLAS_NAME) or bpy.data.images.load(ATLAS_PATH)
    img.filepath = '//textures/' + ATLAS_NAME
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Linear'; t.location = (-400, 200)
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if emission:
        nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = strength
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    m.roughness = rough; m.metallic = metal
    m.diffuse_color = (1, 1, 1, 1)
    return m
