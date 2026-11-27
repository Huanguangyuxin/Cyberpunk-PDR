"""Channelled banquettes, turned brass and honed tables for the private lounges."""
import math
from suite_plan import BACK_PROFILE, SEAT_PROFILE, CHAIR_BACK_PROFILE, CHAIR_SEAT_PROFILE
from suite_mesh import outline, tube, vessel


def banquette(group, room, half, depth, long_return, palette):
    left=-half+.26
    end=half-.32
    rear=depth-.30
    radius=1.28
    arm=long_return-radius
    straight=end-left-radius
    length=arm+radius*math.pi/2+straight

    def station(s):
        if s<arm:
            return left,rear-long_return+s,1.,0.
        if s<=arm+radius*math.pi/2:
            a=math.pi-(s-arm)/radius
            return (left+radius+radius*math.cos(a),rear-radius+radius*math.sin(a),
                    -math.cos(a),-math.sin(a))
        return left+radius+s-arm-math.pi*radius/2,rear,0.,-1.

    def sweep(mesh,profile,start,end,spacing,soft=0.,channels=False,arm_finish=False):
        rows=[]
        cloth_uv=[]
        steps=max(8,math.ceil((end-start)/spacing))
        # Additional rings round each pad end, independently of the seat length.
        positions=sorted({start,end,*[start+(end-start)*i/steps for i in range(1,steps)],
                          *[start+d for d in (.007,.017,.032) if d<(end-start)/2],
                          *[end-d for d in (.007,.017,.032) if d<(end-start)/2]})
        for s in positions:
            x,y,nx,ny=station(s)
            dist=min(s-start,end-s)
            pinch=math.exp(-dist/.016)*soft
            row=[]
            params=[]
            for ring_index,(offset,z) in enumerate(profile):
                q=offset
                if channels:
                    # Narrow pinched vertical channels. Each crest rounds towards the seat.
                    rel=max(0.,min(1.,(z-.40)/.92))
                    phase=s/.192+.09*math.sin(rel*3.4+s*.57)
                    line=math.exp(-((phase-round(phase))/.155)**2)
                    if q>0:
                        q-=line*.050*(.26+.74*math.sin(rel*math.pi)**.55)
                        q+=.009*math.sin(rel*math.pi)*math.sin(2*math.pi*phase)
                q+=(.46-q)*pinch
                h=z+(.421-z)*pinch
                row.append((x+nx*q,y+ny*q,h))
                if arm_finish:
                    run=(s-start)/(end-start)
                    params.append(((q+.16)/1.15+.036*run,h/1.36+.011*run))
                elif channels or soft:
                    u=phase/4 if channels else (s-start)/(end-start)
                    params.append((u,ring_index/len(profile)))
            rows.append(row)
            cloth_uv.append(params)
        mesh.sweep(rows,cloth_uv if channels or soft or arm_finish else None,
                   [cloth_uv[0],cloth_uv[-1]] if arm_finish else None)

    base=[(-.113,.034),(-.126,.06),(-.123,.262),(-.104,.31),(.88,.31),(.9,.283),(.89,.095),(.87,.058)]
    sweep(group('PLINTH','ebony',True),base,0,length,.076)
    foot=[(.884,.093),(.899,.097),(.9,.118),(.884,.122)]
    sweep(group('SHOE','copper'),foot,.022,length-.022,.069)
    light=[(.884,.127),(.897,.128),(.897,.138),(.884,.138)]
    sweep(group('TOE_LIGHT','opal'),light,.038,length-.038,.069)
    back = BACK_PROFILE
    sweep(group('CHANNEL_BACK',palette+'_back'),back,.126,length-.126,.021,channels=True)
    # One physical piping cord just under the crown, following the whole corner.
    top=[]
    for i in range(math.ceil(length/.055)+1):
        x,y,nx,ny=station(.135+(length-.270)*i/math.ceil(length/.055))
        top.append((x+nx*.116,y+ny*.116,1.284))
    tube(group('TOP_WELT',palette),top,.008)
    seat = SEAT_PROFILE
    pads=max(6,round(length/.77))
    for i in range(pads):
        a=.134+i*(length-.268)/pads+.005;b=.134+(i+1)*(length-.268)/pads-.005
        sweep(group('CUSHIONS',palette+'_seat'),seat,a,b,.041,.15)
        welt=[]
        for k in range(31):
            s=a+.021+(b-a-.042)*k/30
            x,y,nx,ny=station(s)
            welt.append((x+.946*nx,y+.946*ny,.435))
        tube(group('SEAT_WELT',palette),welt,.0065)
    # Solid side cheeks close both upholstered ends and pick up the height of the back.
    # The profile reaches the plinth and curls around the seat nose.
    arm_profile=[(-.112,.232),(-.137,.31),(-.135,1.07),(-.119,1.20),(-.079,1.246),
         (.008,1.26),(.092,1.236),(.18,1.148),(.32,1.002),(.54,.891),
         (.77,.810),(.859,.774),(.913,.720),(.941,.652),(.948,.352),
         (.925,.288),(.878,.248),(.68,.232)]
    for a,b in ((.004,.148),(length-.148,length-.004)):
        sweep(group('ROLLED_ARM',palette+'_arm'),arm_profile,a,b,.013,arm_finish=True)
        x,y,nx,ny=station((a+b)*.5)
        welt=[(x+nx*q,y+ny*q,h+.002) for q,h in arm_profile[3:15]]
        tube(group('ARM_WELT',palette),welt,.006)
    return pads


