"""Leather, local fixed illumination and mineral surfaces for the eight suites."""
import numpy as np
from sapphire_surfaces import sample
from suite_plan import BACK_PROFILE, SEAT_PROFILE, CHAIR_BACK_PROFILE, CHAIR_SEAT_PROFILE


def lounge_materials(finish, layer, u, v, grain):
    def rgb(field, color):
        return field[..., None] * np.asarray(color)
    mats = {}
    # High-frequency leather/velvet micro-grain & tension creases (Black Sapphire & Heavy Hearts standard:
    # 30cm-scale micro-grain + deep directional tension wrinkles + distinct polished vs matte roughness).
    pores = .40*layer(256,268) + .32*layer(144,158) + .28*layer(68,74)
    fold = layer(11,16)
    tension = np.exp(-np.abs(np.sin(2*np.pi*(9*v + .55*layer(5,8) + .22*u))) * 14.0)
    velvet_nap = .58*layer(192,216) + .42*layer(360,340)
    velvet_crush = .55*layer(10,14) + .45*layer(26,31)

    for palette_id, dye, velvet_dye, sheen_rgb in [
        ('claret', (126, 36, 36), (118, 22, 30), (.42, .11, .14)),
        ('teal',   (34, 88, 86),  (22, 80, 78),  (.12, .34, .33)),
    ]:
        color = rgb(.96 + .18*pores + .07*fold - .08*tension, dye)
        rough = np.clip(.34 + .18*pores + .08*fold + .10*tension, .20, .66)
        hide_mat = finish('lounge '+palette_id+' hide', color, rough,
                          .00125*pores + .00065*fold - .00110*tension, .55, .55,
                          color * np.array((.76, .68, .62)))
        bs_h = hide_mat.node_tree.nodes.get('Principled BSDF')
        bs_h.inputs['Coat Weight'].default_value = .14
        bs_h.inputs['Coat Roughness'].default_value = .24
        mats[palette_id] = hide_mat

        # Channelled banquette back/seat leather
        for part, profile in [('back', BACK_PROFILE), ('seat', SEAT_PROFILE)]:
            shape = np.asarray(profile)
            t = v * len(profile)
            j = t.astype(int) % len(profile); k = (j + 1) % len(profile)
            blend = t - np.floor(t)
            q = shape[j, 0] * (1. - blend) + shape[k, 0] * blend
            h = shape[j, 1] * (1. - blend) + shape[k, 1] * blend
            tangents = np.roll(shape, -1, axis=0) - np.roll(shape, 1, axis=0)
            orient = 1 if part == 'back' else -1
            normals = orient * np.column_stack((-tangents[:, 1], tangents[:, 0]))
            normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1.e-7)
            nq = normals[j, 0] * (1 - blend) + normals[k, 0] * blend
            nz = normals[j, 1] * (1 - blend) + normals[k, 1] * blend
            slope = np.zeros_like(t); ao = np.ones_like(t)
            if part == 'back':
                phase = 4 * u - np.round(4 * u)
                crease = np.exp(-(phase / .155) ** 2)
                rel = np.clip((h - .40) / .92, 0, 1)
                amplitude = .050 * (.26 + .74 * np.sin(np.pi * rel) ** .55) * (q > 0)
                slope = amplitude * 2 * phase * crease / (.192 * .155 ** 2)
                ao *= 1 - .49 * crease * np.clip(nq * 1.5, 0, 1)
                ao *= .73 + .27 * np.clip((h - .44) / .46, 0, 1)
            else:
                edge = np.minimum(u, 1 - u)
                ao *= .73 + .27 * (1 - np.exp(-edge / .043))
                ao *= .59 + .41 * np.clip((q - .14) / .24, 0, 1)
            nt = -slope * nq
            norm = np.maximum(np.sqrt(nt * nt + nq * nq + nz * nz), .00001)
            nt /= norm; nq /= norm; nz /= norm
            key = np.maximum(0., .70 * nt + .42 * nq + .58 * nz)
            fill = np.maximum(0., -.44 * nt + .50 * nq + .74 * nz)
            sheen = np.maximum(0., .57 * nt + .67 * nq + .47 * nz) ** 13
            shade = ao * (.26 + .96 * key + .29 * fill)
            refined = rgb(.94 + .09 * pores + .04 * fold - .05 * tension, dye)
            incident = refined * shade[..., None] * np.asarray((.84, .75, .68))
            incident += rgb(sheen * ao, (48, 36, 26))
            mats[palette_id + '_' + part] = finish(
                'lounge ' + palette_id + ' ' + part + ' leather',
                refined, np.clip(.34 + .12 * pores + .08 * tension, .22, .58),
                .00085 * pores + .00042 * fold - .00072 * tension, .768, .96, incident)

        # Swivel lounge chairs: rich fluted velvet upholstery (aligned with velvet_clean_01_30 & reference renders).
        # No baked directional shadows on seat/back UV space (fixes the dark circular seam artifact on the seat cap!).
        for part in ('chair_back', 'chair_seat', 'arm'):
            if part == 'chair_back':
                # 17-channel vertical flute ambient occlusion + crushed velvet pile nap
                flute_phase = 17.0 * u - np.round(17.0 * u)
                seam_ao = 1.0 - 0.56 * np.exp(-(flute_phase / 0.14) ** 2)
                crown_lift = 0.88 + 0.22 * np.sin(np.pi * np.clip(v, 0.0, 1.0))
                hide = rgb((0.92 + 0.14 * velvet_nap + 0.10 * velvet_crush) * seam_ao * crown_lift, velvet_dye)
                rough = np.clip(0.68 + 0.16 * velvet_crush - 0.10 * velvet_nap + 0.12 * (1.0 - seam_ao), 0.48, 0.90)
                h_map = 0.00065 * velvet_nap + 0.00045 * velvet_crush - 0.0018 * np.exp(-(flute_phase / 0.15) ** 2)
                lighting = hide * np.array((0.52, 0.46, 0.41))
            elif part == 'chair_seat':
                # Continuous seamless velvet seat with subtle radial sitting dimple & zero cap discontinuity
                press = np.exp(-((v - 0.5) / 0.35) ** 2) * 0.06
                hide = rgb(0.95 + 0.13 * velvet_nap + 0.11 * velvet_crush - press, velvet_dye)
                rough = np.clip(0.66 + 0.15 * velvet_crush - 0.10 * velvet_nap - 0.06 * press, 0.46, 0.88)
                h_map = 0.00058 * velvet_nap + 0.00042 * velvet_crush - 0.00055 * tension
                lighting = hide * np.array((0.56, 0.49, 0.43))
            else:
                q = u * 1.15 - .16
                crown = np.interp(q, [-.16, -.05, .04, .18, .32, .54, .77, .90, .95],
                                  [1.18, 1.25, 1.25, 1.15, 1.00, .89, .81, .75, .64])
                drop = crown - v * 1.36
                piping = np.exp(-((drop - .036) / .014) ** 2)
                shade = .51 + .38 * v + .46 * np.exp(-(drop / .09) ** 2) - .20 * piping
                sheen = .33 * np.exp(-((drop - .008) / .033) ** 2)
                hide = rgb(.95 + .09 * pores + .04 * fold, dye)
                rough = np.clip(.36 + .10 * pores, .24, .58)
                h_map = .00072 * pores + .00038 * fold
                lighting = hide * shade[..., None] * np.array((.84, .76, .68)) + rgb(sheen, (46, 38, 28))

            c_mat = finish('lounge ' + palette_id + ' ' + part + ' hide',
                           hide, rough, h_map, .78, .89, lighting)
            if part in ('chair_back', 'chair_seat'):
                c_bs = c_mat.node_tree.nodes.get('Principled BSDF')
                c_bs.inputs['Sheen Weight'].default_value = 0.78
                c_bs.inputs['Sheen Tint'].default_value = (*sheen_rgb, 1.0)
                c_bs.inputs['Sheen Roughness'].default_value = 0.44
                c_bs.inputs['Specular IOR Level'].default_value = 0.24
            mats[palette_id + '_' + part] = c_mat
    vein = abs(np.sin(2*np.pi*(v*2.7-u*1.25+.18*layer(5,7)+.09*layer(14,16))))
    thread = np.exp(-vein*27)
    stone = .92+.16*layer(15,20)+.12*layer(76,82)+.067*grain
    from suite_media_finishes import suite_media_materials
    polish=layer(29,47)
    oak=.90+.10*layer(94,5)+.035*layer(208,13)
    oil=layer(58,4)
    mats.update(suite_media_materials(stone,thread,polish,oak,oil))
    return mats
