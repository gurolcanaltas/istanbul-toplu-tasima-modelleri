"""GLB (station-designer) -> USDZ for SceneKit, using the same USD export settings as CityKit.

    /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
        --python tools/station-designer/glb_to_usdz.py -- IN.glb OUT.usdz

The node hierarchy is kept: kit files give one prim per kit_* module at the origin (module library, like
the tree kit); station files give one prim per instance (use_instancing=True keeps shared meshes as USD
instances/prototypes where Blender can).
Meshes are unwelded (trees_kit.unweld) so SceneKit gets a single index space (points == normals),
which GeometryBatcher.bake / StationModel.bend rely on. Material names (st_*) are preserved.
"""
import sys
from pathlib import Path

import bpy

REPO = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import trees_kit  # noqa: E402  (unweld)


def main():
    argv = sys.argv[sys.argv.index('--') + 1:]
    src, dst = Path(argv[0]), Path(argv[1])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(src), merge_vertices=False)
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    # linked duplicates share one mesh datablock; unweld once per datablock
    done = {}
    for o in meshes:
        if o.data.name in done:
            o.data = done[o.data.name]
            continue
        name = o.data.name
        trees_kit.unweld(o)
        done[name] = o.data
    for o in bpy.context.view_layer.objects:
        o.select_set(o.type in ('MESH', 'EMPTY'))
    bpy.context.view_layer.objects.active = meshes[0]
    dst.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.usd_export(
        filepath=str(dst), selected_objects_only=True, export_animation=False, export_hair=False,
        export_uvmaps=False, export_normals=True, export_materials=True, export_armatures=False,
        export_shapekeys=False, export_cameras=False, export_lights=False, export_curves=False,
        export_points=False, export_volumes=False, use_instancing=True, generate_preview_surface=True,
        generate_materialx_network=False, convert_orientation=True, export_global_forward_selection='NEGATIVE_Z',
        export_global_up_selection='Y', export_textures_mode='NEW', overwrite_textures=True,
        relative_paths=True, root_prim_path='/root', export_custom_properties=False, triangulate_meshes=True,
        convert_scene_units='METERS')
    tris = sum(len(o.data.polygons) for o in meshes)
    print(f'glb_to_usdz: {src.name} -> {dst} objects={len(meshes)} meshes={len(done)} tris(sum over objects)={tris}')


main()
