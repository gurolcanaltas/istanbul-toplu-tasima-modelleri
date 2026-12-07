#!/usr/bin/env python3
"""Export İETT bus / stop OBJ+MTL assets from their .blend sources (W/PLAN.md contract).

Usage (never saves the source .blend):
  /Applications/Blender.app/Contents/MacOS/Blender -b IETTBus.blend  --python scripts/export_iett.py -- bus
  /Applications/Blender.app/Contents/MacOS/Blender -b IETTStop.blend --python scripts/export_iett.py -- stop

Bus output (W/export):
  iett_bus_lod0.obj              body, glass, interior, lights, static inner dual tyres
  iett_bus_wheel_left_lod0.obj   left wheel, origin on its own axle centre, spins about X
  iett_bus_wheel_right_lod0.obj  right wheel, origin on its own axle centre, spins about X
  iett_bus_lod1.obj              simplified body with opaque glass
  iett_bus_wheel_lod1.obj        shared simplified wheel, origin on its own axle centre
  iett_bus_lod2.obj              one mesh, one material, wheels included
Stop output: iett_stop_lod0.obj, iett_stop_lod1.obj (collections Stop_LOD0, Stop_LOD1), PBR lines on, Ke and d added to the MTL.

OBJ settings: forward -Z, up Y, triangulated, modifiers applied, materials on, texture paths relative.
"""
import os
import sys

import bpy

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPORT = os.path.join(W, 'export')
SOURCES = {'bus': 'IETTBus.blend', 'stop': 'IETTStop.blend'}


def fail(msg):
    print('EXPORT ERROR:', msg)
    sys.exit(1)


def layer_collection(lc, name):
    if lc.name == name:
        return lc
    for child in lc.children:
        found = layer_collection(child, name)
        if found:
            return found
    return None


def include_all():
    """Exclusion only lives in this headless session; nothing is ever saved."""
    def walk(lc):
        lc.exclude = False
        lc.hide_viewport = False
        for child in lc.children:
            walk(child)
    walk(bpy.context.view_layer.layer_collection)
    bpy.context.view_layer.update()


def meshes_in(coll_name):
    coll = bpy.data.collections.get(coll_name)
    if coll is None:
        fail('collection %s not found in %s' % (coll_name, bpy.data.filepath))
    return [o for o in coll.all_objects if o.type == 'MESH']


def write_obj(objs, filename, **extra):
    if not objs:
        fail('nothing to export for ' + filename)
    os.makedirs(EXPORT, exist_ok=True)
    bpy.ops.object.mode_set(mode='OBJECT') if bpy.context.mode != 'OBJECT' else None
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    path = os.path.join(EXPORT, filename)
    bpy.ops.wm.obj_export(
        filepath=path,
        export_selected_objects=True,
        forward_axis='NEGATIVE_Z',
        up_axis='Y',
        export_materials=True,
        apply_modifiers=True,
        export_triangulated_mesh=True,
        export_uv=True,
        export_normals=True,
        path_mode='RELATIVE',
        **extra,
    )
    tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
    mats = sorted({m.name for o in objs for m in o.data.materials if m})
    print('WROTE %s  objects=%d  tris=%d  materials=%d %s' % (filename, len(objs), tris, len(mats), mats))


def at_origin(obj):
    """Put an object on the origin for a wheel export (unsaved, session only)."""
    obj.location = (0.0, 0.0, 0.0)
    obj.rotation_euler = (0.0, 0.0, 0.0)
    bpy.context.view_layer.update()


def export_bus():
    include_all()
    lod0 = meshes_in('Bus_LOD0')
    spin = {'Wheel_FR', 'Wheel_FL', 'Wheel_RR', 'Wheel_RL'}
    # Body keeps the static inner dual tyres (Wheel_*_Inner); spinning wheels go to their own files.
    write_obj([o for o in lod0 if o.name not in spin], 'iett_bus_lod0.obj')
    for side, name in (('left', 'Wheel_FL'), ('right', 'Wheel_FR')):
        wheel = bpy.data.objects.get(name)
        if wheel is None:
            fail(name + ' missing')
        at_origin(wheel)
        write_obj([wheel], 'iett_bus_wheel_%s_lod0.obj' % side)

    lod1 = meshes_in('Bus_LOD1')
    write_obj([o for o in lod1 if not o.name.startswith('Wheel_LOD1')], 'iett_bus_lod1.obj')
    wheel1 = bpy.data.objects.get('Wheel_LOD1_FR')
    if wheel1 is None:
        fail('Wheel_LOD1_FR missing')
    at_origin(wheel1)
    write_obj([wheel1], 'iett_bus_wheel_lod1.obj')

    write_obj(meshes_in('Bus_LOD2'), 'iett_bus_lod2.obj')

    body = bpy.data.objects.get('Bus_Body')
    if body is not None:
        print('METADATA', {k: (list(body[k]) if hasattr(body[k], '__len__') else body[k]) for k in body.keys()})


# Representative opacity for importers that read `d` and ignore `map_d` (the exact mask lives in the atlas alpha).
STOP_D = {'Stop_Glass': 0.30, 'Stop_Roof': 0.55, 'Stop_LOD1_Trans': 0.45}


def fix_stop_mtl(filename):
    """Blender writes map_Ke without Ke and map_d without d. Add both so emission and alpha survive any importer."""
    path = os.path.join(EXPORT, filename)
    with open(path, encoding='utf-8') as f:
        lines = f.read().splitlines()
    blocks, cur = [], []
    for line in lines:
        if line.startswith('newmtl '):
            blocks.append(cur)
            cur = []
        cur.append(line)
    blocks.append(cur)
    out = []
    for block in blocks:
        name = block[0].split(None, 1)[1] if block and block[0].startswith('newmtl ') else None
        keys = {b.split()[0] for b in block if b.strip()}
        if name and 'map_Ke' in keys and 'Ke' not in keys:
            block.insert(1, 'Ke 1.000000 1.000000 1.000000')
        if name and 'map_d' in keys and 'd' not in keys:
            block.insert(1, 'd %.6f' % STOP_D.get(name, 1.0))
        out.extend(block)
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')


def export_stop():
    include_all()
    # Stop_LOD0_NoPlate only exists for per-stop instancing; it shares objects with Stop_LOD0.
    write_obj(meshes_in('Stop_LOD0'), 'iett_stop_lod0.obj', export_pbr_extensions=True)
    write_obj(meshes_in('Stop_LOD1'), 'iett_stop_lod1.obj', export_pbr_extensions=True)
    fix_stop_mtl('iett_stop_lod0.mtl')
    fix_stop_mtl('iett_stop_lod1.mtl')


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    mode = argv[0] if argv else ''
    if mode not in SOURCES:
        fail('mode must be "bus" or "stop"')
    if not bpy.data.filepath:
        fail('run with a source .blend: Blender -b %s --python export_iett.py -- %s' % (SOURCES[mode], mode))
    if os.path.basename(bpy.data.filepath) != SOURCES[mode]:
        print('WARNING: mode %s expects %s, got %s' % (mode, SOURCES[mode], os.path.basename(bpy.data.filepath)))
    export_bus() if mode == 'bus' else export_stop()
    print('EXPORT DONE', mode, 'source not saved:', bpy.data.filepath)


if __name__ == '__main__':
    main()
