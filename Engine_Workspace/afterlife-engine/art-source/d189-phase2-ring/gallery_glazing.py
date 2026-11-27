"""Low-iron display lights set into the existing wall pockets. All lengths in metres."""
from math import ceil

WEST_PLANTS = ((1.0, 2.5), (23.5, 25.6), (30.0, 31.4), (35.0, 36.4), (41.0, 42.6))
EAST_PLANTS = ((5.5, 7.2), (23.1, 24.7), (28.2, 29.7), (33.2, 34.7), (38.2, 39.7), (43.1, 44.8))
FRONT_PLANT_EXTENT = (6.60, 10.1)
REAR_PLANT_OPENINGS = ((-10.9, -7.8), (5.2, 8.7))


def existing_bay_panes():
    """Full node name and opposite world-space corners of each ten-millimetre pane."""
    for label, side, apertures in (('W', -1, WEST_PLANTS), ('E', 1, EAST_PLANTS)):
        front, back = sorted((side*17.606, side*17.616))
        for i, (lo, hi) in enumerate(apertures):
            yield (f'P2R_VIP_{label}_PLANTER_{i}_FRONT_GLASS',
                   (front, lo+.015, .351), (back, hi-.015, 2.354))
    for label, side in (('WEST', -1), ('EAST', 1)):
        lo, hi = sorted(side*v for v in FRONT_PLANT_EXTENT)
        # The old bronze jambs project to -3.29 and conceal each lateral edge.
        yield (f'P2R_VIP_F_PLANT_{label}_FRONT_GLASS',
               (lo+.015, -3.307, .906), (hi-.015, -3.297, 2.621))
    for i, (lo, hi) in enumerate(REAR_PLANT_OPENINGS):
        yield (f'P2R_VIP_R_PLANT_{i}_FRONT_GLASS',
               (lo+.028, 47.580, .804), (hi-.028, 47.590, 2.237))


def _display_materials(source):
    """Use the existing front coverage; only the ground edge has a longer optical path."""
    def finish(name, color, roughness, alpha, coat):
        mat = source.copy()
        mat.name = name
        node = mat.node_tree.nodes.get('Principled BSDF')
        node.inputs['Base Color'].default_value = (*color, 1)
        node.inputs['Roughness'].default_value = roughness
        node.inputs['Alpha'].default_value = alpha
        node.inputs['IOR'].default_value = 1.52
        node.inputs['Coat Weight'].default_value = coat
        node.inputs['Coat Roughness'].default_value = .045
        mat.diffuse_color = (*color, alpha)
        return mat
    face = finish('VIP plant opening | low-iron optical face', (.56,.72,.70), .032, .115, .42)
    edge = finish('VIP plant opening | ground polished arris', (.28,.54,.48), .075, .74, .32)
    rubber = finish('VIP plant opening | EPDM edge setting', (.018,.022,.021), .72, 1., 0.)
    rubber.surface_render_method = 'DITHERED'
    return face, edge, rubber


def _bevelled_boxes(mesh, boxes):
    """Build each individual closed extrusion before combining its disconnected shells."""
    import bmesh
    # A box record is (low, high, edge radius, broad-face index, edge index,
    # depth axis). The flat broad faces retain the original optical material.
    combined = bmesh.new()
    for lo, hi, radius, face_slot, edge_slot, depth_axis in boxes:
        verts = bmesh.ops.create_cube(combined, size=1.)['verts']
        for v in verts:
            for axis in range(3):
                v.co[axis] = (lo[axis]+hi[axis])*.5 + v.co[axis]*(hi[axis]-lo[axis])
        combined.normal_update()
        original_faces = {f for v in verts for f in v.link_faces}
        for f in original_faces:
            f.material_index = face_slot if abs(f.normal[depth_axis])>.99999 else edge_slot
        edges = {e for v in verts for e in v.link_edges}
        bmesh.ops.bevel(combined, geom=list(edges), offset=radius, segments=3,
                        affect='EDGES', material=edge_slot, clamp_overlap=True)
    combined.to_mesh(mesh)
    combined.free()
    mesh.update()
    uv = mesh.uv_layers.active or mesh.uv_layers.new(name='UVMap')
    for polygon in mesh.polygons:
        # Dominant-plane metric UVs keep all rounded facets finite for glTF tangents.
        normal = polygon.normal
        drop = max(range(3), key=lambda i: abs(normal[i]))
        u, v = [i for i in range(3) if i != drop]
        sign = -1 if normal[drop]<0 else 1
        for i in polygon.loop_indices:
            co = mesh.vertices[mesh.loops[i].vertex_index].co
            uv.data[i].uv = (sign*co[u]*.5, co[v]*.5)


