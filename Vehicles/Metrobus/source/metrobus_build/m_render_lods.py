for lod, nm in (('MB_LOD0', 'lod0'), ('MB_LOD1', 'lod1'), ('MB_LOD2', 'lod2')):
    show(lod)
    rshot('lodcmp_' + nm, (13, 13, 5), (.5, -.5, 1.3), lens=34, ang=.35)
    rshot('lodcmp_far_' + nm, (38, 40, 16), (.5, -.5, 1.3), lens=34, ang=.35, res=(800, 450))
show('MB_LOD0'); pv.rotation_euler = (0, 0, 0)
b = bpy.data.objects['MB_F_Body']
b['hinge_y_m'] = HINGE_Y; b['axles_y_m'] = [AXLE_A, AXLE_B, AXLE_C]; b['wheel_x_m'] = XC; b['rolling_radius_m'] = ROLL_R; b['inner_dual_x_m'] = XDUAL
b['length_m'] = NOSE_Y - TAIL_Y; b['width_m'] = 2.55
bpy.context.view_layer.update()