def coffee_table(group, half, depth, variant):
    x=.10 if half<3.1 else -.15
    y=depth-2.43
    rx=min(1.23,half*.37)
    ry=.64 if variant%2 else .71
    t=.07*(1 if variant%2 else -1)
    def ring(key,material,profile,solid=False):
        vessel(group(key,material,solid),x,y,[(z,rx*width,ry*width) for z,width in profile],.66,t)
    ring('TABLE_FOOT','copper',[(.015,.58),(.027,.63),(.061,.63),(.078,.59)])
    ring('TABLE_PEDESTAL','ebony',[(.058,.54),(.080,.57),(.27,.63),(.338,.80)])
    ring('STONE_TOP','table_stone',[(.302,.86),(.32,.94),(.350,.982),(.39,1),(.449,.995),(.472,.965),(.48,.92)],True)
    ring('TABLE_EDGE','copper',[(.343,.969),(.349,.981),(.354,.984)])
    lx=x+.16;ly=y+.025
    vessel(group('LAMP_TURNING','copper'),lx,ly,[(.481,.105,.105),(.49,.12,.12),(.505,.121,.121),
          (.517,.108,.108),(.539,.077,.077),(.55,.071,.071)])
    vessel(group('LAMP_GLOBE','opal'),lx,ly,[(.536,.065,.065),(.552,.082,.082),(.574,.092,.092),
          (.713,.091,.091),(.748,.078,.078),(.763,.047,.047),(.765,.023,.023)])
    handle=[(lx+.119*math.cos(k*math.pi/40),ly,.574+.283*math.sin(k*math.pi/40)) for k in range(41)]
    tube(group('LAMP_BAIL','copper'),handle,.008)
    # Cut-glass decanter and a shallow brass tray on the stone.
    bx=x-.35;by=y-.075
    vessel(group('TRAY','copper'),bx,by,[(.481,.23,.15),(.489,.235,.154),(.501,.229,.149)],.81)
    vessel(group('CARAFE','decanter'),bx-.055,by,[(.502,.066,.061),(.52,.079,.071),
          (.644,.073,.065),(.677,.059,.055),(.699,.026,.026),(.752,.025,.025)],.74)
    vessel(group('CARAFE_CAP','copper'),bx-.055,by,[(.749,.028,.028),(.758,.032,.032),(.786,.028,.028)])
    return x,y


