"""Physical 2.4-metre repeat for the three largest eye-level / grazing surfaces."""
import math
import numpy as np
from sapphire_surfaces import sample


def large_finishes(finish, fields, gallery_timber):
    size = 2048
    v, u = np.mgrid[0:size,0:size].astype(np.float32)/size
    noise = fields(size, 49281)
    def tint(value, rgb):
        return value[...,None]*np.asarray(rgb, dtype=np.float32)
    def lines(cycles):
        return abs(cycles-np.rint(cycles))
    grit = np.random.default_rng(331).normal(0,1,u.shape).astype(np.float32)
    cloud = noise(7,9)*.51+noise(34,29)*.31+noise(87,102)*.18
    # Two staggered courses of semi-polished dark architectural marble/limestone
    # (Black Sapphire standard: distinct polished specularity + crisp grout bevels + calcite veins).
    col = u * 3.0 + np.floor(v * 2.0) * 0.5
    joint = np.minimum(lines(col) * 0.8, lines(v * 2.0) * 1.2)
    grout = np.clip(1.0 - joint / 0.0038, 0.0, 1.0)
    grout_bevel = np.exp(-((joint - 0.0055) / 0.0024) ** 2)
    # Per-slab tonal & polish variation so large stone tiles read individually in grazing light
    slab_id = (np.floor(col).astype(int) % 3) + 3 * (np.floor(v * 2.0).astype(int) % 2)
    slab_tone = np.array((-0.055, 0.042, -0.018, 0.036, -0.045, 0.025), np.float32)[slab_id]
    slab_polish = np.array((-0.035, 0.028, -0.012, 0.022, -0.028, 0.018), np.float32)[slab_id]
    pore = np.clip((noise(410, 390) + 0.28 * noise(61, 74) - 0.54) * 3.0, 0.0, 1.0)
    micro_scratch = np.clip((noise(190, 28) + noise(34, 210)) * 0.5 - 0.52, 0.0, 1.0)
    grain = 0.94 + slab_tone + 0.145 * cloud + 0.022 * grit - 0.15 * pore - 0.34 * grout + 0.035 * grout_bevel
    vein_primary = np.exp(-((noise(9, 8) + 0.24 * noise(33, 37) + 0.12 * noise(103, 141) - 0.22) / 0.024) ** 2)
    vein_fine = np.exp(-((noise(19, 15) + 0.18 * noise(67, 79) + 0.15) / 0.014) ** 2) * 0.55
    calcite = np.clip(vein_primary + vein_fine, 0.0, 1.0) * (1.0 - grout)
    floor = tint(grain, (84, 72, 62)) + tint(calcite, (24, 19, 12))
    # Polish roughness 0.16-0.31 catches realistic local warm reflections from chandelier & cove!
    floor_rough = np.clip(0.225 + slab_polish + 0.055 * cloud + 0.08 * micro_scratch
                          + 0.36 * grout + 0.14 * pore - 0.045 * calcite, 0.14, 0.68)
    floor_height = (0.00032 * cloud + 0.000045 * grit - 0.00055 * pore
                    - 0.00240 * grout + 0.00022 * grout_bevel + 0.00014 * calcite)
    suite_floor_mat = finish('lounge limestone', floor, floor_rough, floor_height, 2.4, 2.4,
                             floor * np.array((0.68, 0.58, 0.45), np.float32))
    sf_bs = suite_floor_mat.node_tree.nodes.get('Principled BSDF')
    sf_bs.inputs['IOR'].default_value = 1.54
    sf_bs.inputs['Specular IOR Level'].default_value = 0.50
    sf_bs.inputs['Coat Weight'].default_value = 0.36
    sf_bs.inputs['Coat Roughness'].default_value = 0.14
    mats = {'suite_floor': suite_floor_mat}
    # Colour variation from the source stone, overlaid with newly sampled inclusions and fractures.
    field = sample('stone', u * 2, v * 2).astype(np.float32)
    sediment = noise(41, 67) * 0.58 + noise(155, 203) * 0.42
    micro_strata = noise(190, 340) * 0.6 + noise(360, 180) * 0.4
    faults = lines(v * 3 + u * 1.6 + 0.41 * noise(7, 9) + 0.115 * noise(27, 34) + 0.025 * noise(100, 110))
    vein = np.exp(-(faults / 0.014) ** 2) * (0.55 + 0.45 * cloud)
    slate = field * 1.15 + tint(sediment, (14, 16, 14)) + tint(micro_strata, (6, 7, 6)) + tint(vein, (44, 40, 28)) + tint(grit, (1.8, 2.0, 1.8))
    slate_mat = finish('vein cut green slate', slate,
                       np.clip(0.36 + 0.075 * sediment + 0.04 * micro_strata - 0.12 * vein, 0.20, 0.58),
                       0.00065 * sediment + 0.00030 * micro_strata + 0.00028 * vein + 0.000045 * grit,
                       2.4, 2.4, slate * np.array((0.82, 0.76, 0.60), np.float32))
    sl_bs = slate_mat.node_tree.nodes.get('Principled BSDF')
    sl_bs.inputs['IOR'].default_value = 1.53
    sl_bs.inputs['Specular IOR Level'].default_value = 0.50
    mats['suite_wall'] = slate_mat
    # Plank repeat and pore normals share UV0. The fixed-light atlas keeps its installed layout on UV1.
    course=np.floor(v*10).astype(int)
    # Each 240 mm course has its own butt locations and tone. Keep neighbouring
    # joints apart, and make the pattern wrap across the two edges of the repeat.
    offsets=np.array((.08,.47,.19,.72,.38,.05,.59,.27,.79,.43),np.float32)
    lengths=np.array((.63,.57,.71,.52,.69,.62,.53,.73,.55,.66),np.float32)
    cut=(u-offsets[course])%1
    length=lengths[course]
    end_dist=2.4*np.minimum(np.minimum(cut,1-cut),abs(cut-length))
    board=course*2+(cut>length)
    rng=np.random.default_rng(1489)
    board_tone=rng.uniform(-.086,.091,20).astype(np.float32)[board]
    growth_phase=rng.uniform(0,1,20).astype(np.float32)[board]
    # Growth lines bend around burls in individual boards. Periodic distance keeps the tile seam closed.
    burl=np.zeros_like(u)
    heart=np.zeros_like(u)
    for cx,cy,sx,sy in ((.19,.197,.118,.027),(.69,.684,.091,.023),(.81,.427,.153,.034)):
        du=(u-cx+.5)%1-.5
        dv=(v-cy+.5)%1-.5
        r2=(du/sx)**2+(dv/sy)**2
        envelope=np.exp(-r2)
        burl+=2.3*envelope*np.tanh(dv/sy*2)
        heart+=envelope*np.exp(-r2*4)
    warp=.65*noise(4,14)+.14*noise(17,36)+burl+growth_phase
    rings=.5+.5*np.cos(math.tau*(v*51+warp))
    fibers=noise(13,395)
    open_pores=np.clip((noise(69,690)+.25*fibers-.25)*1.35,0,1)
    seams=np.minimum(lines(v*10)*.24,end_dist)
    seam=np.clip(1-seams/.0023,0,1)
    bevel=np.exp(-((seams-.0030)/.0012)**2)
    # Retain a little of the photographed growth figure, then establish the
    # cut, colour and pore structure independently for each sawn piece.
    wood=sample('wood',u*2+.37*board,v*4+.41*board).astype(np.float32)
    reference=wood@np.array([.2126,.7152,.0722],np.float32)
    figure=np.clip((reference-55)/90,-.65,.65)
    body=1+board_tone+.17*figure+.077*(rings-.5)+.084*fibers-.17*open_pores-.16*heart
    wood=tint(body*(1-.41*seam+.052*bevel),(96,73,51))+tint(board_tone,(15,2,-8))
    # Sealed growth bands and dense latewood catch a long grazing highlight.
    # Exposed earlywood vessels and the recessed butt joints scatter it.
    rubbed = np.clip(0.48 + 0.58 * noise(17, 42) + 0.22 * figure + 0.34 * rings, 0, 1)
    oil = np.clip(0.355 - 0.145 * rubbed + 0.045 * fibers + 0.135 * open_pores + 0.22 * seam - 0.065 * bevel, 0.19, 0.66)
    timber = finish('sawn smoked oak', wood, oil,
              0.00018 * rings + 0.00024 * fibers - 0.00052 * open_pores - 0.00245 * seam + 0.00024 * bevel,
              2.4, 2.4, wood * 0.68)
    old_bs = gallery_timber.node_tree.nodes.get('Principled BSDF')
    native = old_bs.inputs['Emission Color'].links[0].from_node.image
    nodes, links = timber.node_tree.nodes, timber.node_tree.links
    bs = nodes.get('Principled BSDF')
    tex = bs.inputs['Emission Color'].links[0].from_node
    tex.image = native
    coord = nodes.new('ShaderNodeUVMap')
    coord.uv_map = 'InstalledLight'
    links.new(coord.outputs['UV'], tex.inputs['Vector'])
    bs.inputs['IOR'].default_value = 1.50
    bs.inputs['Specular IOR Level'].default_value = 0.50
    bs.inputs['Coat Weight'].default_value = 0.20
    bs.inputs['Coat Roughness'].default_value = 0.18
    bs.inputs['Emission Strength'].default_value = 0.45
    mats['timber']=timber
    return mats
