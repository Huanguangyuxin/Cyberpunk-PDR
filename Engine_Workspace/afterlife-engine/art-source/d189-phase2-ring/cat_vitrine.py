"""Three laminated front lights with two side returns and a lid. Dimensions in metres."""

import math


def vitrine_finishes(material):
    glass = material('VIP low-iron laminated display glass', (.54, .68, .67), .075)
    shader = glass.node_tree.nodes.get('Principled BSDF')
    shader.inputs['IOR'].default_value = 1.51
    # The projection also blends in the forward pass. A low-coverage surface
    # lets the optical layers behind it contribute directly to the final image.
    shader.inputs['Alpha'].default_value = .095
    glass.diffuse_color = (.54, .68, .67, .095)
    glass.surface_render_method = 'BLENDED'
    glass.use_backface_culling = True
    edge = material('VIP polished laminated glass edge', (.15, .29, .255), .17, .23)
    etch = material('VIP display glass ceramic frit', (.28, .38, .345), .53)
    return {'vitrine_glass': glass, 'vitrine_edge': edge, 'vitrine_frit': etch}


def flat_bar(group, x0, y0, z0, x1, y1, z1):
    """Add a closed flat-shaded profile to the material's combined hardware mesh."""
    corners = [(x0,y0,z0), (x1,y0,z0), (x1,y1,z0), (x0,y1,z0),
               (x0,y0,z1), (x1,y0,z1), (x1,y1,z1), (x0,y1,z1)]
    first = len(group.vertices)
    group.vertices.extend(corners)
    for face, axes in [((0,3,2,1),(0,1)), ((4,5,6,7),(0,1)),
                       ((0,1,5,4),(0,2)), ((3,7,6,2),(0,2)),
                       ((0,4,7,3),(1,2)), ((1,2,6,5),(1,2))]:
        group.face(tuple(first + i for i in face),
                   [(corners[i][axes[0]], corners[i][axes[1]]) for i in face], False)


def add_vitrine(mesh, board, width, depth, ceiling):
    half = width + .14
    front = depth - 1.75
    rear = depth            # Both returns terminate in the existing solid room wall.
    foot = .012             # Glass shoes sink into the dark plinth down to floor level.
    top = ceiling - .112
    ply = .012
    seam = .003
    front_divisions = (-half, -half / 3., half / 3., half)
    for i, (left, right) in enumerate(zip(front_divisions, front_divisions[1:])):
        board('CAT_VITRINE_FRONT_' + str(i + 1),
              left + (seam * .5 if i else 0.), front, foot,
              right - (seam * .5 if i < 2 else 0.), front + ply, top,
              'vitrine_glass', solid=True)
    for name, left in (('L', -half), ('R', half - ply)):
        board('CAT_VITRINE_RETURN_' + name, left, front + ply, foot,
              left + ply, rear, top, 'vitrine_glass', solid=True)
    board('CAT_VITRINE_LID', -half, front, top, half, rear, top + ply,
          'vitrine_glass', solid=True)

    frame = mesh('CAT_VITRINE_CHANNELS', 'black_bronze')
    brass = mesh('CAT_VITRINE_BEAD', 'champagne')
    edge = mesh('CAT_VITRINE_POLISHED_EDGES', 'vitrine_edge')
    frit = mesh('CAT_VITRINE_FRIT', 'vitrine_frit')
    # Black U-channels receive the sill and disappear into the back wall.
    for height, gauge in ((.31, .041), (top-.007, .033)):
        flat_bar(frame, -half-.018, front-.014, height,
                 half+.018, front+.038, height+gauge)
        for sign in (-1, 1):
            x = sign * (half-.006)
            flat_bar(frame, x-.020, front+.038, height, x+.020, rear, height+gauge)
        flat_bar(brass, -half-.013, front-.016, height+.006,
                 half+.013, front-.013, height+.010)

    # Narrow mitred edge and dark compression fittings make the thickness
    # legible in glancing views; the centre of every light remains clear.
    for sign in (-1, 1):
        x = sign * (half-.004)
        flat_bar(edge, x-.0032, front-.001, .350, x+.0032, front+ply+.001, top-.008)
        for height in (.45, top-.156):
            flat_bar(frame, x-.024, front-.013, height,
                     x+.024, front+.064, height+.073)
            flat_bar(brass, x-.014, front-.015, height+.031,
                     x+.014, front-.012, height+.036)
        for height in (.938, top-.262):
            # Graduated ceramic dots at the outer sides mark the clear plane.
            for j in range(7):
                cx = sign * (half - .09 - .021*j)
                radius = .0035 - .00033*j
                disc = []
                for k in range(10):
                    angle = math.tau*k/10
                    disc.append((cx+radius*math.cos(angle), front-.0009,
                                 height+radius*math.sin(angle)))
                first = len(frit.vertices)
                frit.vertices.extend(disc)
                frit.face(tuple(first+k for k in range(10)),
                          [(p[0],p[2]) for p in disc], False)

    # The very fine exposed laminate at each butt joint catches a different
    # highlight from the adjacent panes and leaves the view of the cats clear.
    for x in front_divisions[1:-1]:
        flat_bar(edge, x-.0013, front+.001, .35,
                 x+.0013, front+ply-.001, top-.008)
