# Live or headless (Blender -b IETTMetrobus.blend --python m_export.py). Raw OBJ into W/export/metrobus_raw. Never saves.
import bpy, os
W = __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
RAW = W + '/export/metrobus_raw/'
os.makedirs(RAW, exist_ok=True)
exec(open(W + '/metrobus_build/m_view.py').read())
pv = bpy.data.objects['MB_Rear_Hinge']; pv.rotation_euler = (0, 0, 0)
def meshes(c): return [o for o in bpy.data.collections[c].all_objects if o.type == 'MESH']
def write(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.obj_export(filepath=RAW + name + '.obj', export_selected_objects=True, forward_axis='NEGATIVE_Z', up_axis='Y', export_materials=True,
                          apply_modifiers=True, export_triangulated_mesh=True, export_uv=True, export_normals=True, path_mode='RELATIVE')
    print(name, len(objs), sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons))
show('MB_LOD0')
write(meshes('MB_LOD0_Front'), 'iett_metrobus_front_lod0')
write(meshes('MB_LOD0_Rear'), 'iett_metrobus_rear_lod0')
write(meshes('MB_LOD0_Bellows'), 'iett_metrobus_bellows_lod0')
for side in ('left', 'right'):
    o = bpy.data.objects['Wheel_0_' + side]; keep = tuple(o.location)
    o.location = (0, 0, 0); bpy.context.view_layer.update()
    write([o], 'iett_metrobus_wheel_%s_lod0' % side)
    o.location = keep
show('MB_LOD1')
for s in ('Front', 'Rear', 'Bellows'): write(meshes('MB_LOD1_' + s), 'iett_metrobus_%s_lod1' % s.lower())
show('MB_LOD2')
for s in ('Front', 'Rear'): write(meshes('MB_LOD2_' + s), 'iett_metrobus_%s_lod2' % s.lower())
show('MB_LOD0')
print('EXPORT DONE')