def append_existing_bay_panes(make_box):
    """Keep each original collider box, with genuine open service joints between lights."""
    result = []
    finishes = None
    for name, low, high in existing_bay_panes():
        # Side bays are in X planes, the front and rear bays are in Y planes.
        depth = 0 if name.startswith(('P2R_VIP_W_', 'P2R_VIP_E_')) else 1
        along = 1-depth
        inward = -1 if name.startswith(('P2R_VIP_W_', 'P2R_VIP_F_')) else 1
        front = high[depth] if inward<0 else low[depth]
        left, right = low[along], high[along]
        bottom, top = low[2], high[2]
        original = make_box(name, low, high, 'vitrine_glass', solid=True)
        if finishes is None:
            finishes = _display_materials(original.data.materials[0])
        face, edge, rubber = finishes
        original.data.materials[0] = face
        original.data.materials.append(edge)

        def bounds(u0,u1,d0,d1,h0,h1):
            lo, hi = list(low), list(high)
            lo[along], hi[along] = u0, u1
            lo[depth], hi[depth] = sorted((front+inward*d0, front+inward*d1))
            lo[2], hi[2] = h0, h1
            return lo, hi

        # Size each removable glass lite to fit through the existing wall opening.
        count = max(2, ceil((right-left)/1.32))
        pitch = (right-left)/count
        panes, fittings = [], []
        for i in range(count):
            a = left+i*pitch+(.002 if i else 0.)
            b = left+(i+1)*pitch-(.002 if i<count-1 else 0.)
            panes.append((*bounds(a,b,0,.010,bottom,top), .0014, 0, 1, depth))
            if not i:
                continue
            joint = left+i*pitch
            fittings.append((*bounds(joint-.0014,joint+.0014,.0107,.0157,bottom+.006,top-.006),
                             .00055, 1, 1, depth))
            for z0,z1 in ((bottom+.003,bottom+.043),(top-.043,top-.003)):
                # Compressible pads seat between each short bronze keeper and the pane.
                fittings.append((*bounds(joint-.027,joint+.027,-.0032,-.00025,z0,z1),
                                 .0009, 1, 1, depth))
                fittings.append((*bounds(joint-.025,joint+.025,-.0105,-.0032,z0+.0015,z1-.0015),
                                 .0015, 0, 0, depth))
        _bevelled_boxes(original.data, panes)
        keepers = make_box(name.removesuffix('_FRONT_GLASS')+'_GLASS_KEEPERS', low, high, 'copper', solid=False)
        keepers.data.materials.append(rubber)
        _bevelled_boxes(keepers.data, fittings)
        result.append(original)
    return result


def glazing_finishes(material):
    face = material('VIP botanical low iron glass', (.62, .75, .72), .085)
    shader = face.node_tree.nodes.get('Principled BSDF')
    shader.inputs['IOR'].default_value = 1.50
    shader.inputs['Alpha'].default_value = .062
    face.diffuse_color = (.62, .75, .72, .062)
    face.surface_render_method = 'BLENDED'
    face.use_backface_culling = True
    edge = material('VIP cut bottle green lamination', (.074, .218, .170), .207, .37)
    gasket = material('VIP charcoal glazing gaskets', (.017, .022, .022), .63)
    return {'botanical_glass': face, 'botanical_edge': edge, 'gasket': gasket}


