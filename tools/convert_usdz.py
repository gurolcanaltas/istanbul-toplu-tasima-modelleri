"""Convert every **/*.usdz into .blend (textures packed), .glb (+Y up, embedded textures)
and a 1024x640 preview.png next to it. Also makes .blend + preview.png for the module-kit .glb.

    blender -b --factory-startup --python tools/convert_usdz.py              # all models, one Blender process at a time
    blender -b --factory-startup --python tools/convert_usdz.py -- FILE...   # only these files (usdz or glb)

All-models mode starts a fresh Blender child per file, strictly sequentially, and writes
tools/conversion_report.json (triangle counts of the re-imported .glb vs manifest.json).
A file whose child fails is recorded and not retried; after two failures the run stops.
"""
import json
import subprocess
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
MARK = 'RESULT:'


def tri_count(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    n = 0
    for o in objs:
        if o.type != 'MESH':
            continue
        m = o.evaluated_get(dg).to_mesh()
        m.calc_loop_triangles()
        n += len(m.loop_triangles)
        o.evaluated_get(dg).to_mesh_clear()
    return n


def bbox(objs):
    from mathutils import Vector
    pts = []
    for o in objs:
        if o.type == 'MESH':
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi, pts


def import_any(path):
    if path.suffix.lower() == '.glb':
        bpy.ops.import_scene.gltf(filepath=str(path))
    else:
        bpy.ops.wm.usd_import(filepath=str(path), import_textures_mode='IMPORT_PACK')


def render_preview(out_png, pts):
    from mathutils import Vector
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1024, 640
    sc.render.resolution_percentage = 100
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT', 'BLENDER_WORKBENCH'):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            continue
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('PreviewWorld')
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = (0.42, 0.42, 0.44, 1)
    bg.inputs['Strength'].default_value = 1.0
    sc.world = w
    center = sum(pts, Vector()) / len(pts)
    sun = bpy.data.objects.new('PreviewSun', bpy.data.lights.new('PreviewSun', 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (0.9, 0.2, 0.6)
    sc.collection.objects.link(sun)
    cam = bpy.data.objects.new('PreviewCam', bpy.data.cameras.new('PreviewCam'))
    cam.data.lens = 50
    cam.data.clip_start, cam.data.clip_end = 0.1, 5000
    sc.collection.objects.link(cam)
    sc.camera = cam
    direction = Vector((1.0, -1.25, 0.8)).normalized()   # 3/4 view from front-right, above
    cam.rotation_euler = (-direction).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    co, _ = cam.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), [c for p in pts for c in p])
    cam.location = co
    sc.render.image_settings.file_format = 'PNG'
    sc.render.use_stamp_filename = False  # keep local paths out of PNG metadata
    sc.render.use_stamp_date = False
    sc.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)


def convert_one(src):
    src = Path(src).resolve()
    folder, stem = src.parent, src.stem
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import_any(src)
    objs = list(bpy.context.scene.objects)
    meshes = [o for o in objs if o.type == 'MESH']
    lo, hi, pts = bbox(meshes)
    size = [round(hi[i] - lo[i], 3) for i in range(3)]
    tris_src = tri_count(meshes)
    nimg = len([i for i in bpy.data.images if i.source in {'FILE', 'GENERATED'} and i.name != 'Render Result'])
    res = {'file': str(src.relative_to(ROOT)), 'imported_tris': tris_src, 'blender_size_xyz': size,
           'images': nimg, 'materials': len(bpy.data.materials)}
    # blend: pack textures, relative-free
    bpy.ops.file.pack_all()
    for i in bpy.data.images:
        if i.packed_file:
            i.filepath = '//textures/' + Path(i.filepath or i.name).name
    # libraries.write keeps only data blocks, so no UI state or absolute save path is stored
    ids = set(bpy.data.objects) | set(bpy.data.collections) | set(bpy.data.scenes) | set(bpy.data.materials) | set(bpy.data.images) | set(bpy.data.meshes) | set(bpy.data.node_groups) | set(bpy.data.worlds) | set(bpy.data.cameras) | set(bpy.data.lights)
    bpy.data.libraries.write(str(folder / f'{stem}.blend'), ids, path_remap='NONE', compress=True, fake_user=False)
    # glb
    if src.suffix.lower() != '.glb':
        glb = folder / f'{stem}.glb'
        bpy.ops.export_scene.gltf(filepath=str(glb), export_format='GLB', export_yup=True,
                                  export_image_format='AUTO', export_apply=True)
        res['glb_bytes'] = glb.stat().st_size
    # preview
    render_preview(folder / 'preview.png', pts)
    # verify glb by re-import
    if src.suffix.lower() != '.glb':
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(folder / f'{stem}.glb'))
        ms = [o for o in bpy.context.scene.objects if o.type == 'MESH']
        res['glb_tris'] = tri_count(ms)
    print(MARK + json.dumps(res))


def find_inputs():
    files = sorted(ROOT.glob('*/*/*.usdz'))
    files += sorted(ROOT.glob('Stations/Metrobus-Station-Kit/*.glb'))
    return files


def orchestrate():
    manifest = {m['file']: m for m in json.loads((ROOT / 'manifest.json').read_text())['models']}
    report, failures = [], 0
    for f in find_inputs():
        rel = str(f.relative_to(ROOT))
        print(f'--- {rel}', flush=True)
        p = subprocess.run([bpy.app.binary_path, '-b', '--factory-startup', '--python', __file__, '--', str(f)],
                           capture_output=True, text=True)
        line = next((l for l in p.stdout.splitlines() if l.startswith(MARK)), None)
        if p.returncode != 0 or not line:
            failures += 1
            report.append({'file': rel, 'error': f'exit {p.returncode}', 'tail': (p.stdout + p.stderr)[-800:]})
            print('FAILED', rel, flush=True)
            if failures >= 2:
                print('Two failures: stopping. Investigate the root cause before running again.')
                break
            continue
        r = json.loads(line[len(MARK):])
        m = manifest.get(rel)
        if m and 'glb_tris' in r:
            r['manifest_tris'] = m['triangles']
            r['delta_vs_manifest_pct'] = round(100 * (r['glb_tris'] - m['triangles']) / m['triangles'], 2)
        report.append(r)
        print({k: r[k] for k in r if k != 'file'}, flush=True)
    (ROOT / 'tools' / 'conversion_report.json').write_text(json.dumps(report, indent=1, ensure_ascii=False))
    sys.exit(1 if failures else 0)


if '--' in sys.argv and sys.argv[sys.argv.index('--') + 1:]:
    for a in sys.argv[sys.argv.index('--') + 1:]:
        convert_one(a)
else:
    orchestrate()