def side_chair(group, cx, cy, angle, palette, index):
    """High-poly swivel lounge chair: 17-flute channelled barrel back, seamless crowned seat, brushed brass plinth."""
    co, si = math.cos(angle), math.sin(angle)
    def point(x, y, z):
        return cx + co*x - si*y, cy + si*x + co*y, z
    def rings(label, finish, rows, solid=False, uv=None):
        group(label, finish, solid).sweep([[point(*p) for p in ring] for ring in rows], uv)

    # Turned brushed-brass swivel drum plinth with subtle floor shadow undercut (matches reference)
    rings('CHAIR_BASE', 'champagne', [outline(0, 0, r, r, h, count=72) for h, r in
          ((.013, .295), (.020, .332), (.028, .342), (.058, .342), (.068, .334),
           (.076, .312), (.092, .292), (.225, .286), (.242, .305))])

    # Seamless high-density crowned seat cushion with subtle ergonomic sitting depression.
    # Ending at a 6mm central ring eliminates the flat UV cap seam / dark center spot!
    seat_profile = [
        (.232, .320, .332), (.252, .388, .400), (.308, .422, .436),
        (.386, .432, .446), (.428, .414, .428), (.458, .376, .392),
        (.476, .305, .318), (.482, .220, .230), (.479, .135, .142),
        (.475, .058, .062), (.474, .006, .006),
    ]
    seat_n = 72
    seat_rows = [outline(0, 0, a, b, h, .76, seat_n) for h, a, b in seat_profile]
    # Continuous planar metric UV across the entire cushion eliminates polar pinching and seam artifacts
    seat_uv = [[(p[0] / .78 + .5, p[1] / .78 + .5) for p in row] for row in seat_rows]
    rings('CHAIR_SEAT_' + str(index), palette + '_chair_seat', seat_rows, True, seat_uv)

    # Front cushion tailored piping cord
    seat_rim = [point(*p) for p in outline(0, 0, .426, .440, .426, .76, 72)]
    tube(group('CHAIR_SEAT_WELT', palette), seat_rim + [seat_rim[0]], .0055, 10)

    # High-density 17-flute channelled horseshoe barrel back (real 3D sculpted channels, 168 angular steps)
    profile = CHAIR_BACK_PROFILE
    steps_k = 168
    flute_count = 17
    rows = []; crown = []
    for k in range(steps_k + 1):
        t = k / steps_k
        a = math.radians(-205 + 230 * t)
        x, y = .402 * math.cos(a), .392 * math.sin(a)
        nx, ny = -math.cos(a), -math.sin(a)
        rise = math.sin(math.pi * t) ** .62
        # Sculpted vertical channel ribs along the inner & upper surfaces of the curved shell
        phase = flute_count * t
        seam = math.exp(-((phase - round(phase)) / .19) ** 2)
        puff = math.sin(math.pi * (phase % 1.0)) ** .65
        edge_fade = math.sin(math.pi * t) ** .35

        def coord(q, h):
            # Apply deep vertical channel sculpting on interior face (q > -0.01) & soft echo outside
            rel_h = max(0.0, min(1.0, (h - .34) / .58))
            inner_mask = max(0.0, min(1.0, (q + .018) / .065))
            flute_disp = edge_fade * math.sin(math.pi * rel_h) ** .45 * (
                inner_mask * (.016 * puff - .021 * seam) +
                (1.0 - inner_mask) * (.004 * puff - .005 * seam)
            )
            qq = q + flute_disp
            hh = .32 + (h - .32) * (.58 + .42 * rise) + .004 * edge_fade * puff * (1.0 if h > .88 else 0.0)
            return point(x + nx * qq, y + ny * qq, hh)

        rows.append([coord(q, h) for q, h in profile])
        crown.append(coord(.018, .954))
    skin_uv = [[(k / steps_k, j / len(profile)) for j in range(len(profile))] for k in range(steps_k + 1)]
    group('CHAIR_ARMS', palette + '_chair_back').sweep(rows, skin_uv)

    # Turned brass exterior shell welt + top crown piping
    outside = []
    for k in range(121):
        t = k / 120; a = math.radians(-205 + 230 * t)
        z = .32 + (.892 - .32) * (.58 + .42 * math.sin(t * math.pi) ** .62)
        outside.append(point(.482 * math.cos(a), .472 * math.sin(a), z))
    tube(group('CHAIR_BRASS_WELT', 'champagne'), outside, .0065, 10)
    tube(group('CHAIR_PIPING', palette), crown, .0055, 10)
