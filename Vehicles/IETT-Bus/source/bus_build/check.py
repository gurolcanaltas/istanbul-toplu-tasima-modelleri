exec(open(LIB).read())
# Winding audit: closed islands must have positive signed volume. Open panels: report normal direction summary.
res = {}
for o in bpy.context.scene.objects:
    if o.type != 'MESH' or not o.name.startswith(('Bus_', 'Wheel_')): continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    seen = set(); bad = closed = opened = 0; ex = []
    for fc in bm.faces:
        if fc.index in seen: continue
        st = [fc]; isl = []
        seen.add(fc.index)
        while st:
            g = st.pop(); isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index); st.append(h)
        edges = {e for g in isl for e in g.edges}
        if all(len(e.link_faces) == 2 for e in edges):
            closed += 1
            vol = 0.0
            for g in isl:
                ls = [l.vert.co for l in g.loops]
                for i in range(1, len(ls) - 1):
                    vol += ls[0].dot(ls[i].cross(ls[i + 1]))
            if vol < 0:
                bad += 1
                c = isl[0].calc_center_median(); ex.append((round(c.x, 2), round(c.y, 2), round(c.z, 2), round(vol, 4)))
        else:
            opened += 1
    res[o.name] = (closed, bad, opened, ex[:6])
    bm.free()
for k, v in res.items(): print(k, 'closed', v[0], 'inverted', v[1], 'open', v[2], v[3])
