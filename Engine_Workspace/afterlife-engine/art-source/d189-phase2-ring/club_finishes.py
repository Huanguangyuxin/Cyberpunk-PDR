"""Mask-based appearance recipes for the club fitout, authored in metres."""
import math
from pathlib import Path
import bpy
import numpy as np


def club_finishes(finish, material, layer, u, v):
    def color(value,tint):return value[...,None]*np.asarray(tint)
    # Heavy Hearts Mr. Hands sofa standard (corpo_sofa_02_mr_hands.mlsetup):
    # 2048x2048 full-grain bull hide (30cm micro-pebble + deep sitting wrinkles + worn-gloss patina vs matte creases).
    from hands_gallery import fields
    hi_n = 2048
    hv, hu = np.mgrid[0:hi_n, 0:hi_n].astype(np.float32) / hi_n
    hl = fields(hi_n, 61904)
    pebble = .46*hl(260,276) + .32*hl(512,496) + .22*hl(128,144)
    # Multi-directional sitting tension creases (wrinkles_04 equivalent)
    w1 = np.exp(-np.abs(np.sin(2*math.pi*(7.0*hv + .75*hl(5,8) + .32*hu))) * 14.0)
    w2 = np.exp(-np.abs(np.sin(2*math.pi*(13.0*hu + .60*hl(9,6) - .45*hv))) * 18.0)
    wrinkle_hi = np.clip(w1 + .55*w2, 0.0, 1.35)
    stain_hi = np.clip((hl(14,17) - .14) * 1.65, 0.0, 1.0)
    patina = np.clip(.45 + .55*hl(7,11) - .26*stain_hi - .18*wrinkle_hi, 0.0, 1.0)
    skin_hi = color(1.0 + .16*pebble - .15*wrinkle_hi - .18*stain_hi + .07*patina, (58, 52, 46))
    rough_hi = np.clip(.42 + .12*pebble + .16*wrinkle_hi - .19*patina + .08*stain_hi, .19, .68)
    height_hi = .00135*pebble - .00285*wrinkle_hi + .00045*patina
    ink_mat = finish('ink bull hide', skin_hi, rough_hi, height_hi, .58, .58, skin_hi * .56)
    ink_bs = ink_mat.node_tree.nodes.get('Principled BSDF')
    ink_bs.inputs['IOR'].default_value = 1.48
    ink_bs.inputs['Specular IOR Level'].default_value = .50
    ink_bs.inputs['Coat Weight'].default_value = .22
    ink_bs.inputs['Coat Roughness'].default_value = .22
    del hv, hu, pebble, w1, w2, wrinkle_hi, stain_hi, patina, skin_hi, rough_hi, height_hi

    grain=.54*layer(160,173)+.27*layer(310,294)+.19*layer(94,121)
    wrinkle=np.exp(-np.abs(np.sin(2*math.pi*(11*v+.8*layer(5,9)+.28*u)))*19)
    stain=np.clip((layer(12,15)-.16)*1.6,0,1)
    mats={'ink_hide':ink_mat}
    # A repeating stepped octagon in the woven field, with two outlines per repeat.
    x=abs((u*4)%1-.5);y=abs((v*4)%1-.5)
    dist=np.maximum(np.maximum(x,y),.69*(x+y))
    stripe=np.maximum(np.exp(-((dist-.413)/.010)**2),.74*np.exp(-((dist-.369)/.008)**2))
    pile=layer(244,201);wear=.83+.13*layer(11,9)
    rug=color(.98+.09*pile,(46,42,45))+color(stripe*wear,(123,85,39))
    mats['club_rug']=finish('gilt stepped woven wool',rug,.82-.23*stripe+.055*pile,
         .0009*pile+.00048*stripe,1.4,1.4,rug*.82)
    velvet=color(.85+.07*pile+.045*layer(8,9),(68,42,39))
    mats['salon_rug']=finish('oxblood private salon wool',velvet,.86+.04*pile,.00072*pile,1.1,1.1,velvet*.75)
    for key,tint in [('claret_felt',(97,35,48)),('fir_felt',(24,70,61))]:
        felt=color(.98+.09*pile+.06*layer(7,8),tint)
        mats[key]=finish(key,felt,.84+.04*pile,.00029*pile,.58,.58,felt*.85)
    # Perforations and diagonal upholstery seams cross the differently scaled hide grain.
    holes=np.exp(-(((((u*38)%1)-.5)**2+(((v*38)%1)-.5)**2)/.021))
    stitch=np.maximum(np.exp(-abs(np.sin(math.pi*6*(u+v)))*24),np.exp(-abs(np.sin(math.pi*6*(u-v)))*24))
    padded=color(1+.1*grain-.34*holes-.18*stitch,(97,60,53))
    mats['rail_hide']=finish('perforated quilted rail',padded,.43+.11*grain+.12*holes,
                  .0003*grain-.001*holes-.0018*stitch,.45,.45,padded*.88)
    # Partially brushed alloy with a large-scale sweep across its surface for indoor fill.
    metal=color(.90+.035*layer(8,380)+.08*layer(8,5),(181,136,81))
    m=finish('machined champagne brass',metal,.235+.044*grain+.027*stain,
             .00008*layer(9,326),.48,.48,metal*color(.35+.53*np.cos(v*math.tau)**8,(.94,.84,.67)))
    bs=m.node_tree.nodes.get('Principled BSDF')
    for link in list(bs.inputs['Metallic'].links):m.node_tree.links.remove(link)
    bs.inputs['Metallic'].default_value=.84
    mats['champagne']=m
    for key,tint,rough,metalness,light,power in [
        ('leather_seam',(.27,.17,.082),.51,.18,(.16,.085,.031),.34),
        ('porcelain',(.71,.65,.50),.24,.12,(.6,.48,.33),.31),
        ('hot_core',(.97,.75,.48),.24,0,(1,.72,.42),12),
        ('holo_rose',(.4,.06,.16),.40,.0,(.55,.045,.14),1.35),
        ('holo_jade',(.03,.42,.33),.38,.0,(.045,.72,.48),1.48),
        ('ruby',(.37,.026,.043),.24,.28,(.36,.025,.034),.56),
        ('robot_visor',(.008,.026,.035),.13,.61,(.013,.072,.075),.55),
        ('silver',(.54,.65,.64),.19,.82,(.27,.32,.29),.43)]:
        m=material('VIP '+key,tint,rough,metalness)
        bs=m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Emission Color'].default_value=(*light,1)
        bs.inputs['Emission Strength'].default_value=power
        mats[key]=m
    for key in ('claret','fir'):
        m=material('VIP '+key+' roulette baize print',(.21,.1,.1),.78)
        img=bpy.data.images.load(str(Path(__file__).with_name('roulette-'+key+'.png')))
        img.pack();tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=img
        bs=m.node_tree.nodes.get('Principled BSDF')
        for channel in ('Base Color','Emission Color'):m.node_tree.links.new(tex.outputs['Color'],bs.inputs[channel])
        bs.inputs['Emission Strength'].default_value=.69
        mats[key+'_layout']=m
    from guardian_projection import projection_finishes
    mats.update(projection_finishes(material))
    return mats

