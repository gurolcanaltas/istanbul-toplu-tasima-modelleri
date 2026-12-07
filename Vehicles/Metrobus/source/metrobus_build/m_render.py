# Verification renders into W/renders_metrobus. arg names picks subset.
exec(open(__import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/mlib.py").read())
exec(open(W + '/../../IETT-Bus/source/bus_build/render_setup.py').read().replace("exec(open(LIB).read())", ""))
exec(open(W + '/metrobus_build/m_view.py').read())
s.eevee.taa_render_samples = 48
_RES = (1600, 900)
pv = bpy.data.objects['MB_Rear_Hinge']
def rshot(name, loc, tgt, lens=50, ang=0.0, sun_side=30, res=_RES):
    pv.rotation_euler = (0, 0, ang); bpy.context.view_layer.update()
    az = math.atan2(loc[1] - tgt[1], loc[0] - tgt[0]) - math.pi / 2 + math.radians(sun_side)
    sun.rotation_euler = (math.radians(50), 0, az)
    cam.data.type = 'PERSP'; cam.data.lens = lens; cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    s.render.resolution_x, s.render.resolution_y = res
    s.render.filepath = W + '/renders_metrobus/' + name + '.png'
    bpy.ops.render.render(write_still=True)
