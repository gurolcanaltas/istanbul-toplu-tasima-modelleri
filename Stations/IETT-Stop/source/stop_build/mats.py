# Materials. exec after lib.py. Everything survives OBJ/MTL: base colour, roughness, metal, emission, alpha.
ATLAS_PATH = os.path.dirname(bpy.data.filepath) + '/textures/iett_stop_atlas.png'
PLATE_PATH = os.path.dirname(bpy.data.filepath) + '/textures/iett_stop_nameplate_default.png'
def _img(path):
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = 'sRGB'
    im.alpha_mode = 'STRAIGHT'
    return im
def get_mat(name, image=None, base=(1,1,1), metal=0.0, rough=.5, alpha_tex=False, emit=False, blend=False, double=False):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (500, 0)
    p = nt.nodes.new('ShaderNodeBsdfPrincipled'); p.location = (150, 0)
    nt.links.new(p.outputs[0], out.inputs['Surface'])
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough
    p.inputs['Base Color'].default_value = tuple(base) + (1,)
    if image:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = _img(image); t.location = (-300, 0)
        if not emit:
            nt.links.new(t.outputs['Color'], p.inputs['Base Color'])
        else:
            nt.links.new(t.outputs['Color'], p.inputs['Emission Color'])
            p.inputs['Emission Strength'].default_value = 1.0
        if alpha_tex:
            nt.links.new(t.outputs['Alpha'], p.inputs['Alpha'])
    if blend:
        m.surface_render_method = 'BLENDED'
        m.use_transparency_overlap = False
        m.show_transparent_back = False
        m.use_backface_culling = False
    m.diffuse_color = tuple(base) + (1,)
    return m
get_mat('Stop_Steel', ATLAS_PATH, metal=1.0, rough=.30)
get_mat('Stop_Matte', ATLAS_PATH, metal=0.0, rough=.62)
get_mat('Stop_Glass', ATLAS_PATH, metal=0.0, rough=.06, alpha_tex=True, blend=True)
get_mat('Stop_Roof', ATLAS_PATH, metal=0.0, rough=.38, alpha_tex=True, blend=True)
get_mat('Stop_Lit', ATLAS_PATH, base=(.02,.02,.02), metal=0.0, rough=.25, emit=True)
get_mat('Stop_NamePlate', PLATE_PATH, metal=0.0, rough=.65)
get_mat('Stop_LOD1_Opaque', ATLAS_PATH, metal=0.0, rough=.55)
get_mat('Stop_LOD1_Trans', ATLAS_PATH, metal=0.0, rough=.3, alpha_tex=True, blend=True)
