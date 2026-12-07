exec(open(LIB).read())
s = bpy.context.scene
RS = coll('Render_Setup')
# ground
if 'Render_Ground' not in bpy.data.objects:
    get_mat('Render_Ground_Mat', color=srgb('8A8C8E'), rough=.85, metal=0.0)
    g = new_obj('Render_Ground', [(-120,-120,0),(120,-120,0),(120,120,0),(-120,120,0)], [(0,1,2,3)], 'Render_Ground_Mat', 'Render_Setup')
# world: city HDRI for lighting/reflections, neutral grey for what the camera sees directly
w = s.world
nt = w.node_tree
if not any(n.type == 'LIGHT_PATH' for n in nt.nodes):
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD')
    env = next(n for n in nt.nodes if n.type == 'TEX_ENVIRONMENT')
    bg.inputs['Strength'].default_value = 1.8
    lp = nt.nodes.new('ShaderNodeLightPath')
    bg2 = nt.nodes.new('ShaderNodeBackground')
    bg2.inputs['Color'].default_value = (.82, .84, .86, 1)
    bg2.inputs['Strength'].default_value = 1.0
    mx = nt.nodes.new('ShaderNodeMixShader')
    for l in list(out.inputs['Surface'].links): nt.links.remove(l)
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
    nt.links.new(bg.outputs[0], mx.inputs[1])
    nt.links.new(bg2.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
# lights
for n in ('Bölge', 'Bölge.001'):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
sun = bpy.data.objects.get('Render_Sun')
if not sun:
    ld = bpy.data.lights.new('Render_Sun', 'SUN')
    sun = bpy.data.objects.new('Render_Sun', ld); RS.objects.link(sun)
sun.data.energy = 2.6; sun.data.angle = math.radians(4)
sun.rotation_euler = (math.radians(50), 0, math.radians(20))
cam = bpy.data.objects.get('Render_Camera') or bpy.data.objects.get('Kamera')
cam.data.lens = 50; cam.data.sensor_width = 36
cam.data.clip_start = .1; cam.data.clip_end = 2000
cam.name = 'Render_Camera'
if RS not in cam.users_collection:
    for c in list(cam.users_collection):
        c.objects.unlink(cam)
    RS.objects.link(cam)
for b in [n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND']:
    if b.inputs['Color'].is_linked:
        b.inputs['Strength'].default_value = 1.4
    else:
        b.inputs['Color'].default_value = (.70, .71, .72, 1); b.inputs['Strength'].default_value = 1.0
set_principled(bpy.data.materials['Render_Ground_Mat'], color=srgb('9C9D9E'), rough=.9)
s.camera = cam
s.render.engine = 'BLENDER_EEVEE'
s.eevee.taa_render_samples = 96
s.render.resolution_x, s.render.resolution_y = 1600, 900
s.render.resolution_percentage = 100
s.view_settings.view_transform = 'Standard'
s.view_settings.look = 'None'
s.view_settings.exposure = 0.0
s.render.image_settings.file_format = 'PNG'
try:
    s.eevee.use_raytracing = True
except Exception as e:
    print('rt', e)
s.eevee.use_shadows = True
s.frame_set(1)

def shot(name, loc, tgt, lens=50, res=(1600, 900), sun_side=35):
    # key light rotated with the camera so the visible side is lit
    az = math.atan2(loc[1] - tgt[1], loc[0] - tgt[0]) - math.pi / 2 + math.radians(sun_side)
    sun.rotation_euler = (math.radians(50), 0, az)
    cam.data.type = 'PERSP'
    cam.data.lens = lens
    cam.location = loc
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    s.render.resolution_x, s.render.resolution_y = res
    s.render.filepath = W + '/renders/' + name + '.png'
    bpy.ops.render.render(write_still=True)
    return s.render.filepath
