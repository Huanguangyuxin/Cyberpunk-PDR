"""D189 stage-side booth: one reusable, metre-scale U-shaped seating module.

Coordinates are the original Hall booth's local Blender frame (Z up, X points at
the aisle).  Everything here is pure geometry: the caller owns materials, mesh
assembly and the GLB export.  The round table and the table lamp are deliberately
NOT part of this module; they live in their own mesh node.
"""
import math

# Existing Hall donor's functional heights, kept unchanged (SCALE_STANDARD.md).
SEAT_Z = .504           # top of the formed cushion
BACK_Z = 1.063          # crown of the continuous backrest
BASE_FOOT_Z = .008      # plinth touches the floor

# Low, thin, smoked-amber fluted glass, seated in a real bronze U channel.
# Trimmed ~3 cm from the first pass: above the 1.063 m backrest crown the
# reference shows only a short (≈10 cm) dark band, not a tall bright rail.
CHANNEL_FLOOR_Z = 1.074
CHANNEL_LIP_Z = 1.086
GLASS_LOW = 1.076
GLASS_HIGH = 1.178
TOP_CAP_LOW = 1.179
TOP_CAP_HIGH = 1.192
POST_LOW = .055
POST_HIGH = 1.192
GLASS_HALF = .006
RIB_PITCH = .024
RIB_AMPLITUDE = .0022
SAMPLE_STEP = .004
SPILL_INNER = -.075      # tucked under the plinth, so no hard inner edge shows
SPILL_WIDTH = .205
SPILL_Z = .0042


def _path_from_shell(shell):
    """Resample the exterior carcass centreline with tangents and inward normals."""
    centres = [((a[0] + b[0]) * .5, (a[1] + b[1]) * .5) for a, b in shell]
    dist = [0.]
    for a, b in zip(centres, centres[1:]):
        dist.append(dist[-1] + math.dist(a, b))
    total = dist[-1]

    def at(s):
        j = min(len(dist) - 2, max(0, int(s / max(total, 1e-6) * (len(dist) - 1))))
        # Linear scan is cheap here (305 stations) and avoids bisect edge cases.
        while j < len(dist) - 2 and dist[j + 1] < s:
            j += 1
        while j > 0 and dist[j] > s:
            j -= 1
        span = max(dist[j + 1] - dist[j], 1e-9)
        t = min(1., max(0., (s - dist[j]) / span))
        return (centres[j][0] + (centres[j + 1][0] - centres[j][0]) * t,
                centres[j][1] + (centres[j + 1][1] - centres[j][1]) * t)

    count = max(2, math.ceil(total / SAMPLE_STEP))
    raw = [(s * total / count, at(s * total / count)) for s in range(count + 1)]
    stations = []
    for i, (s, (x, y)) in enumerate(raw):
        before = raw[max(0, i - 1)][1]
        after = raw[min(len(raw) - 1, i + 1)][1]
        tx, ty = after[0] - before[0], after[1] - before[1]
        length = math.hypot(tx, ty) or 1.
        tx, ty = tx / length, ty / length
        # n points into the U opening for the lower wing, the back and the upper wing.
        stations.append(dict(s=s, x=x, y=y, tx=tx, ty=ty, nx=ty, ny=-tx))
    return stations


def _sweep(stations, profile, emit, mat, uv_scale=2.6, cap=True):
    """Sweep a CCW (u,z) profile along the path. u is measured along the inward normal."""
    vertices, faces, uvs, smooth, materials = [], [], [], [], []
    width = len(profile(0, 0.))
    for st in stations:
        section = profile(st['s'], st)
        assert len(section) == width, 'profile station width must be constant'
        for u, z in section:
            vertices.append((st['x'] + st['nx'] * u, st['y'] + st['ny'] * u, z))
    length = [0.]
    for a, b in zip(stations, stations[1:]):
        length.append(length[-1] + math.dist((a['x'], a['y']), (b['x'], b['y'])))
    perimeter = [0.]
    first = profile(0., stations[0])
    for j in range(width):
        k = (j + 1) % width
        perimeter.append(perimeter[-1] + math.hypot(first[k][0] - first[j][0],
                                                   first[k][1] - first[j][1]))

    def face(indices, coords, soften=True):
        faces.append(indices)
        uvs.append(coords)
        smooth.append(soften)
        materials.append(mat)

    for i in range(1, len(stations)):
        s0, s1 = length[i - 1], length[i]
        for j in range(width):
            k = (j + 1) % width
            face([(i - 1) * width + j, i * width + j, i * width + k, (i - 1) * width + k],
                 [(s0 * uv_scale, perimeter[j] * uv_scale),
                  (s1 * uv_scale, perimeter[j] * uv_scale),
                  (s1 * uv_scale, perimeter[k] * uv_scale),
                  (s0 * uv_scale, perimeter[k] * uv_scale)])
    if cap:
        for r in (0, len(stations) - 1):
            section = profile(stations[r]['s'], stations[r])
            mid_u = sum(p[0] for p in section) / width
            mid_z = sum(p[1] for p in section) / width
            st = stations[r]
            centre = len(vertices)
            vertices.append((st['x'] + st['nx'] * mid_u, st['y'] + st['ny'] * mid_u, mid_z))
            for j in range(width):
                k = (j + 1) % width
                ends = [j, k] if r == 0 else [k, j]
                face([centre] + [r * width + v for v in ends],
                     [(mid_u * uv_scale, mid_z * uv_scale)] +
                     [(section[v][0] * uv_scale, section[v][1] * uv_scale) for v in ends], False)
    emit(vertices, faces, uvs, smooth, materials)


