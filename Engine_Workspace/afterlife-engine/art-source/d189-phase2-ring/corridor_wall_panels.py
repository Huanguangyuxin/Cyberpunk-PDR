"""Honed vein-cut limestone and vertically reeded smoked walnut for the ring."""
import math
import numpy as np

REPEAT = 2.0  # existing block planar UVs span two metres
SIDE_STATIONS = tuple(1.7 + i*4.25 for i in range(10))
FRONT_STATIONS = (-14.1, -9.55, -5.15, 0, 5.15, 9.55, 14.1)
REAR_STATIONS = (-14.4, -10.35, -5.45, -.80, 3.95, 8.65, 13.5)
RUNS = ((-3.60,47.60,SIDE_STATIONS),(-3.60,47.60,SIDE_STATIONS),
        (-17.60,17.60,FRONT_STATIONS),(-17.60,17.60,REAR_STATIONS))


def honed_limestone(u,v,layer,grain):
    # Honed architectural limestone ashlar (1.0m x 0.667m dressed courses) with crisp
    # micro-bevel joints, sedimentary travertine bedding, pinholes and crystal specular contrast.
    def lines(cycles):
        return np.abs(cycles - np.rint(cycles))
    course = np.floor(v * 3.0).astype(int)
    col = u * 2.0 + (course % 2) * 0.5
    joint = np.minimum(lines(col) * 1.0, lines(v * 3.0) * 0.667)
    grout = np.clip(1.0 - joint / 0.0026, 0.0, 1.0)
    bevel = np.exp(-((joint - 0.0042) / 0.0018) ** 2)
    block_id = (np.floor(col).astype(int) % 2) + 2 * (course % 3)
    block_shift = np.array((-4.5, 3.8, 2.2, -3.5, 4.2, -2.1), np.float32)[block_id]

    body = layer(7, 6)
    strata = layer(19, 87)
    grains = 0.52 * layer(96, 184) + 0.48 * layer(310, 370)
    wander = 0.31 * np.sin(math.tau * u) + 0.37 * layer(5, 13) + 0.094 * layer(19, 31) + 0.015 * layer(81, 93)
    lamina = np.sin(math.pi * (v * 9 + wander))
    interruptions = np.clip(0.54 + 0.87 * layer(17, 43), 0.12, 1.0)
    calcite = np.exp(-(lamina / 0.075) ** 2) * interruptions * (1.0 - grout)
    penumbra = np.exp(-(lamina / 0.25) ** 2) * interruptions
    fragments = layer(67, 156) + 0.41 * strata
    shell = np.exp(-((fragments - 0.38) / 0.105) ** 2) * np.clip((strata + 0.10) * 1.85, 0.0, 1.0)
    pores = np.clip((layer(420, 512) + 0.28 * grains - 0.41) * 2.7, 0.0, 1.0)
    buff = np.clip(0.48 + 0.56 * layer(53, 117) + 0.35 * grains, 0.0, 1.0)

    shade = block_shift + 11.5 * body + 6.2 * strata + 8.5 * grains + 2.2 * grain - 21.0 * pores - 8.0 * penumbra - 38.0 * grout + 5.5 * bevel
    color = np.array((148, 130, 108), np.float32) + shade[..., None]
    color += (calcite * (15.0 + 6.0 * buff) + 10.0 * shell)[..., None] * np.array((1.0, 0.90, 0.72), np.float32)
    height = (0.00055 * grains + 0.00018 * strata + 0.00014 * shell - 0.00095 * pores
              + 0.000045 * grain - 0.00210 * grout + 0.00018 * bevel)
    roughness = np.clip(0.42 - 0.19 * buff + 0.045 * strata + 0.18 * pores + 0.26 * grout
                        - 0.14 * calcite - 0.08 * shell, 0.19, 0.74)
    return color, roughness, height


