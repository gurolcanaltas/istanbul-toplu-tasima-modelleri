# Render_Setup collection: road-grey ground, sun, camera, EEVEE settings, procedural world (reflections; camera sees plain grey-blue).
import bpy, math, os
s = bpy.context.scene
RS = bpy.data.collections.get('Render_Setup')
if RS is None:
    RS = bpy.data.collections.new('Render_Setup'); s.collection.children.link(RS)
for o in list(RS.objects):
    bpy.data.objects.remove(o, do_unlink=True)
mg = bpy.data.materials.get('Render_Ground_Mat') or bpy.data.materials.new('Render_Ground_Mat')
mg.use_nodes = True
pg = next(n for n in mg.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
pg.inputs['Base Color'].default_value = (.115, .118, .122, 1); pg.inputs['Roughness'].default_value = .92
me = bpy.data.meshes.new('Render_Ground')
me.from_pydata([(-120,-120,-.002),(120,-120,-.002),(120,120,-.002),(-120,120,-.002)], [], [(0,1,2,3)])
me.materials.append(mg)
g = bpy.data.objects.new('Render_Ground', me); RS.objects.link(g)
ld = bpy.data.lights.new('Render_Sun', 'SUN'); ld.energy = 3.4; ld.angle = math.radians(3)
sun = bpy.data.objects.new('Render_Sun', ld); RS.objects.link(sun)
sun.rotation_euler = (math.radians(52), 0, math.radians(-30))
cd = bpy.data.cameras.new('Render_Camera'); cd.lens = 40; cd.sensor_width = 36; cd.clip_start = .25; cd.clip_end = 400
cam = bpy.data.objects.new('Render_Camera', cd); RS.objects.link(cam); s.camera = cam
w = s.world or bpy.data.worlds.new('World'); s.world = w
w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputWorld')
b1 = nt.nodes.new('ShaderNodeBackground'); b2 = nt.nodes.new('ShaderNodeBackground')
b2.inputs['Color'].default_value = (.74, .78, .82, 1); b2.inputs['Strength'].default_value = 1.0
lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader')
# Procedural city-like environment for reflections: bright sky, dark building band near the horizon, grey ground.
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(tc.outputs['Generated'], sep.inputs[0])
ramp = nt.nodes.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
cr.elements[0].position = .36; cr.elements[0].color = (.20, .20, .21, 1)
cr.elements[1].position = .92; cr.elements[1].color = (1.0, 1.1, 1.3, 1)
for pos, col in ((.495, (.30, .30, .31, 1)), (.53, (.52, .50, .48, 1)), (.60, (.72, .78, .86, 1))):
    el = cr.elements.new(pos); el.color = col
mapr = nt.nodes.new('ShaderNodeMapRange')
mapr.inputs['From Min'].default_value = -1; mapr.inputs['From Max'].default_value = 1
nt.links.new(sep.outputs['Z'], mapr.inputs['Value'])
noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 7; noise.inputs['Detail'].default_value = 3
nt.links.new(tc.outputs['Generated'], noise.inputs['Vector'])
mapn = nt.nodes.new('ShaderNodeMapRange')
mapn.inputs['To Min'].default_value = -.04; mapn.inputs['To Max'].default_value = .04
nt.links.new(noise.outputs[0], mapn.inputs['Value'])
add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'
nt.links.new(mapr.outputs[0], add.inputs[0]); nt.links.new(mapn.outputs[0], add.inputs[1])
nt.links.new(add.outputs[0], ramp.inputs['Fac'])
nt.links.new(ramp.outputs['Color'], b1.inputs['Color']); b1.inputs['Strength'].default_value = .62
nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(b1.outputs[0], mx.inputs[1]); nt.links.new(b2.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], out.inputs['Surface'])
s.render.engine = 'BLENDER_EEVEE'
s.eevee.use_raytracing = True
s.eevee.taa_render_samples = 48
s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1600, 1000, 100
s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
s.render.image_settings.file_format = 'PNG'
print('setup ok', s.camera.name)
