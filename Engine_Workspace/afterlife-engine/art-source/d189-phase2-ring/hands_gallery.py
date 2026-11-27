"""Original relief, figured timber and planted wall bays for the D189 suites."""
import math
from pathlib import Path
import random

from gallery_lighting import timber_maps
from sapphire_surfaces import sample
from gallery_planting import leaf_finishes
from suite_finishes import lounge_materials
from club_finishes import club_finishes

import bpy
import numpy as np
from mathutils import Vector

# The trowelled field, the physical contours and the raking light share UVs.
STONE_WIDTH, STONE_HEIGHT = 2.16, 2.45
CARVING_DEPTH = .022


def stone_tool_pass(image, radius):
    """Separate millimetre-scale grain from the shape left by the stone cutter."""
    result = image
    for axis in (0, 1):
        a = np.moveaxis(result, axis, 0)
        a = np.pad(a, ((radius, radius), (0, 0)), mode='edge')
        sums = np.pad(np.cumsum(a, axis=0, dtype=np.float64), ((1, 0), (0, 0)))
        width = radius * 2 + 1
        result = np.moveaxis(((sums[width:] - sums[:-width]) / width).astype(np.float32), 0, axis)
    return result


def fields(n, seed):
    """Periodic, interpolated noise at a given feature scale."""
    rng = np.random.default_rng(seed)
    def layer(cols, rows):
        grid = rng.uniform(-1, 1, (rows, cols)).astype(np.float32)
        x = np.arange(n)*cols/n
        y = np.arange(n)*rows/n
        ix, iy = x.astype(int), y.astype(int)
        tx, ty = x-ix, y-iy
        tx = tx*tx*(3-2*tx)
        ty = ty*ty*(3-2*ty)
        a, b = grid[iy[:,None],ix], grid[iy[:,None],(ix+1)%cols]
        c, d = grid[((iy+1)%rows)[:,None],ix], grid[((iy+1)%rows)[:,None],(ix+1)%cols]
        return (a*(1-tx)+b*tx)*(1-ty[:,None])+(c*(1-tx)+d*tx)*ty[:,None]
    return layer