def build_low_screen(shell, emit, box, glass, bronze):
    """Continuous ribbed glass with a thin dark-bronze frame and closed ends."""
    stations = _path_from_shell(shell)
    total = stations[-1]['s']

    def glass_profile(s, st):
        rib = RIB_AMPLITUDE * (.5 + .5 * math.cos(2 * math.pi * s / RIB_PITCH))
        front = GLASS_HALF + rib
        return [(-GLASS_HALF, GLASS_LOW), (front, GLASS_LOW),
                (front, GLASS_HIGH), (-GLASS_HALF, GLASS_HIGH)]

    _sweep(stations, glass_profile, emit, glass, uv_scale=1.)

    # A real U-shaped glazing shoe: floor plate plus two lips. The glass sits in
    # the cavity with 2 mm clearance, so nothing interpenetrates a solid.
    def channel_floor(_s, _st):
        return [(-.019, 1.048), (.019, 1.048), (.019, CHANNEL_FLOOR_Z), (-.019, CHANNEL_FLOOR_Z)]

    def lip(sign):
        def profile(_s, _st):
            u0, u1 = ((-.019, -.009) if sign < 0 else (.009, .019))
            return [(u0, CHANNEL_FLOOR_Z), (u1, CHANNEL_FLOOR_Z),
                    (u1, CHANNEL_LIP_Z), (u0, CHANNEL_LIP_Z)]
        return profile

    _sweep(stations, channel_floor, emit, bronze)
    _sweep(stations, lip(-1), emit, bronze)
    _sweep(stations, lip(1), emit, bronze)

    def top_cap(_s, _st):
        return [(-.013, TOP_CAP_LOW), (.013, TOP_CAP_LOW),
                (.013, TOP_CAP_HIGH), (-.013, TOP_CAP_HIGH)]

    _sweep(stations, top_cap, emit, bronze)

    # Two slim, solid bronze end stiles close the frame and carry the glass ends.
    for st, first in ((stations[0], True), (stations[-1], False)):
        angle = math.atan2(st['ty'], st['tx'])
        cx, cy = st['x'], st['y']
        box(bronze, (cx, cy, (POST_LOW + POST_HIGH) * .5),
            (.078, .056, POST_HIGH - POST_LOW), .014, angle, 4)
        # Rounded die-cast cap over the top of the stile and the glass end.
        box(bronze, (cx, cy, (TOP_CAP_LOW + TOP_CAP_HIGH) * .5),
            (.090, .068, TOP_CAP_HIGH - TOP_CAP_LOW + .008), .012, angle, 4)
    return dict(stations=len(stations), pathLengthM=round(total, 4),
                glassLow=GLASS_LOW, glassHigh=GLASS_HIGH, ribPitch=RIB_PITCH)


def build_outer_ribs(shell, box, bronze):
    """Quiet vertical reeding on the back of the carcass, readable from the reverse view.

    Small solid bars sit 1.5 mm outside the 133 mm shell; they never intersect it.
    """
    stations = _path_from_shell(shell)
    pitch = .026
    count = 0
    last = -1e9
    for st in stations:
        if st['s'] - last < pitch:
            continue
        last = st['s']
        u = -.068
        box(bronze, (st['x'] + st['nx'] * u, st['y'] + st['ny'] * u, .950),
            (.0065, .0065, .128), .0015, math.atan2(st['ty'], st['tx']), 2)
        count += 1
    return dict(reeds=count)


def build_floor_spill(rail, emit, spill):
    """A soft, always-on warm pool on the floor just inside the plinth.

    The first pass emitted a two-vertex ribbon whose alpha increased *away*
    from the plinth, so the far boundary showed a hard bright polygon.  Now the
    ribbon is tucked under the plinth on the inner side, UV u is normalised over
    the whole U path (no texture repeat), and the 2D alpha map fades to zero at
    both width edges and both path ends.  Nothing with a visible edge remains.
    """
    centres = []
    for a, b in rail:
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy) or 1.
        centres.append((b[0], b[1], dx / length, dy / length))
    dist = [0.]
    for a, b in zip(centres, centres[1:]):
        dist.append(dist[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = max(dist[-1], 1e-6)
    vertices, faces, uvs, smooth, materials = [], [], [], [], []
    for (x, y, nx, ny) in centres:
        vertices.append((x + nx * SPILL_INNER, y + ny * SPILL_INNER, SPILL_Z))
        vertices.append((x + nx * SPILL_WIDTH, y + ny * SPILL_WIDTH, SPILL_Z))
    for i in range(1, len(centres)):
        a, b = (i - 1) * 2, i * 2
        faces.append((a, a + 1, b + 1, b))
        u0, u1 = dist[i - 1] / total, dist[i] / total
        uvs.append([(u0, 0), (u0, 1), (u1, 1), (u1, 0)])
        smooth.append(False)
        materials.append(spill)
    emit(vertices, faces, uvs, smooth, materials)
    return dict(stations=len(centres), innerM=SPILL_INNER, widthM=SPILL_WIDTH)
