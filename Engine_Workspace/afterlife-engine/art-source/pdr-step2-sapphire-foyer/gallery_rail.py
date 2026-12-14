"""Bronze gallery joinery. All profiles are metres relative to deck level."""

import math


def octagon(radius, cut):
    flat = radius - cut
    return [(-flat, -radius), (flat, -radius), (radius, -flat), (radius, flat),
            (flat, radius), (-flat, radius), (-radius, flat), (-radius, -flat)]


def build_run(builder, deck, fixed, stations, *, longitudinal=False):
    mesh = builder.bm
    glass = 'mesh_glass_side' if longitudinal else 'mesh_glass'

    def vertex(distance, height, offset):
        if longitudinal:
            return mesh.verts.new((fixed + offset, distance, deck + height))
        return mesh.verts.new((distance, -fixed - offset, deck + height))

    def loft(rings, finish, caps=None, smooth_sides=()):
        for lower, upper in zip(rings, rings[1:]):
            for index in range(len(lower)):
                face = mesh.faces.new((lower[index-1], lower[index], upper[index], upper[index-1]))
                face.material_index = builder._slot(finish)
                face.smooth = index in smooth_sides
        for ring in (rings[0], rings[-1]):
            face = mesh.faces.new(ring)
            face.material_index = builder._slot(caps or finish)

    def post_section(center, sections, finish):
        rings = [[vertex(center + along, height, depth)
                  for along, depth in octagon(radius, corner)]
                 for height, radius, corner in sections]
        loft(rings, finish)

    def rail(start, end, section, finish, smooth_sides=()):
        loft([[vertex(distance, height, depth) for depth, height in section]
              for distance in (start, end)], finish, smooth_sides=smooth_sides)

    def plate(center, height, depths, profile, finish):
        loft([[vertex(center + along, height + rise, depth) for along, rise in profile]
              for depth in depths], finish)

    def clamp(anchor, direction, height):
        for side in (-1, 1):
            cheek = [(0, -.048), (.105, -.036), (.115, -.026),
                     (.115, .026), (.105, .036), (0, .048)]
            cheek = [(direction * along, rise) for along, rise in cheek]
            plate(anchor, height, (side*.009, side*.013), cheek, 'dark_steel')
            plate(anchor, height, (side*.013, side*.029), cheek, 'antique_bronze')
            bolt = anchor + direction*.071
            angles = [math.tau * index / 16 for index in range(16)]
            rings = [[vertex(bolt + radius*math.cos(angle), height + radius*math.sin(angle),
                             side*depth) for angle in angles]
                     for depth, radius in ((.029, .016), (.035, .016), (.037, .013))]
            loft(rings, 'bronze')

    def panel(start, end):
        outline = [(start, .148), (end, .148), (end, 1.020), (start, 1.020)]
        rings = [[vertex(distance, height, offset) for distance, height in outline]
                 for offset in (-.009, .009)]
        loft(rings, glass)

    for index, center in enumerate(stations):
        if longitudinal and index == 0:
            continue
        post_section(center, [(0, .1275, .028), (.082, .1275, .028),
                              (.095, .117, .025)], 'dark_steel')
        post_section(center, [(.095, .117, .025), (.140, .117, .025),
                              (.165, .094, .022), (.172, .094, .022)], 'bronze')
        post_section(center, [(.172, .090, .022), (1.043, .090, .022)], 'antique_bronze')
        post_section(center, [(1.043, .095, .022), (1.055, .11, .025),
                              (1.074, .11, .025)], 'bronze')
        post_section(center, [(1.074, .11, .025), (1.081, .116, .028),
                              (1.131, .116, .028), (1.145, .106, .026),
                              (1.151, .084, .022)], 'antique_bronze')
        for side in (-1, 1):
            if not longitudinal and fixed == -22.57 and index in (0, len(stations)-1) and side == -1:
                # Leave a bare face for the perpendicular return and its clamps.
                continue
            recess = [(-.025, -.427), (.025, -.427), (.025, .427), (-.025, .427)]
            plate(center, .608, (side*.090, side*.093), recess, 'dark_steel')
            for sign in (-1, 1):
                for rib in (.032, .043, .054, .065):
                    section = [(sign*rib + delta, side*depth) for delta, depth in
                               ((-.004, .090), (-.002, .095), (.002, .095), (.004, .090))]
                    loft([[vertex(center + along, height, depth) for along, depth in section]
                          for height in (.172, 1.043)], 'bronze')
            lens = []
            for sign in (-1, 1):
                for step in range(9):
                    angle = math.pi * step / 8
                    lens.append((sign*.009*math.cos(angle), sign*(.107 + .009*math.sin(angle))))
            plate(center, .849, (side*.093, side*.096), lens, 'bridge_diffuser')

    for left, right in zip(stations, stations[1:]):
        rail(left+.1275, right-.1275, [(-.078, .002), (.078, .002), (.078, .108),
             (.069, .118), (-.069, .118), (-.078, .108)], 'dark_steel')
        rail(left+.117, right-.117, [(-.058, .118), (.058, .118), (.058, .132),
             (.05, .137), (-.05, .137), (-.058, .132)], 'bronze')
        rail(left+.110, right-.110, [(-.05, 1.030), (.05, 1.030), (.05, 1.074),
             (-.05, 1.074)], 'dark_steel')
        for side in (-1, 1):
            rail(left+.110, right-.110, [(side*depth, height) for depth, height in
                 ((.050, 1.037), (.053, 1.037), (.053, 1.051), (.050, 1.051))],
                 'bridge_diffuser')
        crown = [(.081*math.cos(math.pi*step/20), 1.099+.041*math.sin(math.pi*step/20))
                 for step in range(21)]
        crown.extend([(-.08, 1.092), (-.074, 1.086), (.074, 1.086), (.08, 1.092)])
        rail(left+.116, right-.116, crown, 'antique_bronze', range(1, 21))
        rail(left+.116, right-.116, [(-.071, 1.074), (.071, 1.074), (.075, 1.080),
             (.074, 1.086), (-.074, 1.086), (-.075, 1.080)], 'bronze')
        panel(left+.113, right-.113)
        for anchor, direction in ((left+.090, 1), (right-.090, -1)):
            for height in (.290, .886):
                clamp(anchor, direction, height)
