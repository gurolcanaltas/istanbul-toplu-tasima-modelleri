# In Blender: raw OBJ for both LODs into export/zincirlikuyu_raw. Same OBJ settings as export_iett.py. ZK_Preview is never exported.
import bpy, os
W = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
RAW = W + '/export/zincirlikuyu_raw/'; os.makedirs(RAW, exist_ok=True)
ORDER = ['ZK_Asphalt', 'ZK_LaneMark', 'ZK_Concrete', 'ZK_Steel', 'ZK_Green', 'ZK_Lamp', 'ZK_Sign', 'ZK_Glass']
for lod in (0, 1):
    objs = [o for o in bpy.data.collections['ZK_LOD%d' % lod].objects if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.obj_export(filepath=RAW + 'zincirlikuyu_lod%d.obj' % lod, export_selected_objects=True, forward_axis='NEGATIVE_Z', up_axis='Y', export_materials=True,
                          apply_modifiers=True, export_triangulated_mesh=True, export_uv=True, export_normals=True, path_mode='RELATIVE')
    print('exported', lod, len(objs))
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.collections['ZK_LOD1'].objects: o.hide_set(True)
