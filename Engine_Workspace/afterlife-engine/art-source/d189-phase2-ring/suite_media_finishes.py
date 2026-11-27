"""Editable mineral, woodworking and electroacoustic finishes in real-world units."""
import math
import struct
import tempfile
import zlib
from pathlib import Path

import bpy
import numpy as np


def _rgb(field, tint):
    return field[..., None] * np.asarray(tint, dtype=np.float32)


def _packed_image(directory, name, pixels, linear):
    """Encode authored channel bytes losslessly; Blender must not convert data textures."""
    pixels = np.clip(np.rint(pixels), 0, 255).astype(np.uint8)
    if pixels.ndim == 2:
        pixels = np.broadcast_to(pixels[..., None], (*pixels.shape, 3))
    height, width, channels = pixels.shape
    # Sub-filter for smaller portable packed normal maps. PNG is top-to-bottom.
    filtered = pixels[::-1].copy()
    filtered[:, 1:] -= pixels[::-1, :-1]
    scan = np.empty((height, 1 + width*channels), np.uint8)
    scan[:, 0] = 1
    scan[:, 1:] = filtered.reshape(height, -1)
    def chunk(tag, data):
        return struct.pack('>I',len(data)) + tag + data + struct.pack('>I',zlib.crc32(tag+data))
    path = directory / (name+'.png')
    path.write_bytes(b'\x89PNG\r\n\x1a\n' +
        chunk(b'IHDR', struct.pack('>IIBBBBB',width,height,8,2,0,0,0)) +
        chunk(b'IDAT', zlib.compress(scan.tobytes(),5)) + chunk(b'IEND',b''))
    image = bpy.data.images.load(str(path), check_existing=False)
    image.name = name
    image.colorspace_settings.name = 'Non-Color' if linear else 'sRGB'
    image.pack()
    return image


