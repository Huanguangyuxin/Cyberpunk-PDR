"""Electronic roulette and the entrance gallery. Metres in the west-wall local frame.

Stations run along the wall at hall depths 3.06 and 7.97. A 9.02 m canopy
unites the two with the welcome attendant, keeping the original approach open.
The front edge of each cabinet stays 0.68 m from its centre. Its touch plane
is 0.94–1.03 m high, with optical images at 1.10–1.75 m above the podium.
"""
from pathlib import Path
import math
import bpy
from suite_mesh import tube


def setup_materials(existing):
    mats = existing.copy()
    def surface(name, color, metal, rough, glow=None):
        mat=bpy.data.materials.new('Club foyer '+name)
        mat.use_nodes=True
        bs=mat.node_tree.nodes.get('Principled BSDF')
        for k,v in [('Base Color',(*color,1)),('Metallic',metal),('Roughness',rough)]:
            bs.inputs[k].default_value=v
        if glow:
            bs.inputs['Emission Color'].default_value=(*glow,1)
            bs.inputs['Emission Strength'].default_value=1.
        mats[name]=mat
        return mat,bs
    surface('black ceramic',(.025,.037,.044),.28,.29,(.010,.013,.014))
    surface('smoked ribs',(.075,.103,.105),.65,.34,(.011,.016,.018))
    surface('oxblood lacquer',(.095,.023,.027),.32,.35,(.025,.008,.010))
    surface('patinated bronze',(.26,.16,.078),.73,.31,(.045,.028,.012))
    surface('optical jade',(.018,.31,.27),0,.35,(.08,1.16,.88))
    surface('optical coral',(.38,.041,.095),0,.38,(1.16,.13,.29))
    surface('optical pearl',(.44,.54,.51),0,.32,(.56,.91,.80))
    for label in ('01','02'):
        mat,bs=surface('touch '+label,(.012,.025,.025),.09,.36)
        tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(str(Path(__file__).with_name('console-touch-'+label+'.png')))
        tex.extension='EXTEND';tex.image.pack()
        for channel in ('Base Color','Emission Color'):
            mat.node_tree.links.new(tex.outputs['Color'],bs.inputs[channel])
        bs.inputs['Emission Strength'].default_value=.80
    return mats


def cut_outline(x,y,rx,ry,cut):
    c=min(cut,rx*.95,ry*.95)
    return [(x-rx+c,y-ry),(x+rx-c,y-ry),(x+rx,y-ry+c),(x+rx,y+ry-c),
            (x+rx-c,y+ry),(x-rx+c,y+ry),(x-rx,y+ry-c),(x-rx,y-ry+c)]


def solid(group,profile):
    """A cut-corner built-up shell; each closed station can have a different bevel."""
    group.sweep([[(x,y,z) for x,y in cut_outline(cx,cy,rx,ry,chamfer)]
                 for cx,cy,rx,ry,chamfer,z in profile])


def plate(group,x,y,z,rx,ry,chamfer,h):
    solid(group,[(x,y,rx,ry,chamfer,z),(x,y,rx,ry,chamfer,z+h)])


def strip(group,points,r=.008):
    tube(group,points,r,7)


def arc(group,x,y,z,r,start,end,width,tilt=0):
    n=max(4,math.ceil(abs(end-start)*10))
    def point(t):
        yy=r*math.sin(t)
        return (x+r*math.cos(t),y+yy*math.cos(tilt),z-yy*math.sin(tilt))
    strip(group,[point(start+(end-start)*j/n) for j in range(n+1)],width)


SEGMENTS={'a':((-.37,1),(.37,1)),'b':((.45,.89),(.45,.11)),
          'c':((.45,-.11),(.45,-.89)),'d':((.37,-1),(-.37,-1)),
          'e':((-.45,-.89),(-.45,-.11)),'f':((-.45,.11),(-.45,.89)),
          'g':((-.36,0),(.36,0))}
NUMBERS=('abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg')
LETTERS={'C':[(1,1),(0,1),(0,0),(1,0)],'R':[(0,0),(0,1),(.77,1),(1,.80),(1,.63),(.78,.51),(0,.51),(.39,.51),(1,0)],
         'E':[(1,0),(0,0),(0,1),(1,1)],'D':[(0,0),(0,1),(.63,1),(1,.76),(1,.24),(.63,0),(0,0)],
         'I':[(.5,0),(.5,1)],'T':[(0,1),(1,1),(.5,1),(.5,0)]}