def fluted_walnut(u,v,layer,grain):
    # High-relief vertical reeded walnut panelling (22.2 mm pitch) with crisp routed coves,
    # distinct wood pores, and high-contrast oil-rubbed shoulders vs matte recessed flutes.
    flute = 0.5 + 0.5 * np.cos(math.tau * 90.0 * u)
    cove = flute ** 2.1
    flat_oil = (1.0 - flute) ** 1.35
    # Crisp edge highlight on the bead shoulder transition
    shoulder = np.exp(-((flute - 0.32) / 0.14) ** 2)
    wander = 0.34 * layer(7, 4) + 0.075 * layer(27, 13) + 0.12 * np.sin(math.tau * v)
    rings = (0.5 + 0.5 * np.cos(math.tau * (u * 57.0 + wander))) ** 2.3
    fibers = 0.58 * layer(230, 16) + 0.42 * layer(430, 44)
    vessels = np.clip((layer(490, 56) + 0.37 * fibers - 0.31) * 1.75, 0.0, 1.0)
    finish = np.clip(0.55 + 0.57 * layer(42, 9) + 0.28 * fibers, 0.0, 1.0)
    tone = 1.02 + 0.16 * fibers + 0.085 * (rings - 0.48) - 0.34 * cove - 0.18 * vessels + 0.065 * shoulder
    color = tone[..., None] * np.array((114, 78, 52), np.float32) + grain[..., None] * 1.8
    # Moderate micro-cove normal slope and roughness floor to avoid grazing-angle
    # specular moire along long corridor runs while preserving reed readability.
    height = -0.00240 * cove + 0.00016 * fibers - 0.00038 * vessels + 0.000085 * rings + 0.000018 * grain
    roughness = np.clip(0.36 + 0.24 * cove + 0.11 * vessels + 0.04 * (rings - 0.5) - 0.08 * flat_oil * finish, 0.30, 0.72)
    return color, roughness, height


def wall_finishes(finish, fields, write_image):
    size=2048
    v,u=np.mgrid[:size,:size].astype(np.float32)/size
    noise=fields(size,82591)
    def layer(cols,rows):
        return noise(cols,rows).astype(np.float32,copy=False)
    grain=np.random.default_rng(4063).normal(0,1,u.shape).astype(np.float32)
    result = {}
    for key,title,bake,ambient,ior,bounce_strength in (
        ('ring_limestone','honed gallery limestone',honed_limestone,(133,112,91),1.54,.39),
        ('ring_walnut','fluted gallery walnut',fluted_walnut,(98,66,43),1.49,.48),
    ):
        base,rough,height=bake(u,v,layer,grain)
        # The low-frequency map represents installed cove bounce in unoccupied
        # bays. Direct area/spot lights still drive surface normals and gloss.
        mat=finish(title,base,rough,height,REPEAT,REPEAT,np.zeros((2,2,3),np.uint8))
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['IOR'].default_value=ior
        # Explicit dielectric weight keeps the IOR extension in the glTF.
        bs.inputs['Specular IOR Level'].default_value=.49
        bs.inputs['Emission Strength'].default_value=bounce_strength
        tex=bs.inputs['Emission Color'].links[0].from_node
        w,h=2048,512
        yy,xx=np.mgrid[:h,:w].astype(np.float32)
        bounce=np.zeros((h,w),np.float32)
        for i,(a,b,stations) in enumerate(RUNS):
            part=slice(i*h//4,(i+1)*h//4)
            along=a+(b-a)*(xx[part]/(w-1))
            z=3*((yy[part]-i*h//4)/(h//4-1))
            local=np.zeros_like(z)
            for station in stations:
                local+=np.exp(-((along-station)/(1.03+.25*(2.9-z)))**2)
            bounce[part]=.27+.15*(z/3)+.36*np.exp(-((z-2.55)/.62)**2)+.29*local
        image=write_image('HH '+title+' cove bounce',
                          np.clip(bounce[...,None]*np.array(ambient),0,255).astype('u1'))
        tex.image=image
        uv=mat.node_tree.nodes.new('ShaderNodeUVMap')
        uv.uv_map='InstalledLight'
        mat.node_tree.links.new(uv.outputs['UV'],tex.inputs['Vector'])
        result[key]=mat
    return result


def wall_light_uv(obj, side):
    index='WEFR'.index(side)
    lo,hi,_=RUNS[index]
    layer=obj.data.uv_layers.new(name='InstalledLight')
    for loop in obj.data.loops:
        x,d,z=obj.data.vertices[loop.vertex_index].co
        along=d if index<2 else x
        layer.data[loop.index].uv=((along-lo)/(hi-lo), (index+.009+.982*z/3)/4)
