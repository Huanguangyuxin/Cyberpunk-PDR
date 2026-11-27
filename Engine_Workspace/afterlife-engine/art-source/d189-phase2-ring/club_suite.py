"""Original private lounge, in the right/depth/height frame of each existing suite."""
import math
from suite_mesh import outline, tube, vessel
from suite_furniture import side_chair
from guardian_projection import guardian_pair


def slab(group, x, y, z, rx, ry, height, turn=0):
    bevel=min(.038, height*.28, rx*.09, ry*.09)
    vessel(group,x,y,[(z,rx-bevel,ry-bevel),(z+bevel,rx,ry),
                     (z+height-bevel,rx,ry),(z+height,rx-bevel,ry-bevel)],.23,turn)


def soft_cushion(group, cx, cy, z0, rx, ry, height, *, is_back=False, turn=0., seed=0):
    """High-poly sculpted leather cushion with realistic sitting dimples, corner tuck creases, and crown."""
    nx, ny = 24, 18
    co, si = math.cos(turn), math.sin(turn)
    def wpt(lx, ly, lz):
        return (cx + co*lx - si*ly, cy + si*lx + co*ly, z0 + lz)

    def sq_xy(u, v):
        # Smooth superellipse footprint matching tailored leather upholstery
        a = max(0., abs(u) - .78) / .22
        b = max(0., abs(v) - .78) / .22
        su, sv = u, v
        if a > 0 and b > 0:
            su -= math.copysign(.22 * a * (1. - math.sqrt(max(0., 1. - .5 * b * b))), u)
            sv -= math.copysign(.22 * b * (1. - math.sqrt(max(0., 1. - .5 * a * a))), v)
        return su * rx, sv * ry

    # Sculpt top surface (crown + ergonomic sitting dimple + leather corner tuck creases)
    top_start = len(group.vertices)
    top_pts = []
    top_uvs = []
    for j in range(ny + 1):
        v = 2. * j / ny - 1.
        for i in range(nx + 1):
            u = 2. * i / nx - 1.
            lx, ly = sq_xy(u, v)
            edge = (1. - math.exp(-(1. - abs(u)) / .18)) * (1. - math.exp(-(1. - abs(v)) / .18))
            # Natural sitting indentation off-centre + subtle corner leather gather wrinkles
            dimple = math.exp(-((u - .08 * math.sin(seed + 1.3)) / .52) ** 2 - ((v + .08) / .56) ** 2)
            tuck = 0.0
            for du, dv, w in ((-.72, -.72, .05), (.72, -.72, .05), (-.72, .72, .05), (.72, .72, .05)):
                d2 = (u - du) ** 2 + (v - dv) ** 2
                tuck -= .006 * math.exp(-d2 / .04) * math.sin(math.atan2(v - dv, u - du) * 3.0 + seed)
            # Subtle centre seam crease on tall backs
            crease = -.0045 * math.exp(-((v - .05 * math.sin(u * 2.5 + seed)) / .07) ** 2) * edge
            crown_h = height * (0.14 if is_back else 0.19) * edge
            dep_h = -height * (0.045 if is_back else 0.095) * dimple * edge
            lz = height * 0.86 + crown_h + dep_h + tuck + crease
            if is_back:
                # Ergonomic subtle recline & lumbar fullness on back cushion
                ly += .022 * math.sin(math.pi * (j / ny)) * edge
            group.vertices.append(wpt(lx, ly, lz))
            top_pts.append((lx, ly, lz))
            top_uvs.append((lx / .58 + seed * .19, ly / .58 + .27))
            if i and j:
                b = j * (nx + 1) + i
                ids = (top_start + b - nx - 2, top_start + b - nx - 1, top_start + b, top_start + b - 1)
                uvs = [top_uvs[b - nx - 2], top_uvs[b - nx - 1], top_uvs[b], top_uvs[b - 1]]
                group.face(ids, uvs, True)

    # Perimeter boxing skirts curving down to the plinth with rolled edge & bottom closure
    boundary = (list(range(nx + 1)) +
                [j * (nx + 1) + nx for j in range(1, ny + 1)] +
                [ny * (nx + 1) + i for i in range(nx - 1, -1, -1)] +
                [j * (nx + 1) for j in range(ny - 1, 0, -1)])
    ordered = [top_pts[b] for b in boundary]
    perim = [0.0]
    for k in range(len(ordered)):
        a, b = ordered[k], ordered[(k + 1) % len(ordered)]
        perim.append(perim[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    prev_ids = [top_start + b for b in boundary]
    prev_z = height * 0.86
    for scale_xy, z_frac in ((1.014, .82), (1.022, .68), (1.016, .48), (1.002, .24), (.975, .08), (.930, 0.0)):
        cur_ids = []
        hz = height * z_frac
        for lx, ly, top_z in ordered:
            cur_ids.append(len(group.vertices))
            # Blend subtle leather compression waves on the side boxing
            bulge = scale_xy + .008 * math.sin((lx * 9.0 + ly * 7.0) + seed) * math.sin(math.pi * z_frac)
            group.vertices.append(wpt(lx * bulge, ly * bulge, hz + .22 * (top_z - height * .86) * z_frac))
        for k in range(len(cur_ids)):
            kn = (k + 1) % len(cur_ids)
            u0, u1 = perim[k] / .58, perim[kn] / .58
            v0, v1 = prev_z / .58, hz / .58
            group.face((prev_ids[k], cur_ids[k], cur_ids[kn], prev_ids[kn]),
                       [(u0, v0), (u0, v1), (u1, v1), (u1, v0)], True)
        prev_ids, prev_z = cur_ids, hz

    # Bottom cap
    group.face(tuple(prev_ids[::-1]), [(p[0] / .58, p[1] / .58) for p in ordered[::-1]], False)


def throw_pillow(group, cx, cy, z0, w, h, thickness, yaw, tilt):
    """Tailored plump accent pillow leaning softly against sofa back/arm."""
    nx, ny = 14, 14
    cyaw, syaw = math.cos(yaw), math.sin(yaw)
    ct, st = math.cos(tilt), math.sin(tilt)
    def pt(lx, ly, lz):
        # Tilt back around local X, then rotate by yaw around Z
        ry = ly * ct - lz * st
        rz = ly * st + lz * ct
        return (cx + cyaw * lx - syaw * ry, cy + syaw * lx + cyaw * ry, z0 + rz)

    for side in (1.0, -1.0):
        start = len(group.vertices)
        uvs = []
        for j in range(ny + 1):
            v = 2. * j / ny - 1.
            for i in range(nx + 1):
                u = 2. * i / nx - 1.
                pinch = max(0., 1. - u * u) * max(0., 1. - v * v)
                ly = side * (thickness * 0.5 * (pinch ** 0.58) + .004)
                # Soft corner ears
                lx = u * w * 0.5 * (1.0 + .06 * (u * u * v * v))
                lz = (v + 1.0) * h * 0.5
                group.vertices.append(pt(lx, ly, lz))
                uvs.append(((u + 1.) * .5, (v + 1.) * .5))
                if i and j:
                    b = j * (nx + 1) + i
                    q = (start + b - nx - 2, start + b - nx - 1, start + b, start + b - 1)
                    q_uv = [uvs[b - nx - 2], uvs[b - nx - 1], uvs[b], uvs[b - 1]]
                    group.face(q if side < 0 else q[::-1], q_uv if side < 0 else q_uv[::-1], True)


def furnishing(mesh, board, half, depth, ceiling, index):
    rich = index % 2 == 1
    back = depth-(2.69 if rich else 1.22)
    sofa_x = -min(half*.36, 2.08) if rich else 0.
    length = min(half-.56, 2.08)
    slab(mesh('OTTOMAN_PLINTH','ebony',True),sofa_x,back,.02,length,.49,.26)
    slab(mesh('SKIRT','champagne'),sofa_x,back,.18,length+.016,.494,.029)
    count=max(3,round(2*length/.78))
    width=(2*length-.20)/count
    for k in range(count):
        x=sofa_x+width*(k-(count-1)/2)
        # Sculpted leather seat & back cushions with sitting dimples and tuck wrinkles
        soft_cushion(mesh('SEAT','ink_hide'), x, back-.09, .264, width*.486, .392, .206, is_back=False, seed=k*3+index)
        soft_cushion(mesh('BACK','ink_hide'), x, back+.34, .312, width*.488, .122, .575, is_back=True, seed=k*5+index+11)
        for y, z, rx, ry, height in [
                (back-.09, .264, width*.486, .392, .204),
                (back+.34, .312, width*.488, .118, .572)]:
            rim=outline(x,y,rx-.014,ry-.01,z+height-.02,.24,64)
            tube(mesh('SADDLE_WELT','leather_seam'),rim+[rim[0]],.006,10)
    for sign in (-1,1):
        soft_cushion(mesh('ARM','ink_hide'), sofa_x+sign*(length-.063), back, .272, .102, .488, .338, is_back=False, seed=sign*7+index)
    # Soft accent throw pillows matching the rich reference renders
    accent_mat = 'teal_chair_seat' if rich else 'claret_chair_seat'
    throw_pillow(mesh('SOFA_PILLOWS', accent_mat), sofa_x - length + .34, back + .14, .455, .44, .38, .14, -.42, -.24)
    throw_pillow(mesh('SOFA_PILLOWS', 'leather_seam'), sofa_x - length + .60, back + .17, .455, .38, .34, .12, -.22, -.20)
    throw_pillow(mesh('SOFA_PILLOWS', accent_mat), sofa_x + length - .36, back + .14, .455, .44, .38, .14, .38, -.24)
    # Look towards the settee, with the open sides of the two seats facing the table.
    for k,sgn in enumerate((-1,1)):
        x=sofa_x+sgn*min(1.43,half-.72)
        y=back-2.46
        angle=sgn*.52
        if rich and k==1:
            x=sofa_x+1.96
            y=back-1.38
            angle=1.33
        side_chair(mesh,x,y,angle,'teal' if rich else 'claret',k)
    if rich:
        # The low return meets the back bench and faces across the table.
        # Keep a crisp 2 mm reveal against OTTOMAN_PLINTH (back - 0.490) to prevent solid clipping.
        left=sofa_x-length+.33
        slab(mesh('RETURN_PLINTH','ebony',True),left,back-1.041,.02,.36,.549,.25)
        for j in range(2):
            soft_cushion(mesh('RETURN_SEAT','ink_hide'), left, back-.69-.59*j, .265, .362, .292, .196, is_back=False, seed=j*4+21)
            soft_cushion(mesh('RETURN_BACK','ink_hide'), left-.29, back-.69-.59*j, .310, .092, .290, .545, is_back=True, seed=j*6+31)
    ty=back-1.28
    top=min(1.23,half*.48)
    slab(mesh('TEA_PLINTH','gun'),sofa_x,ty,.018,top*.71,.23,.105)
    for x in (-top*.58,top*.58):
        slab(mesh('TEA_PEDIMENT','copper'),sofa_x+x,ty,.119,.096,.225,.192)
    slab(mesh('TEA_EDGE','copper'),sofa_x,ty,.309,top,.386,.035)
    slab(mesh('TEA_TOP','ebony' if rich else 'table_stone',True),sofa_x,ty,.341,top+.009,.392,.055)
    vessel(mesh('TRAY','copper'),sofa_x-.27,ty,[(.398,.31,.19),(.409,.325,.202),(.424,.319,.197)],.62)
    for k,x in enumerate((-.39,-.15)):
        vessel(mesh('TEA_SERVICE','porcelain'),sofa_x+x,ty,
               [(.425,.074,.074),(.431,.077,.077),(.438,.046,.046),
                (.446,.034,.034),(.482,.049,.049),(.501,.053,.053),(.505,.049,.049)])
        vessel(mesh('TEA_SURFACE','ebony'),sofa_x+x,ty,[(.501,.045,.045),(.503,.046,.046)])
    vessel(mesh('CARAFE','decanter'),sofa_x+.42,ty-.052,[(.397,.061,.061),(.405,.08,.08),
           (.505,.085,.085),(.548,.045,.045),(.606,.034,.034),(.618,.039,.039)])
    # Continuous dark foreground pile and an independently inlaid border.
    slab(mesh('RUG','salon_rug' if rich else 'club_rug'),sofa_x,ty-.04,.015,min(half-.32,2.73),1.98,.014)
    for inset in (0,.044):
        rx=min(half-.32,2.73)-.08-inset
        rim=outline(sofa_x,ty-.04,rx,1.9-inset,.030,.20,96)
        tube(mesh('RUG_BORDER','leather_seam'),rim+[rim[0]],.006,7)

    # A stage-like back wall has planted furniture beneath it and bronze joints at its ends.
    board('PLANTED_SILL',-half+.29,depth-.56,.05,half-.29,depth-.10,.47,'lounge_case',bevel=.024)
    board('SILL_LIP',-half+.27,depth-.58,.47,half-.27,depth-.095,.509,'copper',bevel=.012)
    board('SILL_EARTH',-half+.31,depth-.552,.51,half-.31,depth-.119,.526,'soil')
    ywall=depth-.11
    if rich:
        guardian_pair(mesh,board,half,depth,ceiling)
        writing_desk(mesh,half,depth)
    else:
        span=half-.38
        for band in range(3):
            rx=span-band*.14
            pts=[(rx*math.cos(math.pi*k/72),ywall-.012,.55+(ceiling-.74-.11*band)*math.sin(math.pi*k/72)) for k in range(73)]
            tube(mesh('ARCH_RAIL','champagne'),pts,.029 if band else .042,10)
        for k in range(1,10):
            a=k*math.pi/10
            x=span*math.cos(a); z=.55+(ceiling-.74)*math.sin(a)
            root=math.copysign(.27,x)
            pts=[(root+(x-root)*t,ywall-.027,.56+(z-.56)*t+.22*math.sin(math.pi*t)*abs(x/span)) for t in [j/20 for j in range(21)]]
            tube(mesh('FAN_REEDS','champagne'),pts,.030 if k%2 else .044,10)
    for sign in (-1,1):
        cx=sign*(half-.31); cy=depth-.44
        vessel(mesh('COLUMN','ebony'),cx,cy,[(.02,.22,.22),(.16,.24,.24),(.31,.198,.198),
               (ceiling-.65,.19,.19),(ceiling-.36,.208,.208),(ceiling-.12,.287,.287),(ceiling,.298,.298)])
        for k in range(25):
            a=k*math.tau/25
            path=[(cx+r*math.cos(a),cy+r*math.sin(a),h) for h,r in
                  ((.34,.200),(ceiling-.66,.196),(ceiling-.35,.212),(ceiling-.12,.287))]
            tube(mesh('COLUMN_FLUTES','champagne'),path,.0095 if rich else .0065,8)
        for z in (.17,ceiling-.66,ceiling-.59,ceiling-.11):
            r=.207 if z<ceiling-.3 else .29
            vessel(mesh('CAPITAL_BANDS','copper'),cx,cy,[(z,r,r),(z+.025,r+.003,r+.003)])
    if not rich:
        board('FAN_FOOTLIGHT',-half+.54,depth-.278,.53,half-.54,depth-.237,.548,'hot_core')
    if rich:
        for j,(x,drop) in enumerate(((sofa_x-.84,.64),(sofa_x+1.07,.45))):
            y=ty+.28
            bottom=ceiling-drop
            tube(mesh('PENDANT_CABLE','gun'),[(x,y,ceiling-.016),(x,y,bottom+.17)],.009,10)
            vessel(mesh('PENDANT_SHADE','champagne'),x,y,[(bottom,.069,.069),(bottom+.029,.075,.075),
                   (bottom+.19,.046,.046),(bottom+.207,.032,.032)])
            vessel(mesh('PENDANT_TIP','hot_core'),x,y,[(bottom-.008,.057,.057),(bottom+.004,.057,.057)])
        return back
    # Two-tier Art-Deco fluted crystal & brushed-brass chandelier matching the claret suite reference.
    # Hung over the conversation table with >= 2.38 m headroom so it sits cleanly in the sofa-eye upper frame.
    cx_ch, cy_ch = -.05, ty - .32
    # Central brushed-brass canopy & suspension stem
    vessel(mesh('PENDANT_CROWN', 'champagne'), cx_ch, cy_ch, [
        (ceiling - .055, .17, .17), (ceiling - .025, .21, .21), (ceiling - .008, .21, .21)])
    tube(mesh('PENDANT_CROWN', 'champagne'), [(cx_ch, cy_ch, ceiling - .74), (cx_ch, cy_ch, ceiling - .02)], .022, 16)
    for tier, (radius, top_z, bot_z, count) in enumerate((
        (.84, ceiling - .30, ceiling - .66, 56),
        (.54, ceiling - .56, ceiling - .88, 38),
    )):
        # Upper and lower turned champagne brass retaining rings with delicate chamfers
        for rz in (top_z, bot_z):
            ring_pts = outline(cx_ch, cy_ch, radius + .018, radius + .018, rz, 1.0, 72)
            tube(mesh('PENDANT_CROWN', 'champagne'), ring_pts + [ring_pts[0]], .016, 12)
        # Spoke arms connecting outer rings to central suspension stem
        for s_idx in range(4):
            ang = s_idx * math.pi / 2 + tier * math.pi / 4
            tube(mesh('PENDANT_CROWN', 'champagne'),
                 [(cx_ch, cy_ch, top_z), (cx_ch + radius * math.cos(ang), cy_ch + radius * math.sin(ang), top_z)], .008, 8)
        # Inner warm frosted luminous core band glowing behind the fluted glass rods
        vessel(mesh('PENDANT_TIPS', 'hot_core'), cx_ch, cy_ch, [
            (bot_z + .045, radius - .055, radius - .055),
            (top_z - .045, radius - .055, radius - .055),
        ])
        # Fluted vertical crystal glass prisms catching warm specular highlights around the perimeter
        for j in range(count):
            a = math.tau * (j + .5 * tier) / count
            x = cx_ch + radius * math.cos(a); y = cy_ch + radius * math.sin(a)
            # Alternating faceted glass prisms & fine brass divider pins
            tube(mesh('PENDANT_STEMS', 'champagne' if j % 4 == 0 else 'opal'),
                 [(x, y, bot_z + .012), (x, y, top_z - .012)], .010 if j % 4 == 0 else .018, 8)
    return back



def writing_desk(mesh,half,depth):
    """A desk opposite the conversation group leaves the optical recess visible between them."""
    x=min(half*.31,1.91)
    y=depth-2.87
    for sign in (-1,1):
        slab(mesh('DESK_SHOES','gun'),x+sign*.99,y,.018,.16,.38,.058)
        slab(mesh('DESK_ENDS','lounge_case'),x+sign*.99,y,.072,.132,.347,.619)
        for j in range(7):
            yy=y-.27+j*.09
            tube(mesh('DESK_REEDS','copper'),[(x+sign*1.119,yy,.112),(x+sign*1.119,yy,.674)],.006,6)
    slab(mesh('DESK_CARCASS','ebony',True),x,y,.626,1.32,.405,.108)
    slab(mesh('DESK_NOSING','copper'),x,y,.732,1.352,.431,.015)
    slab(mesh('DESK_SURFACE','table_stone'),x,y,.747,1.36,.438,.037)
    slab(mesh('DESK_BLOTTER','ink_hide'),x-.09,y-.018,.785,.48,.254,.009)
    for k in range(2):
        slab(mesh('PORTFOLIOS','rail_hide' if k==0 else 'ebony'),x+.77,y+.083,
             .785+.024*k,.204-.01*k,.143,.022,turn=.12-.19*k)
    for dx in (-.88,-.71):
        vessel(mesh('DESK_CUPS','porcelain'),x+dx,y-.03,
               [(.786,.039,.039),(.791,.05,.05),(.852,.046,.046),(.861,.044,.044)])
    vessel(mesh('TASK_LAMP_FOOT','copper'),x-.91,y+.22,
           [(.785,.103,.087),(.794,.109,.089),(.813,.096,.075),(.827,.071,.06)])
    tube(mesh('TASK_LAMP_ARM','champagne'),
         [(x-.91,y+.22,.821),(x-.93,y+.22,1.046),(x-.88,y+.22,1.128),(x-.72,y+.19,1.168)],.009,10)
    slab(mesh('TASK_LAMP_HOOD','champagne'),x-.68,y+.19,1.144,.103,.048,.026,turn=-.12)
    slab(mesh('TASK_LAMP_LENS','opal'),x-.68,y+.19,1.141,.082,.037,.005,turn=-.12)
