"""Three-cell ring corridor ceiling cassette. Z up, metres, +u along the corridor."""
import math
from functools import lru_cache

import bpy
import numpy as np

LENS_HEIGHT = 2.906
LENS_PITCH = .400
WASH_TILT = math.radians(16)


def _pbr(name, color, roughness, metal, glow=None):
    result = bpy.data.materials.new('VIP luminaire ' + name)
    result.use_nodes = True
    shader = result.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Metallic'].default_value = metal
    if glow:
        rgb, intensity = glow
        shader.inputs['Emission Color'].default_value = (*rgb, 1)
        shader.inputs['Emission Strength'].default_value = intensity
    result.diffuse_color = (*color, 1)
    return result


@lru_cache(maxsize=1)
def _finishes():
    # The brushed metal is shared by trim, cast bodies and the maintenance ends.
    # The red-unused / G roughness / B metal layout is native to glTF.
    finishes = {
        'brass': _pbr('brushed champagne', (.50, .268, .102), .34, .83),
        'body': _pbr('blackened bronze', (.089, .068, .052), .38, .66),
        'baffle': _pbr('absorptive anodised cone', (.065, .059, .053), .56, .37),
        'mirror': _pbr('annular reflector', (.64, .40, .21), .19, .87),
        'lens': _pbr('amber optical crown', (.70,.46,.22), .14, .12,
                      ((1., .58, .21), .83)),
        'rib': _pbr('opal prism shoulder', (.69,.55,.38), .26, .1,
                     ((1.,.52,.16), 1.00)),
        'lamp': _pbr('opal prism live face', (.78,.69,.54), .24, .04,
                      ((1.,.57,.18), 2.28)),
        'led': _pbr('downlight hot pupil', (.84,.76,.65), .19, .02,
                     ((1.,.67,.27), 3.5)),
    }
    rng = np.random.default_rng(741)
    size = 256
    long_grain = rng.normal(0, .78, (size, 1))
    grain = long_grain + rng.normal(0, .16, (size,size))
    # Uneven pressure in the finishing belt creates a slower secondary modulation.
    grain += .44 * np.sin(2 * math.pi * np.arange(size)[:, None] * 3 / size)
    rough = np.clip(.37 + grain * .043, .22, .51)
    height = np.roll(grain, -1, axis=0) - np.roll(grain, 1, axis=0)
    normal = np.stack((np.zeros_like(height), -.045*height, np.ones_like(height)),axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)

    def packed_image(label, rgb):
        image = bpy.data.images.new('VIP cassette '+label,size,size,alpha=True)
        image.colorspace_settings.name = 'Non-Color'
        pixels = np.ones((size,size,4),np.float32)
        pixels[:,:,:3] = rgb
        image.pixels.foreach_set(pixels.reshape(-1))
        image.update()
        image.pack()
        return image

    bump_img = packed_image('machine grain normal', normal*.5+.5)
    for key,metal,shift in [('body',.66,.065),('brass',.83,-.018)]:
        mat = finishes[key]
        nt = mat.node_tree
        bs = nt.nodes.get('Principled BSDF')
        orm = packed_image(key+' metal roughness',
                           np.stack((np.ones_like(rough),rough+shift,np.full_like(rough,metal)),axis=2))
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = orm
        tex.label = 'Belt striation / brushing pressure'
        split = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(tex.outputs['Color'],split.inputs['Color'])
        nt.links.new(split.outputs['Green'],bs.inputs['Roughness'])
        nt.links.new(split.outputs['Blue'],bs.inputs['Metallic'])
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = bump_img
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = .62
        nt.links.new(tex.outputs['Color'],nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'],bs.inputs['Normal'])
    return finishes


def _octagon(length, width, clip, z):
    a,b = length/2,width/2
    return [(u,v,z) for u,v in [(a,b-clip),(a-clip,b),(-a+clip,b),(-a,b-clip),
                                (-a,-b+clip),(-a+clip,-b),(a-clip,-b),(a,-b+clip)]]


def _circle(radius,z,n,flute=0.):
    return [((radius+flute*(i%2))*math.cos(math.tau*i/n),
             (radius+flute*(i%2))*math.sin(math.tau*i/n),z) for i in range(n)]


def fixture(key,x,y,along_x,mat,collection,names,block,surface):
    """Drop-in for gallery_lighting.fixture. Never changes existing floor/portal geometry."""
    finishes = _finishes()
    drop = .039 if key == 'F_VEST_COFFER' else 0.
    by_part = {}

    def world(p):
        u,v,h = p
        return (x+u,y+v,h-drop) if along_x else (x+v,y-u,h-drop)

    def strip(tag,material,rings):
        verts,faces,uv = by_part.setdefault((tag,material),([],[],[]))
        start=len(verts)
        count=len(rings[0])
        yi=0.
        for j,ring in enumerate(rings):
            if j: yi+=math.dist(ring[0],rings[j-1][0])*3
            xi=0.
            for i,pt in enumerate(ring+[ring[0]]):
                if i: xi+=math.dist(pt,ring[i-1])*3
                verts.append(world(pt))
                uv.append((xi,yi))
                if i and j:
                    a=start+(j-1)*(count+1)+i-1
                    faces.append((a,a+count+1,a+count+2,a+1))

    def cap(tag,material,ring):
        verts,faces,uv=by_part.setdefault((tag,material),([],[],[]))
        start=len(verts)
        center=tuple(sum(p[q] for p in ring)/len(ring) for q in range(3))
        for p in [center]+ring:
            verts.append(world(p))
            uv.append((3*p[0],3*p[1]))
        for i in range(len(ring)):
            faces.append((start,start+1+(i+1)%len(ring),start+i+1))

    def housing(tag,material,profiles,close=False):
        rr=[_octagon(*p) for p in profiles]
        strip(tag,material,rr)
        if close:cap(tag,material,rr[-1])

    housing('GASKET','baffle',[(1.505,.523,.076,2.984),(1.514,.532,.078,2.978),
                               (1.514,.532,.078,2.969),(1.501,.519,.077,2.966)])
    housing('CAST_RETURN','body',[(1.507,.520,.076,2.976),(1.520,.530,.078,2.970),
                                  (1.519,.529,.078,2.955),(1.512,.522,.077,2.948)])
    housing('MILLED_PERIMETER','brass',[(1.515,.525,.077,2.955),(1.515,.525,.077,2.950),
                                        (1.508,.518,.075,2.947),(1.472,.482,.069,2.947),
                                        (1.466,.476,.069,2.950)])
    housing('CASSETTE_FACE','body',[(1.468,.478,.069,2.951),(1.465,.475,.069,2.949)],True)

    def cell(tag,material,idx,profile,n=48,end=False):
        theta = idx*WASH_TILT
        cosine,sine = math.cos(theta),math.sin(theta)
        rings=[]
        for radius,z,fluting in profile:
            rr=[]
            for u,v,h in _circle(radius,z,n,fluting):
                local=h-LENS_HEIGHT
                rr.append((u+idx*LENS_PITCH, v*cosine-local*sine,
                           LENS_HEIGHT+v*sine+local*cosine))
            rings.append(rr)
        strip(tag,material,rings)
        if end:cap(tag,material,rings[-1])

    for idx in (-1,0,1):
        # Apertures point left/right from the same single-axis pivot. The central
        # one is vertical; the two flanking optical engines graze opposing walls.
        cell('GIMBAL_SHADE','body',idx,[(.115,2.966,0),(.114,2.927,0),
                                         (.111,2.920,0),(.106,2.916,0)])
        cell('KNURLED_COLLARS','brass',idx,[(.106,2.926,0),(.111,2.921,.0025),
                                             (.111,2.891,.0025),(.108,2.887,.0013),
                                             (.103,2.885,0),(.099,2.886,0)],96)
        cell('OPTICAL_CUT_OFF','baffle',idx,[(.101,2.889,0),(.102,2.884,0),
                                               (.099,2.882,0),(.094,2.883,0),
                                               (.085,2.891,0),(.068,2.913,0),
                                               (.062,2.918,0)])
        cell('SILVERED_THROAT','mirror',idx,[(.064,2.918,0),(.060,2.914,0),
                                               (.058,2.914,0),(.055,2.921,0),
                                               (.052,2.921,0)])
        cell('DOUBLE_CONVEX_LENS','lens',idx,[(.053,2.920,0),(.052,2.916,0),
                                               (.047,2.913,0),(.041,2.910,0),
                                               (.033,2.908,0),(.022,2.906,0)],64)
        cell('LIVE_PUPIL','led',idx,[(.022,2.906,0),(.017,2.905,0)],48,True)

    # A closed longitudinal extrusion, oriented along the corridor. Metric UVs
    # follow the rolled glass and bezel. Ends have their own planar UV chart.
    def rail(tag,material,p0,p1,profile):
        verts,faces,uv=by_part.setdefault((tag,material),([],[],[]))
        for i,(v,h) in enumerate(profile):
            v1,h1=profile[(i+1)%len(profile)]
            start=len(verts)
            for u,vv,hh in [(p0,v,h),(p1,v,h),(p1,v1,h1),(p0,v1,h1)]:
                verts.append(world((u,vv,hh)))
            uv.extend([(0,0),((p1-p0)*3,0),((p1-p0)*3,3*math.hypot(v-v1,h-h1)),
                       (0,3*math.hypot(v-v1,h-h1))])
            faces.append((start+3,start+2,start+1,start))
        # Counter-clockwise profile in v/h seen from +u.
        for u,right in [(p0,False),(p1,True)]:
            start=len(verts)
            verts.extend(world((u,v,h)) for v,h in profile)
            uv.extend((v*3,h*3) for v,h in profile)
            ids=tuple(range(start,start+len(profile)))
            faces.append(ids if right else tuple(reversed(ids)))

    for side in (-1,1):
        c=side*.173
        # Five separately rounded glass prisms per bank. Lit faces run between
        # dimmer bevels so the long flutes read from corridor eye height.
        rail('RECESSED_RAIL','brass',-.637,.637,
             [(c-.047,2.912),(c+.047,2.912),(c+.044,2.945),(c-.044,2.945)])
        for n in range(-2,3):
            v=c+n*.0155
            start=-.617+abs(n)*.005
            rail('OPAL_PRESSED_GLASS','rib',start,-start,[
                (v-.0075,2.916),(v-.0075,2.906),(v-.0044,2.898),
                (v+.0044,2.898),(v+.0075,2.906),(v+.0075,2.916)])
            # A narrower milky live stripe sits proud of each translucent shoulder.
            rail('LIVE_GLASS_REEDS','lamp',start+.003,-start-.003,[
                (v-.0041,2.899),(v-.0029,2.896),(v+.0029,2.896),(v+.0041,2.899)])
        for tip in (-1,1):
            mid=tip*.637
            rail('GLASS_END_SHOES','brass',mid-.025,mid+.025,[
                (c-.046,2.911),(c-.041,2.906),(c+.041,2.906),(c+.046,2.911),
                (c+.043,2.941),(c-.043,2.941)])

    for (tag,material),(verts,faces,uv) in by_part.items():
        # Curved lens faces interpolate, pressed profiles retain their machined flanks.
        smooth = tag in ('DOUBLE_CONVEX_LENS','OPTICAL_CUT_OFF','SILVERED_THROAT','LIVE_PUPIL')
        surface(key+'_'+tag,verts,faces,uv,finishes[material],collection,names,smooth)


def cove(block,key,cross,a,b,along_x):
    """Soffit perimeter fitting. An aisle-visible edge and a shielded upward lens."""
    def rail(tag,pos,width,start,end,bottom,top,material,bevel=.002):
        if along_x:
            lo=(start,pos-width/2,bottom)
            hi=(end,pos+width/2,top)
        else:
            lo=(pos-width/2,start,bottom)
            hi=(pos+width/2,end,top)
        block(key+'_'+tag,lo,hi,material,bevel=bevel)
    if along_x:
        centre = 45.99 if cross>0 else -1.98
    else:
        centre = 0. if 'VEST' in key else math.copysign(15.93,cross)
    wallward=1 if cross>centre else -1
    rail('SHADOW_BACK',cross,.098,a,b,2.954,2.983,'gun')
    rail('CORNICE_RETURN',cross,.084,a+.002,b-.002,2.939,2.960,'gun')
    rail('FOLDED_NOSING',cross-wallward*.037,.016,a+.005,b-.005,2.924,2.948,'copper')
    n=max(1,round((b-a)/2.9))
    pitch=(b-a)/n
    for i in range(n):
        # Each optic is a fitted solid piece with 12 mm thermal expansion gaps.
        lo=a+i*pitch+.012
        hi=a+(i+1)*pitch-.012
        rail('GRAZING_GLASS_'+str(i),cross+wallward*.019,.024,lo,hi,2.931,2.942,'gallery_gold' if 'VEST' not in key else 'opal')
