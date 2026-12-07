"""Pilot ağaç kiti (G6): 6 prototip (+6 uzak), tek parça (gövde + taç), low-poly yuvarlak kümeli taçlar.

Prototipler birim ağaçtır (zemin z=0, merkez x=y=0, tam `PROTOS[i].height` / `.diameter`). Uygulama ve
Blender sahnesi her ağacı `placement(tree, i)` ile ölçekleyip döndürerek yerleştirir; geometri paylaşılır.

Saf-Python kısımlar (`select_proto`, `placement`, `tone_for`) Blender'sız çalışır; `build_kit` bpy ister.
Malzeme adları Swift tarafıyla sabit: PilotFoliage1/2/3, PilotTrunk.
"""
from dataclasses import dataclass
import math
import random

FOLIAGE_HEX = ('#6F9A5E', '#5A8650', '#86A96E')   # ton 1 orta, ton 2 koyu, ton 3 açık
TRUNK_HEX = '#7A6250'
FOLIAGE_NAMES = ('PilotFoliage1', 'PilotFoliage2', 'PilotFoliage3')
TRUNK_NAME = 'PilotTrunk'


@dataclass(frozen=True)
class Proto:
    name: str
    kind: str            # A yuvarlak, B sütun, C genç
    height: float
    diameter: float
    crown_base: float    # taç tabanının zemin üstü yüksekliği
    trunk_radius: float
    clusters: tuple      # (x, y, z, r) taç kümeleri (kaba; remesh sonrası H/D'ye oturtulur)
    near_tris: int       # taç hedefi (gövde ayrıca ~16 üçgen)
    far_tris: int


PROTOS = (
    Proto('A1', 'A', 8.0, 6.0, 1.8, .20,
          ((0, 0, 5.2, 2.5), (1.5, .4, 4.3, 1.8), (-1.2, -1.0, 4.5, 1.9), (-.1, 1.3, 6.0, 1.7)), 170, 48),
    Proto('A2', 'A', 8.0, 6.6, 1.7, .20,
          ((0, 0, 5.0, 2.4), (-1.7, .3, 4.2, 1.8), (1.4, -1.2, 4.4, 1.9), (.6, 1.6, 5.6, 1.7)), 170, 48),
    Proto('B1', 'B', 10.0, 4.0, 2.4, .15,
          ((0, 0, 4.6, 1.7), (.25, 0, 6.6, 1.55), (-.2, .15, 8.4, 1.25)), 130, 42),
    Proto('B2', 'B', 9.0, 4.4, 2.0, .15,
          ((0, 0, 4.2, 1.9), (.3, -.2, 6.4, 1.6), (-.15, .15, 7.9, 1.2)), 130, 42),
    Proto('C1', 'C', 4.0, 3.0, 1.2, .11,
          ((0, 0, 2.7, 1.45), (.55, .3, 2.3, 1.0)), 95, 34),
    Proto('C2', 'C', 4.4, 3.4, 1.3, .12,
          ((0, 0, 2.9, 1.6), (-.6, -.3, 2.5, 1.1)), 95, 34),
)


def select_proto(tree, index=0):
    """Prototip indeksi: tip (C genç/küçük, B dar, A yuvarlak) × boy varyantı (index'e göre deterministik)."""
    variant = (index * 7 + int(abs(tree.x) * 3 + abs(tree.y) * 5)) % 2
    if tree.height < 5 or tree.diameter < 3.5:
        return 4 + variant
    if tree.height / tree.diameter > 1.8:
        return 2 + variant
    return variant


def tone_for(tree, proto):
    """0 orta, 1 koyu, 2 açık yaprak tonu. Sütun tipi koyu."""
    if PROTOS[proto].kind == 'B':
        return 1
    if tree.tint < .35:
        return 1
    if tree.tint > .65:
        return 2
    return 0


def placement(tree, index):
    """json kaydı: anchor'a göre metre, z yok (Swift arazi yüksekliğini kendisi alır)."""
    proto = select_proto(tree, index)
    p = PROTOS[proto]
    rng = random.Random(index)
    jitter = lambda: 1 + rng.uniform(-.08, .08)   # noqa: E731
    return {'x': round(tree.x, 2), 'y': round(tree.y, 2), 'yaw': round(rng.uniform(0, math.tau), 3),
            'sxy': round(tree.diameter / p.diameter * jitter(), 3),
            'sz': round(tree.height / p.height * jitter(), 3),
            'proto': proto, 'tone': tone_for(tree, proto)}


# ---------------------------------------------------------------- Blender (headless)