def enclose_bay(name, lo, hi, front, inward, bottom, top, depth, transverse, parts, block):
    """A single collision mesh contains the front leaves, head and two returns."""
    def point(u, setback, z):
        cross = front + inward * setback
        return (u, cross, z) if transverse else (cross, u, z)

    def bar(u0, u1, d0, d1, z0, z1):
        a, b = point(u0, d0, z0), point(u1, d1, z1)
        return tuple(map(min, zip(a, b))), tuple(map(max, zip(a, b)))

    left, right = lo + .024, hi - .024
    ply = .010
    count = ceil((right-left)/1.36)
    pitch = (right-left)/count
    glass, edges, rubber, trims = [], [], [], []
    for i in range(count):
        a = left + pitch*i + (.002 if i else 0.)
        b = left + pitch*(i+1) - (.002 if i+1<count else 0.)
        glass.append(bar(a,b,0,ply,bottom,top))
        for end in (a,b):
            edges.append(bar(end-.0015,end+.0015,.001,ply-.001,bottom+.019,top-.019))
        if i:
            # Narrow structural silicone behind two independently polished edges.
            rubber.append(bar(a-.0042,a-.0002,ply+.001,ply+.008,bottom+.006,top-.006))
    glass.extend([
        bar(left,left+ply,ply,depth,bottom,top),
        bar(right-ply,right,ply,depth,bottom,top),
        bar(left,right,0,depth,top,top+ply),
    ])
    parts(name+'_BOTANICAL_GLAZING',glass,'botanical_glass',solid=True)
    for h in (bottom,top-.014):
        rubber.append(bar(left-.009,right+.009,-.008,.024,h-.002,h+.018))
        trims.append(bar(left-.012,right+.012,-.012,-.007,h,h+.011))
    for u in (left,right):
        rubber.append(bar(u-.009,u+.009,.011,.031,bottom+.017,top-.016))
        edges.append(bar(u-.002,u+.002,ply,depth,top-.004,top+.004))
    parts(name+'_LAMINATE',edges,'botanical_edge')
    parts(name+'_WEATHERSEALS',rubber,'gasket')
    parts(name+'_GLASS_SHOES',trims,'copper')
    # Satin brass pull bridges two round-edged clamp blocks. The reveal behind
    # the handle gives a readable glass plane even under near-frontal lighting.
    pull = left+pitch-.060
    height = bottom+(top-bottom)*.44
    for k,h in enumerate((height-.046,height+.046)):
        block(name+'_PULL_MOUNT_'+str(k),*bar(pull-.014,pull+.014,-.044,.010,h-.014,h+.014),
              'copper',bevel=.004)
    block(name+'_PULL',*bar(pull-.009,pull+.009,-.053,-.036,height-.065,height+.065),
          'copper',bevel=.006)
    # Two dark pivots and their bright inset pin heads at the service leaf.
    for k,h in enumerate((bottom+.12,top-.12)):
        block(name+'_PIVOT_'+str(k),*bar(left-.009,left+.039,-.016,.028,h-.032,h+.032),
              'gun',bevel=.005)
        block(name+'_PIVOT_PIN_'+str(k),*bar(left+.005,left+.024,-.019,-.016,h-.004,h+.004),
              'copper',bevel=.001)


def fit_display_returns(block):
    """Dress the sides and underside of each existing glazed aperture in stone."""
    for full, low, high in existing_bay_panes():
        name=full.removeprefix('P2R_VIP_').removesuffix('_FRONT_GLASS')
        side=name[0]
        cross_axis=0 if side in 'WE' else 1
        along_axis=1-cross_axis
        direction=1 if side in 'WF' else -1
        glass=(low[cross_axis]+high[cross_axis])*.5
        opening_inset=.015 if side in 'WEF' else .028
        left=low[along_axis]-opening_inset
        right=high[along_axis]+opening_inset
        # Fold around the frame but leave the existing brass, glass edges and
        # service light visible from both ends of the corridor.
        gap=.050 if side=='R' else .036
        def lining(suffix,a,b,projection,z0,z1,solid=False):
            p0=[0.,0.,z0];p1=[0.,0.,z1]
            p0[along_axis]=a;p1[along_axis]=b
            p0[cross_axis]=glass-direction*.10
            p1[cross_axis]=glass+direction*projection
            block(name+suffix,tuple(map(min,zip(p0,p1))),tuple(map(max,zip(p0,p1))),
                  'ring_limestone',solid=solid,bevel=.003)
        head={'F':2.734,'R':2.405}.get(side,2.466)
        lining('_STONE_LEFT_RETURN',left-gap-.145,left-gap,.177,.018,2.967,True)
        lining('_STONE_RIGHT_RETURN',right+gap,right+gap+.118,.136,.018,2.967,True)
        lining('_STONE_SOFFIT',left-gap+.001,right+gap-.001,.157,head,2.967)