def score(get,variant,x,y,z):
    """Typography has no backboard; the visitor sees the room between its strokes."""
    accent='optical jade' if variant=='01' else 'optical coral'
    group=get('projected_score',accent)
    digits='02480' if variant=='01' else '06735'
    # The visitor faces the west wall. Screen right points toward negative local X.
    for i,ch in enumerate(digits):
        anchor=x-(i-2)*.159
        for seg in NUMBERS[int(ch)]:
            strip(group,[(anchor-u*.124,y,z+v*.091) for u,v in SEGMENTS[seg]],.010)
    legend=get('credit_legend','optical pearl')
    for i,ch in enumerate('CREDIT'):
        base=x+.34-i*.066
        pts=[(base-u*.042,y,z+.157+v*.052) for u,v in LETTERS[ch]]
        for left,right in zip(pts,pts[1:]):
            strip(legend,[left,right],.0040)
        if ch=='E':strip(legend,[(base,y,z+.183),(base-.031,y,z+.183)],.0040)
    for s in (-1,1):
        x0=x+s*.463
        strip(group,[(x0-s*.104,y,z-.141),(x0,y,z-.141),(x0+s*.031,y,z-.112)],.006)


def virtual_chips(get,variant):
    tint='optical jade' if variant=='01' else 'optical coral'
    chip=get('projected_chip_edges',tint)
    interruptions=get('projected_chip_checks','optical pearl')
    for k,(cx,cy,count) in enumerate(((-.61,-.36,3),(-.89,-.33,5),(-1.15,-.29,2))):
        mount=.959-.072*cy+.001
        plate(get('lens_mounts','smoked ribs'),cx,cy,mount,.104,.094,.038,.023)
        arc(get('lens_rings','optical pearl'),cx,cy,mount+.024,.062,0,math.tau,.0048)
        for j in range(count):
            z=1.142+.055*j
            rot=.19*k+.15*j
            arc(chip,cx,cy,z,.099,0,math.tau,.0052,.21)
            arc(chip,cx,cy,z+.013,.096,0,math.tau,.0036,.21)
            for n in range(6):
                a=math.tau*n/6+rot
                arc(interruptions,cx,cy,z+.011,.099,a,a+.23,.0055,.21)
            if j==count-1:
                arc(chip,cx,cy,z+.010,.068,0,math.tau,.0035,.21)
                for s in (-1,1):
                    strip(interruptions,[(cx-.027,cy+s*.020,z+.014-s*.004),(cx+.027,cy+s*.020,z+.014-s*.004)],.0038)


def terminal(get,variant):
    accent='optical jade' if variant=='01' else 'optical coral'
    # Recessed toe kick, tapered monocoque neck and faceted service covers.
    solid(get('base','black ceramic',True),[(0,-.05,.91,.38,.15,.008),(0,-.05,.96,.43,.15,.043),
        (0,-.06,.90,.39,.12,.09),(0,-.085,.55,.264,.11,.18),(0,-.15,.58,.27,.10,.57),
        (0,-.14,.98,.40,.16,.80)])
    for k in range(14):
        x=(k-6.5)*.073
        strip(get('pedestal_reeds','smoked ribs'),[(x,.157,.19),(x,.124,.52),(x,.204,.69)],.011)
    for s in (-1,1):
        strip(get('pedestal_cords','patinated bronze'),[(s*.80,.262,.105),(s*.51,.163,.187),(s*.54,.111,.55),(s*.79,.22,.71)],.013)
    solid(get('carcass','black ceramic',True),[(0,-.02,1.28,.47,.22,.71),(0,-.015,1.49,.57,.22,.79),
         (0,0,1.54,.66,.24,.865),(0,0,1.55,.677,.24,.905),(0,0,1.52,.655,.215,.945)])
    rows=cut_outline(0,0,1.536,.661,.232)
    strip(get('bezel_light',accent),[(x,y,.898) for x,y in rows+[rows[0]]],.007)
    # Inclined laminated glass and fitted brushed rim. Cut corners give the device a thin machined profile.
    def height(y):return .959-.072*y
    cuts=cut_outline(0,-.002,1.507,.632,.213)
    housing=get('chassis_top','smoked ribs')
    housing.sweep([[(x,y,height(y)+d) for x,y in cuts] for d in (-.017,-.002)])
    face=cut_outline(0,-.002,1.467,.603,.197)
    uvs=[((1-x/1.467)*.5,(1-(y+.002)/.603)*.5) for x,y in face]
    get('touch_glass','touch '+variant).sweep([[(x,y,height(y)+d) for x,y in face] for d in (-.002,.004)],cap_uv=[uvs,uvs])
    # An optical dial projected over the receiver; there is no physical rotor or baize.
    cx,cy,zc=.91,.035,1.24
    r=.345;tilt=.43
    for rad,w in ((r,.0075),(.284,.004),(.245,.007)):
        arc(get('projected_dial',accent),cx,cy,zc,rad,0,math.tau,w,tilt)
    for i in range(37):
        a=i*math.tau/37
        group=get('projected_optical_sectors','optical pearl' if i==0 else accent)
        arc(group,cx,cy,zc,r-.025,a+.024,a+math.tau/37-.020,.012 if i%2 else .006,tilt)
    for i in range(8):
        a=i*math.tau/8
        arc(get('dial_index','optical pearl'),cx,cy,zc,.194,a+.04,a+.54,.0038,tilt)
    # Independent score above a secondary emitter, visible from the approach.
    score(get,variant,-.41,-.416,1.572)
    virtual_chips(get,variant)
    for x in (-1.38,1.38):
        for j in range(3):
            strip(get('front_louvres','patinated bronze'),[(x*.92,.603,.83-j*.021),(x,.576,.85-j*.021)],.006)