def _linear(hex_value):
    c = [int(hex_value[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c)


def material(name, hex_value):
    import bpy
    existing = bpy.data.materials.get(name)
    if existing:
        return existing
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*_linear(hex_value), 1)
    shader = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value = m.diffuse_color
    shader.inputs['Roughness'].default_value = .95
    shader.inputs['Specular IOR Level'].default_value = .05
    return m


def _crown(proto, target_tris, voxel=.08):
    """Kümelerin birleşimi → voxel remesh (tek kabuk) → decimate → H/D'ye oturt."""
    import bpy
    import bmesh
    from mathutils import Matrix, Vector

    bm = bmesh.new()
    for x, y, z, r in proto.clusters:
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation((x, y, z)))
    mesh = bpy.data.meshes.new(proto.name + '_crown')
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(proto.name + '_crown', mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    remesh = obj.modifiers.new('remesh', 'REMESH')
    remesh.mode = 'VOXEL'
    remesh.voxel_size = voxel
    remesh.adaptivity = 0
    bpy.ops.object.modifier_apply(modifier=remesh.name)
    tris = len(obj.data.loop_triangles) if obj.data.loop_triangles else 0
    obj.data.calc_loop_triangles()
    tris = len(obj.data.loop_triangles)
    decimate = obj.modifiers.new('decimate', 'DECIMATE')
    decimate.decimate_type = 'COLLAPSE'
    decimate.use_collapse_triangulate = True
    decimate.ratio = min(1.0, target_tris / max(tris, 1))
    bpy.ops.object.modifier_apply(modifier=decimate.name)
    # tek parça: remesh sonrası kopuk küçük parça kalmasın
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    # H/D'ye oturt
    zs = [v.co.z for v in bm.verts]
    xs = [v.co.x for v in bm.verts]
    ys = [v.co.y for v in bm.verts]
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    width = max(max(xs) - min(xs), max(ys) - min(ys))
    sxy = proto.diameter / width
    sz = (proto.height - proto.crown_base) / (max(zs) - min(zs))
    z0 = min(zs)
    for v in bm.verts:
        v.co = Vector(((v.co.x - cx) * sxy, (v.co.y - cy) * sxy, (v.co.z - z0) * sz + proto.crown_base))
    bm.normal_update()
    # yumuşak taç (Mapbox ağaçları gibi pürüzsüz lekeler), yalnız 85° üstü keskin
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(85):
            e.smooth = False
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    return obj


def _trunk(proto, sides=5):
    """5 (uzakta 4) yanlı konik gövde: zemin altı −0.4 m'den taç içine. Kapalı, taç tabanından yukarı girer."""
    import bpy
    import bmesh
    bm = bmesh.new()
    top = proto.crown_base + .38 * (proto.height - proto.crown_base)
    rings = ((-.4, proto.trunk_radius * 1.2), (top, proto.trunk_radius * .8))
    layers = []
    for z, r in rings:
        layers.append([bm.verts.new((r * math.cos(math.tau * i / sides), r * math.sin(math.tau * i / sides), z))
                       for i in range(sides)])
    for lower, upper in zip(layers, layers[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((lower[i], lower[j], upper[j], upper[i]))
    bm.faces.new(layers[0][::-1])
    bm.faces.new(layers[-1])
    bm.normal_update()
    for f in bm.faces:
        f.smooth = False
    mesh = bpy.data.meshes.new(proto.name + '_trunk')
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(proto.name + '_trunk', mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _join(objects, name, materials):
    import bpy
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = name
    obj.data.name = name
    return obj


def build_proto(proto, far=False):
    """Tek nesne: yuvarlak kümeli taç (PilotFoliage1) + gövde (PilotTrunk), taç içine girmiş."""
    import bpy
    crown = _crown(proto, proto.far_tris if far else proto.near_tris, voxel=.12 if far else .08)
    # uzak sürümde gövde 4 yanlı olamaz (aynı fonksiyon); gövde sayısı zaten ~28 üçgen
    trunk = _trunk(proto, 4 if far else 5)
    foliage, wood = material(FOLIAGE_NAMES[0], FOLIAGE_HEX[0]), material(TRUNK_NAME, TRUNK_HEX)
    crown.data.materials.append(foliage)
    trunk.data.materials.append(wood)
    # join sonrası slot sırası: [PilotFoliage1, PilotTrunk]
    obj = _join([crown, trunk], proto.name + ('_far' if far else ''), None)
    bpy.ops.object.mode_set(mode='OBJECT') if bpy.context.mode != 'OBJECT' else None
    return obj


def build_kit():
    """Tüm prototipleri sahneye ekler; `{ad: nesne}` döndürür."""
    kit = {}
    for proto in PROTOS:
        kit[proto.name] = build_proto(proto)
        kit[proto.name + '_far'] = build_proto(proto, far=True)
    return kit


def tri_count(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def unweld(obj):
    """Üçgen çorbası: köşe başına bir nokta, köşe normali özel normal olarak korunur.

    USD faceVarying normalleri SceneKit'e ayrı (köşe sayısı farklı) kaynak olarak yüklenir; indeksler
    bu yüzden köşe kaynağıyla tutmaz (G6'da `GeometryBatcher.bake` üçgenleri karıştırıyordu). Nokta sayısı
    = normal sayısı olunca tek indeks uzayı kalır. Yalnız uygulama kiti için; sahne kopyaları kaynaşık kalır.
    """
    import bpy
    me = obj.data
    me.calc_loop_triangles()
    co = [v.co.copy() for v in me.vertices]
    normals = [tuple(n.vector) for n in me.corner_normals]
    points, faces, slots, custom = [], [], [], []
    for tri in me.loop_triangles:
        base = len(points)
        for v, loop in zip(tri.vertices, tri.loops):
            points.append(tuple(co[v]))
            custom.append(normals[loop])
        faces.append((base, base + 1, base + 2))
        slots.append(tri.material_index)
    materials = list(me.materials)
    fresh = bpy.data.meshes.new(obj.name)
    fresh.from_pydata(points, [], faces)
    for m in materials:
        fresh.materials.append(m)
    fresh.polygons.foreach_set('material_index', slots)
    fresh.polygons.foreach_set('use_smooth', [True] * len(faces))
    fresh.update()
    fresh.normals_split_custom_set(custom)
    obj.data = fresh