def _pbr(directory, name, color, rough, height, span, *, metal=0., bounce=.32, coat=0.):
    mat=bpy.data.materials.new('VIP '+name)
    mat.use_nodes=True
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    bs=nodes.get('Principled BSDF')
    def image(tag,pixels,linear):
        node=nodes.new('ShaderNodeTexImage')
        node.image=_packed_image(directory,name+' '+tag,pixels,linear)
        return node.outputs['Color']
    base=image('albedo',color,False)
    links.new(base,bs.inputs['Base Color'])
    # Reuse the colour texture for the warm indirect floor of this interior.
    # The highlights remain entirely view dependent.
    links.new(base,bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=bounce
    bs.inputs['Coat Weight'].default_value=coat
    bs.inputs['Coat Roughness'].default_value=.18
    dy,dx=np.gradient(height,span/height.shape[0],span/height.shape[1])
    length=np.sqrt(1+dx*dx+dy*dy)
    norm=np.stack((-dx/length,-dy/length,1/length),axis=2)
    tangent=nodes.new('ShaderNodeNormalMap')
    links.new(image('normal',(norm*.5+.5)*255,True),tangent.inputs['Color'])
    links.new(tangent.outputs['Normal'],bs.inputs['Normal'])
    rough=np.clip(rough,.045,.96)
    orm=np.stack((np.ones_like(rough),rough,np.full_like(rough,metal)),axis=2)
    split=nodes.new('ShaderNodeSeparateColor')
    links.new(image('surface',orm*255,True),split.inputs['Color'])
    links.new(split.outputs['Green'],bs.inputs['Roughness'])
    links.new(split.outputs['Blue'],bs.inputs['Metallic'])
    return mat


def _double(field):
    """Bilinear subdivision of the original large mineral field, in wrap mode."""
    result=np.empty((2*field.shape[0],2*field.shape[1]),np.float32)
    result[::2,::2]=field
    result[::2,1::2]=.5*(field+np.roll(field,-1,1))
    result[1::2,:]=.5*(result[::2,:]+np.roll(result[::2,:],-1,0))
    return result


def suite_media_materials(stone_field,thread,polish,oak,oil):
    from hands_gallery import fields
    with tempfile.TemporaryDirectory(prefix='suite-media-pbr-') as tmp:
        directory=Path(tmp)
        mats={}
        def build(key,name,color,rough,height,span,**kwargs):
            mats[key]=_pbr(directory,name,color,rough,height,span,**kwargs)
        size=stone_field.shape[0]*2
        noise=fields(size,286149)
        mineral=_double(stone_field)
        seam=_double(thread)
        crystal=noise(161,147).astype(np.float32)
        fleck=np.clip((noise(490,508)+.25*crystal-.50)*1.7,0,1)
        fault=np.exp(-((noise(13,17)+.26*noise(57,61)-.15)/.027)**2)
        speck=np.random.default_rng(8361).normal(0,1,(size,size)).astype(np.float32)
        # Irregular fragments of calcite-filled breccia meet at angular boundaries.
        # Warp a periodic quarry-scale cell field, then gate each vein by the local
        # mineral species. The fine fracture below is independent of the cell edges.
        v,u=np.mgrid[:size,:size].astype(np.float32)/size
        x=(u+.037*noise(5,6))*6
        # Shear by a complete period across each tile; opposite edges still match.
        y=v*5+u+.18*noise(6,5)
        ix,iy=np.floor(x).astype(int),np.floor(y).astype(int)
        fx,fy=x-ix,y-iy
        sites=np.random.default_rng(915).uniform(.13,.87,(5,6,2)).astype(np.float32)
        first=np.full_like(u,30);second=first.copy()
        for cy in (-1,0,1):
            for cx in (-1,0,1):
                samples=sites[(iy+cy)%5,(ix+cx)%6]
                dist=((cx+samples[...,0]-fx)**2+(cy+samples[...,1]-fy)**2).astype(np.float32)
                second=np.minimum(second,np.maximum(first,dist))
                first=np.minimum(first,dist)
        boundary=np.sqrt(second)-np.sqrt(first)
        sorting=.61*noise(8,9)+.26*noise(19,25)+.13*noise(83,63)
        gate=np.clip(.43+1.4*sorting,0,1)
        grainboundary=np.exp(-(boundary/.025)**2)*gate
        spall=np.clip(1-boundary/(.035+.16*np.maximum(sorting,0)),0,1)
        spall*=np.clip((sorting-.08)*2.5,0,1)*(.62+.38*crystal)
        body=.98+.48*(mineral-.91)+.058*crystal+.018*speck+.057*fleck
        trace=.40*grainboundary+.82*spall+.13*fault*gate+.041*seam
        stone=_rgb(body,(72,62,52))+_rgb(trace,(178,144,100))
        build('table_stone','honed breccia',stone,.265+.034*_double(polish)+.059*crystal
              +.075*fleck-.043*grainboundary,.000038*crystal+.000016*speck
              +.00009*spall-.00006*fleck,1.52,bounce=.44,coat=.25)
        # Share the packed surface and tangent normal with the counter, but use
        # a separate charcoal quarry selection on the central polished frame.
        dark=mats['table_stone'].copy()
        dark.name='VIP smoked breccia surrounds'
        nodes,links=dark.node_tree.nodes,dark.node_tree.links
        bs=nodes.get('Principled BSDF')
        src=bs.inputs['Base Color'].links[0].from_node
        dark_color=_rgb(body,(48,44,41))+_rgb(trace,(151,127,101))
        src.image=_packed_image(directory,'smoked mineral surround albedo',dark_color,False)
        bs.inputs['Emission Strength'].default_value=.34
        bs.inputs['Coat Weight'].default_value=.21
        mats['media_slate']=dark
        del first,second,fx,fy,ix,iy,x,y,samples,dist,spall,boundary,sorting
        del mineral,seam,stone,fault,crystal,fleck,speck,body,trace,gate,dark_color,grainboundary
        size=1024
        v,u=np.mgrid[:size,:size].astype(np.float32)/size
        noise=fields(size,27659)
        # Rift-cut growth figure, elongated pores and a transparent satin lacquer.
        warp=.58*np.sin(math.tau*v)+.36*noise(4,5)+.13*noise(13,9)
        rings=(.5+.5*np.cos(math.tau*(u*27+warp)))**3
        fibers=noise(158,8)
        pores=np.clip((noise(326,43)+.33*fibers-.35)*1.55,0,1)
        figure=noise(19,5)
        wood=_rgb(1+.36*(oak-.9)+.14*figure+.11*fibers-.22*pores-.14*rings,(100,68,45))+_rgb(rings,(4,2,1))
        build('lounge_case','smoked media cabinet',wood,.315+.040*oil+.060*figure+.17*pores,
              .00014*fibers-.00032*pores-.00010*rings,.68,bounce=.44,coat=.24)
        build('media_ebony','rift-cut piano ebony',wood*np.array((.71,.72,.79)),
              .268+.035*figure+.12*pores,.00009*fibers-.00017*pores,.68,bounce=.40,coat=.27)
        # High-resolution 2048x2048 architectural acoustic bronze wool for full-height walls
        size=2048
        v,u=np.mgrid[:size,:size].astype(np.float32)/size
        noise=fields(size,19254)
        slub=noise(164,24); weft=noise(18,240)
        twill=.5+.5*np.sin(math.tau*(u*144-v*72))
        relief=.62*np.cos(math.tau*(u*144))*(.35+.65*twill)+.48*np.cos(math.tau*v*144)*(.95-.5*twill)
        fine_weave=noise(340,340)*.14
        wool=_rgb(1+.22*relief+.12*slub+.06*weft+fine_weave,(96,82,68))
        build('media_cloth','loomed acoustic bronze wool',wool,.70+.13*relief+.055*slub,
              .00038*relief+.00016*slub+.00005*fine_weave,.42,bounce=.42)
        del v,u,slub,weft,twill,relief,fine_weave,wool

        # 1024x1024 electroacoustic & chased bronze finishes (upgraded from 512x512)
        size=1024
        v,u=np.mgrid[:size,:size].astype(np.float32)/size
        noise=fields(size,19255)
        aggregate=.50*noise(156,148)+.30*noise(320,308)+.20*noise(72,68)
        enamel=_rgb(.98+.19*aggregate,(74,76,78))
        build('media_enamel','graphite powder-coated aluminium',enamel,.31+.14*aggregate,
              .00018*aggregate,.112,bounce=.36,metal=.34,coat=.22)
        # Concentric ribbed acoustic cellulose cone so speaker diaphragms read cleanly from sofa distance
        pulp=.46*noise(196,84)+.34*noise(78,184)+.20*noise(260,268)
        rib=.5+.5*np.cos(math.tau*(v*24+.18*noise(14,14)))
        cone_rgb=_rgb(1.04+.22*pulp+.11*(rib-.5),(116,106,92))
        build('media_paper','pressed cellulose cone',cone_rgb,
              .50+.13*pulp-.07*rib,.00016*pulp+.00022*rib,.089,bounce=.52)
        bead=.54*noise(128,136)+.46*noise(260,248)
        build('media_rubber','charcoal elastomer',_rgb(1+.11*bead,(62,63,62)),
              .34+.08*bead,.00011*bead,.072,bounce=.40,coat=.16)
        brush=noise(12,320)+.28*noise(28,92)
        build('media_metal','lathed champagne trim',_rgb(1+.10*brush,(188,158,116)),
              .175+.075*brush,.00009*brush,.145,bounce=.32,metal=.90,coat=.14)
        # Casting skin between chased folds, with brushed ridge sheen and patinated recesses.
        cast=.52*noise(148,154)+.28*noise(54,48)+.20*noise(310,296)
        rain=.60*noise(24,11)+.40*noise(112,36)
        oxide=np.clip((rain+.35*cast-.12)*1.85,0,1)
        bronze=_rgb(1+.15*cast+.10*rain,(172,118,62))-_rgb(oxide,(44,10,-4))
        build('salon_bronze','chased sienna bronze',bronze,.25+.11*cast+.16*oxide,
              .00042*cast-.00026*oxide,.235,bounce=.36,metal=.84,coat=.14)
    def optical(key,name,color,roughness,alpha,emission=None,coat=0.):
        mat=bpy.data.materials.new('VIP '+name)
        mat.use_nodes=True
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=(*color,1)
        bs.inputs['Roughness'].default_value=roughness
        bs.inputs['IOR'].default_value=1.54
        bs.inputs['Specular IOR Level'].default_value=.50
        bs.inputs['Coat Weight'].default_value=coat
        bs.inputs['Coat Roughness'].default_value=.05
        bs.inputs['Alpha'].default_value=alpha
        if emission:
            tint,power=emission
            bs.inputs['Emission Color'].default_value=(*tint,1)
            bs.inputs['Emission Strength'].default_value=power
        if alpha<1:
            mat.surface_render_method='BLENDED';mat.use_backface_culling=True
        mats[key]=mat
    optical('media_smoke','etched smoke jade',(.13,.31,.26),.065,.24,coat=.55)
    optical('media_jade_back','deep petrol enamel',(.019,.064,.054),.19,1,
            ((.018,.076,.052),.46),coat=.28)
    optical('media_jade','jade phosphor inscription',(.10,.48,.34),.26,1,((.06,.56,.34),1.15))
    optical('media_oldgold','faded gold phosphor inscription',(.46,.32,.13),.34,1,((.40,.26,.08),.88))
    return mats