def crest(group,cx,y,z):
    """Reeded fan motif on the lacquer back wall, cut in physical brass."""
    for i in range(-4,5):
        ang=i*.225
        sx=math.sin(ang);cz=math.cos(ang)
        strip(group,[(cx+sx*.24,y,z+.12),(cx+sx*.80,y+.016,z+.55),
              (cx+sx*1.25,y+.008,z+.48+cz*.83)],.014)
    for i in range(-4,4):
        a=i*.225;b=a+.225
        pts=[(cx+math.sin(t)*1.25,y+.014,z+.48+math.cos(t)*.83) for t in (a,(a+b)/2,b)]
        strip(group,pts,.014)


def foyer(get):
    # The freestanding fitout is backed onto the solid west wall, clear of the west suite passage beyond the end piers.
    xf=4.51;yb=-1.36
    plate(get('wainscot_back','black ceramic',True),0,yb,.018,xf,.092,.060,2.84)
    for i in range(9):
        x=(i-4)*.969
        plate(get('lacquer_wainscot','oxblood lacquer'),x,yb+.107,.106,.464,.027,.020,2.56)
    for j in range(3):
        x=(j-1)*2.89
        crest(get('brass_fan-relief','patinated bronze'),x,yb+.157,.67)
    for i in (-4.30,-2.00,2.00,4.30):
        for shift in (-.068,0,.068):
            size=.031 if shift else .045
            plate(get('pilaster_reeds','patinated bronze'),i+shift,yb+.176,.036,size,.052,.013,2.79)
        strip(get('pilaster_opals','warm'),[(i,yb+.238,.32),(i,yb+.238,2.53)],.013)
    # Layered canopy frames the whole reception; geometric underside reveals the light source at human eye height.
    plate(get('canopy_case','black ceramic'),0,-.257,2.926,xf,1.195,.48,.137)
    plate(get('canopy_fascia','patinated bronze'),0,-.265,2.875,xf-.03,1.185,.48,.052)
    plate(get('canopy_soffit','smoked ribs'),0,-.272,2.837,xf-.12,1.108,.43,.038)
    for offs,mat,rad in ((.00,'warm',.016),(.09,'patinated bronze',.020)):
        p=cut_outline(0,-.273,xf-.22-offs,1.-offs,.37)
        strip(get('canopy_detail_'+mat,mat),[(x,y,2.831) for x,y in p+[p[0]]],rad)
    for i in (-2.455,0,2.455):
        for r in (.43,.38):
            arc(get('ceiling_projector_trim','patinated bronze'),i,0,2.821,r,0,math.tau,.011)
        for j in range(8):
            a=math.tau*j/8
            arc(get('ceiling_emitter','warm'),i,0,2.812,.393,a+.07,a+.25,.012)
    # Flush inlays dress the existing podium. They terminate in line with the end caps.
    for b,mat,width in ((.836,'patinated bronze',.018),(.902,'warm',.006),(.948,'patinated bronze',.011)):
        corners=[(-4.40,b-.27),(-4.12,b),(-1.03,b),(-.68,b+.19),(.68,b+.19),
                 (1.03,b),(4.12,b),(4.40,b-.27)]
        for (x1,y1),(x2,y2) in zip(corners,corners[1:]):
            outline=[(x1,y1-width/2),(x2,y2-width/2),(x2,y2+width/2),(x1,y1+width/2)]
            get('inlaid_threshold_'+mat,mat).sweep([[(x,y,h) for x,y in outline] for h in (.002,.005)])