def gallery_finishes(material, write_image, maps):
    n = 2048
    img = bpy.data.images.load(str(Path(__file__).with_name('gallery-carving.png')))
    img.colorspace_settings.name = 'Non-Color'
    img.scale(n,n)
    pixels = np.empty(n*n*4, np.float32)
    img.pixels.foreach_get(pixels)
    raw = pixels.reshape(n,n,4)[:,:,0]
    # The master is a photographed-looking relief with pit shadows of its own.
    # Use the broad carved form as displacement; reserve the finer engraving
    # for the height/normal bake. A pixel of source grain must not lift 28 mm.
    tool = .67*stone_tool_pass(raw,8) + .33*stone_tool_pass(raw,3)
    low, high = np.percentile(tool,[2,98])
    carving = np.clip((tool-low)/max(high-low,.01),0,1)
    # Keep the displacement master above frozen. Resolve the original feather
    # and petal edges separately from low-frequency wear in the surface maps.
    smooth = stone_tool_pass(raw, 1)
    span = max(high-low, .01)
    engraving = np.clip((smooth-tool)/span, -.42, .42)
    local_tone = np.clip((smooth-stone_tool_pass(raw, 19))/span, -.48, .48)
    bpy.data.images.remove(img)
    y,x = np.mgrid[0:n,0:n]/n
    layer = fields(n, 425)
    grit = np.random.default_rng(404).normal(0,.7,(n,n))
    bedding = layer(5,23)*.7 + layer(17,65)*.3
    mineral = layer(8,7)*.57 + layer(31,38)*.29 + layer(91,133)*.14
    inclusions=np.clip((layer(290,330)+.24*bedding-.64)*2.1,0,1)
    stone = carving*.010 + engraving*.007 + bedding*.00048 + mineral*.00032 - inclusions*.00019 + grit*.000013
    def slopes(height, width, length):
        return np.gradient(height, length/height.shape[0], width/height.shape[1])
    def finish(tag, color, rough, height, width, length, light):
        rgb = np.clip(color,0,255).astype(np.uint8)
        key = 'HH '+tag
        maps[key] = write_image(key,rgb)
        m = material('VIP '+tag,(.12,.08,.042),texture=key)
        nodes, links = m.node_tree.nodes, m.node_tree.links
        bs = nodes.get('Principled BSDF')
        bs.inputs['Roughness'].default_value=.62
        def texture(name, data, raw_data):
            image=write_image(key+' '+name,np.clip(data,0,255).astype(np.uint8))
            if raw_data:
                image.colorspace_settings.name='Non-Color'
            t=nodes.new('ShaderNodeTexImage')
            t.image=image
            return t.outputs['Color']
        dy,dx=slopes(height,width,length)
        normal=np.dstack((-dx,-dy,np.ones_like(dx)))
        normal/=np.linalg.norm(normal,axis=2,keepdims=True)
        nm=nodes.new('ShaderNodeNormalMap')
        links.new(texture('normal',(normal*.5+.5)*255,True),nm.inputs['Color'])
        links.new(nm.outputs['Normal'],bs.inputs['Normal'])
        orm=np.dstack((np.ones_like(rough),rough,np.zeros_like(rough)))
        split=nodes.new('ShaderNodeSeparateColor')
        links.new(texture('surface',orm*255,True),split.inputs['Color'])
        links.new(split.outputs['Green'],bs.inputs['Roughness'])
        links.new(split.outputs['Blue'],bs.inputs['Metallic'])
        links.new(texture('fixed indirect',light,False),bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=1
        return m
    def tint(gray,col): return gray[:,:,None]*np.asarray(col)
    sdy,sdx=slopes(stone,STONE_WIDTH,STONE_HEIGHT)
    relief_normal=np.sqrt(1+sdx*sdx+sdy*sdy)
    side=np.clip((.24-sdx*.94+sdy*.06)/relief_normal,0,1)
    # U=1 is the illuminated jamb in every crop. Colour stays primarily in
    # the basalt; use smooth, warm indirect fill for the thin LED's footprint.
    edge=np.exp(-(1-x)*3.1)
    wash=(.20+.80*edge)*(.56+.64*side)
    # The installed fill carries much of the visible contrast in the corridor.
    # Modulate it locally while retaining the fixture's original broad falloff.
    cut_accent = np.clip(1 + .60*local_tone, .75, 1.25)
    sand=1+.085*bedding+.064*mineral+.090*(carving-.45)+.36*local_tone+grit*.003-inclusions*.050
    mats={'relief':finish('carved basalt',tint(sand,(109,88,66)),
              np.clip(.64-.09*carving-.055*local_tone+.057*mineral+.05*inclusions,.46,.79),stone,STONE_WIDTH,STONE_HEIGHT,
              tint(np.sqrt(wash)*(.91+.09*carving)*cut_accent,(139,111,82)))}
    del pixels, raw, tool, smooth, engraving, local_tone, cut_accent, sdy, sdx, relief_normal, side, edge, wash, sand, stone, mineral, inclusions, bedding
    n=1024
    y,x=np.mgrid[0:n,0:n]/n
    layer=fields(n,425)
    grit=np.random.default_rng(404).normal(0,.7,(n,n))
    mats['timber']=timber_maps(finish)
    mats.update(leaf_finishes(finish))
    mats['opal']=material('VIP warm fluted opal',(.05,.036,.020),emission=(1,.71,.40),strength=7.5)
    # Ring wayfinding strips have their own spectrum. The lounge glazing,
    # framed screens and cabinet fittings retain their separate opal materials.
    mats['gallery_gold']=material('VIP gallery amber diffuser',(.24,.102,.012),
                                  emission=(1.,.47,.065),strength=2.55)
    mats['frosted']=material('VIP recessed amber lens',(.13,.08,.04),emission=(1,.76,.49),strength=10.8)
    # At eye height a wool runner reads first as a continuous matte surface.
    # Individual bundles (about 4 mm) and their two-over/two-under crossings
    # resolve closer up. The broad nap changes roughness more than colour.
    warp, weft = x*192, y*208
    turn = np.where(np.floor(x*8).astype(int)%2==0,1,-1)
    upper = ((np.floor(warp) + turn*np.floor(weft))%4)<2
    bundle = np.where(upper, np.sin(math.pi*(warp%1))**2, np.sin(math.pi*(weft%1))**2)
    nap = .67*layer(6,15)+.33*layer(21,56)
    wool = sample('wool',x,y)
    cloth = .22*wool+tint(1+.068*nap+.052*(bundle-.5),(46,44,41))
    mats['runner']=finish('charcoal twill',cloth,np.clip(.78+.085*nap-.045*bundle,.65,.90),
            .00062*bundle+.00022*nap,.83,.83,tint(.96+.06*nap,(31,29,26)))
    cloth_bs=mats['runner'].node_tree.nodes.get('Principled BSDF')
    # glTF exports the tint directly. White tint washes the dark weave out at grazing incidence.
    cloth_bs.inputs['Sheen Weight'].default_value=1
    cloth_bs.inputs['Sheen Tint'].default_value=(.018,.016,.014,1)
    cloth_bs.inputs['Sheen Roughness'].default_value=.78
    cloth_bs.inputs['Specular IOR Level'].default_value=.15
    # Fractured stone and streaks of growth under the upper greenhouse lens.
    # Distinct colour, roughness and direction-dependent indirect response.
    ledge=layer(5,8)+.50*layer(16,30)+.25*layer(52,87)
    split_rock=np.abs(ledge+.19*np.sin(math.tau*(y*4+x*1.8)))
    rock_h=.007*ledge-.0035*np.exp(-split_rock*18)+.0009*layer(133,153)
    moss=np.clip((layer(8,15)+.44*layer(39,59)+.12)*1.3,0,1)
    base=tint(.85+ledge*.15+grit*.012,(62,69,63))+tint(moss,(-1,14,3))
    rock_rough=np.clip(.49+.16*moss+.07*ledge,.33,.81)
    slope_v,slope_u=slopes(rock_h,1.7,1.6)
    reflected=np.clip(.27+.79*y**1.5+.14*ledge+.26*slope_v,.10,1.30)
    mats['rock']=finish('greenhouse schist',base,rock_rough,rock_h,1.7,1.6,
                        base*reflected[:,:,None]*np.array((.57,1.39,1.10)))
    # Ceiling irradiance is broad and low, following the jamb rhythm along each bay.
    edge_distance=x
    spill=np.exp(-edge_distance*2.7)*(.25+.75*np.exp(-((y-.5)/.22)**2))
    satin=1+.035*layer(48,7)+grit*.016
    mats['soffit']=finish('smoked satin soffit',tint(satin,(69,63,49)),
            .46+.043*layer(19,21),grit*.00009,3.3,5.4,
            tint(satin*(.40+spill*.82),(97,79,53)))
    grain_hide=.58*layer(150,157)+.22*layer(327,271)
    pores=np.exp(-abs(layer(112,148)+.16*layer(294,311))*11)
    handling=.62*layer(7,12)+.38*layer(27,34)
    hide_relief=.00026*grain_hide-.00014*pores
    mats['upholstery']=finish('tufted ink leather',tint(1+.10*grain_hide+.06*handling-.04*pores,(47,41,35)),
            np.clip(.44+.075*handling+.08*pores-.042*grain_hide,.32,.62),hide_relief,.64,.64,
            tint(1+.06*grain_hide,(24,22,18)))
    mats.update(lounge_materials(finish,layer,x,y,grit))
    mats.update(club_finishes(finish,material,layer,x,y))
    from large_surface_finishes import large_finishes
    mats.update(large_finishes(finish,fields,mats["timber"]))
    from corridor_wall_panels import wall_finishes
    mats.update(wall_finishes(finish, fields, write_image))
    return mats, carving


def surface(name,verts,faces,uvs,mat,collection,names,smooth=False):
    key='P2R_VIP_'+name
    mesh=bpy.data.meshes.new(key)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    uv=mesh.uv_layers.new(name='UVMap')
    for face in mesh.polygons:
        face.use_smooth=smooth
        for li,vi in zip(face.loop_indices,face.vertices):
            uv.data[li].uv=uvs[vi]
    mesh.materials.append(mat)
    obj=bpy.data.objects.new(key,mesh)
    collection.objects.link(obj)
    names.append(key)
    return obj


def design_wall(name, center, normal, tangent, dmap, mats, block, collection, names):
    """Solid stone reveal, a light slot and a full-height wall return at its jamb."""
    n=Vector(normal); t=Vector(tangent); z=Vector((0,0,1))
    # The light and its jamb are already set out along the corridor. Grow the
    # relief away from that edge and maintain the master carving's aspect ratio.
    floor, soffit = .032, 2.982
    height = soffit-floor
    scale = height/STONE_HEIGHT
    width = scale*STONE_WIDTH
    c = Vector((*center, floor))
    def pos(u,v,offset):
        along = STONE_WIDTH*.5 + (u-1)*width
        return c+t*along+z*(v*height)+n*offset
    def box(key,u0,u1,v0,v1,front,back,material,bevel):
        a,b=pos(u0,v0,front),pos(u1,v1,back)
        block(name+key, tuple(map(min,zip(a,b))),tuple(map(max,zip(a,b))),material,bevel=bevel)
    # The cut stone returns into the wall. Only a narrow dressed edge shows.
    box('_STONE_REVEAL',-.0012,1.0012,-.0012,1.0012,-.090,.010,'stone',.002)
    box('_LIGHT_CHANNEL',1+.004/scale,1+.025/scale,.016,.986,.003,.056,'copper',.003)
    box('_GRAZING_LENS',1+.006/scale,1+.012/scale,.022,.981,.057,.063,'gallery_gold',.002)

    # Each structural return ends the carved bay. The long wall behind it
    # continues through the junction, including the timber rail and skirting.
    pier_left = STONE_WIDTH*.5+.062
    pier_right = pier_left+.34
    def return_piece(suffix, left, right, bottom, top, back, face, finish, radius, solid=False):
        a=c+t*left+n*back
        b=c+t*right+n*face
        a.z=bottom
        b.z=top
        block(name+suffix,tuple(map(min,zip(a,b))),tuple(map(max,zip(a,b))),
              finish,solid=solid,bevel=radius)
    return_piece('_PIER',pier_left,pier_right,.016,2.981,-.22,.205,'ebony',.006,True)
    return_piece('_FOOT',pier_left-.002,pier_right+.002,.016,.134,-.018,.212,'gun',.003)
    faces=[];verts=[];uvs=[]
    nx,ny=76,86
    # Frame the full master relief on every bay (100% intact motifs, U=1 flush
    # with the grazing light channel) instead of zooming into cropped sub-crops
    # that slice through the herons and fish registers.
    for j in range(ny+1):
        for i in range(nx+1):
            u,v=i/nx,j/ny
            tex_u,tex_v=u,v
            h=float(dmap[round(tex_v*(len(dmap)-1)),round(tex_u*(len(dmap)-1))])
            verts.append(pos(u,v,.006+scale*(.006+CARVING_DEPTH*h)))
            uvs.append((tex_u,tex_v))
            if j and i:
                d=j*(nx+1)+i
                quad=(d-nx-2,d-nx-1,d,d-1)
                faces.append(quad if t.cross(z).dot(n)>0 else quad[::-1])
    surface(name+'_CARVING',verts,faces,uvs,mats['relief'],collection,names,True)
    # Close the four exposed edges to the stone body; their silhouette and
    # parallax stay attached to the actual displaced perimeter.
    outline=list(range(nx+1))+[j*(nx+1)+nx for j in range(1,ny+1)]
    outline += [ny*(nx+1)+i for i in range(nx-1,-1,-1)]
    outline += [j*(nx+1) for j in range(ny-1,0,-1)]
    edges=[]; rims=[]; coordinates=[]
    for k,i in enumerate(outline):
        following=outline[(k+1)%len(outline)]
        va,vb=verts[i],verts[following]
        a=pos((i%(nx+1))/nx,(i//(nx+1))/ny,.006)
        b=pos((following%(nx+1))/nx,(following//(nx+1))/ny,.006)
        start=len(edges)
        edges.extend((a,b,vb,va))
        quad=(start,start+1,start+2,start+3)
        rims.append(quad if t.cross(z).dot(n)>0 else quad[::-1])
        coordinates.extend([(q.dot(t+z)/2,q.dot(n)/2) for q in (a,b,vb,va)])
    surface(name+'_STONE_EDGES',edges,rims,coordinates,mats['stone'],collection,names)



def rock_wall(name,center,width,height,normal,tangent,mats,collection,names):
    from conservatory_bed import slate_wall
    return slate_wall(name,center,width,height,normal,tangent,mats,collection,names,surface)


def floor_uv(obj,side_lane,material_span,length,offset=0):
    uv=obj.data.uv_layers.active
    for face in obj.data.polygons:
        if abs(face.normal.z)<.9:continue
        for li in face.loop_indices:
            x,y,_=obj.data.vertices[obj.data.loops[li].vertex_index].co
            cross,long=(x,y) if side_lane else (y,x)
            uv.data[li].uv=(cross/material_span+offset,long/length+offset)


def quilt(name, origin, tangent, normal, width, materials, collection, names):
    """Folded leather back, with real depth between the button and the crown."""
    t,n=Vector(tangent),Vector(normal)
    c=Vector(origin)
    verts=[];uv=[];faces=[]
    from gallery_banquette import tailored_seats
    tailored_seats(name,origin,tangent,normal,width,materials['upholstery'],collection,names)
    nx,ny=max(32,round(width/.014)),48
    for j in range(ny+1):
        v=j/ny
        for i in range(nx+1):
            u=i/nx
            along=u*width/.262
            up=v*.54/.275
            # Pressed buttons dimple a continuous padded back. A shallow seam
            # curves between the buttons while the foam stays rounded at the crest.
            s1=math.sin(math.pi*(along+up+.034*math.sin(up*math.pi*2)))
            s2=math.sin(math.pi*(along-up+.027*math.sin(along*math.pi*2)))
            seam=.0065*(math.exp(-s1*s1/.055)+math.exp(-s2*s2/.055))
            button=.020*math.exp(-(s1*s1+s2*s2)/.34)
            crown=.016*(s1*s1+s2*s2)/2
            rim=min(1.,u*width/.047,(1-u)*width/.047,v/.073,(1-v)/.073)
            depth=.018*(1-v)+rim*(.040+.009*math.sin(math.pi*v)+crown-seam-button)
            verts.append(c+t*(u*width)+Vector((0,0,.54*v))+n*depth)
            uv.append((u*width/.64,v*.84))
            idx=len(verts)-1
            if i and j:
                q=(idx-nx-2,idx-nx-1,idx,idx-1)
                faces.append(q if t.cross(Vector((0,0,1))).dot(n)>0 else q[::-1])
    surface(name+'_TUFTED_BACK',verts,faces,uv,materials['upholstery'],collection,names,True)
