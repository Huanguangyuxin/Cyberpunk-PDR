"""Original AFTERIMAGE ring finishes and four private listening rooms, in Blender metres."""
import math
import random
import re
from collections import defaultdict

import bpy
import numpy as np
from mathutils import Vector

from corridor_wall_panels import wall_light_uv
from gallery_front import fit_front
from gallery_glazing import WEST_PLANTS, EAST_PLANTS, append_existing_bay_panes, fit_display_returns
from suite_lounges import fit_lounges
from suite_mesh import Loft
from club_casino import fit_casino
from gallery_lighting import SIDE_STONES, floor_atlas_uv, cove, fixture
from sapphire_surfaces import fit_ring_floor, sample
from gallery_planting import plant, planted_bay
from corridor_finish import cassette, stage_passage
from hands_gallery import design_wall, floor_uv, gallery_finishes, quilt, rock_wall, surface
from vip_door_cyber_hardware import install_vip_door_hardware

WEST_DOORS = {'W04': (4.8, 7.2), 'W01': (27.0, 29.4)}
EAST_DOORS = {'E01': (25.2, 27.6), 'E04': (40.2, 42.6)}
ROOM_HEAD = 2.32


def stretches(lo, hi, cuts):
    """Return positive intervals between sorted, disjoint openings."""
    for start, end in sorted(cuts):
        if start > lo:
            yield lo, start
        lo = max(lo, end)
    if hi > lo:
        yield lo, hi


def finish_set(material, write_image, maps):
    rng = np.random.default_rng(18904)
    n = 1024
    v, u = np.mgrid[0:n, 0:n].astype(np.float32) / n
    grain = rng.normal(0, 1, (n, n)).astype(np.float32)
    # Avoid the visible sinusoidal grid on the large corridor panels.
    cloud = sum(np.roll(grain, (dy, dx), axis=(0,1))
                for dy, dx in ((0,0),(1,3),(3,-2),(-2,2),(-3,-1))) / 3.0
    ridges = np.sin(2*np.pi*(u*89 + np.sin(v*2*np.pi)*.16 + cloud*.11))
    pores = rng.random((n, n)) < .09
    chip = rng.random((n, n))
    bands = np.cos(2*np.pi*u*172) * np.cos(2*np.pi*v*224)
    stone_height = cloud*.8 + grain*.45 - pores*3.4
    swatches = {
        'stone': ((84, 75, 65), stone_height*2, .69, 0, .31),
        'ebony': ((64, 47, 36), ridges*6 + cloud + grain*1.6, .50, 0, .22),
        'aggregate': ((87, 78, 68), cloud*2 + grain*3 + (chip > .985)*50 - (chip < .05)*22, .45, 0, .19),
        'wool': ((63, 56, 50), bands*9 + np.cos(2*np.pi*u*40)*7 + grain*2, .83, 0, .16),
        'leather': ((118, 49, 40), cloud*2 + grain*4 - pores*5, .53, 0, .31),
        'copper': ((124, 84, 50), np.sin(2*np.pi*v*177)*4 + grain*2 - (cloud < -.66)*3, .41, .83, .24),
    }
    finishes = {}
    for tag, (color, detail, rough, metal, fill) in swatches.items():
        rgb = np.clip(detail[:, :, None] + np.array(color), 0, 255).astype(np.uint8)
        if tag=='copper':
            rgb=np.clip(sample('bronze',u*2,v*2)*np.array((.89,.82,.70)),0,255).astype(np.uint8)
            detail=(rgb[:,:,0].astype(float)-rgb[:,:,0].mean())*.40
        rgb_name = f'VIP {tag} base'
        maps[rgb_name] = write_image(rgb_name, rgb)
        mat = material(f'VIP {tag}', color, rough, metal, texture=rgb_name)
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links
        bsdf = nodes.get('Principled BSDF')
        color_node = next(node for node in nodes if node.type == 'TEX_IMAGE')
        links.new(color_node.outputs['Color'], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = fill
        # Maintain a distinct, subtle tangent normal and surface variation.
        height = stone_height if tag == 'stone' else detail
        dx = (np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)) * .004
        dy = (np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)) * .004
        norm = np.dstack((-dx, -dy, np.ones_like(dx)))
        norm /= np.linalg.norm(norm, axis=2, keepdims=True)
        surface_variation = cloud*.014 - (.028 if tag=='stone' else .016)*(chip>.94)
        roughness = np.clip((rough + surface_variation) * 255, 0, 255)
        packed = np.dstack((np.full_like(roughness, 255), roughness, np.full_like(roughness, metal*255)))
        for suffix, values in (
            ('normal', (norm*.5+.5)*255), ('surface', packed),
        ):
            image = write_image(f'VIP {tag} {suffix}', values.astype(np.uint8))
            image.colorspace_settings.name = 'Non-Color'
            node = nodes.new('ShaderNodeTexImage')
            node.image = image
            if suffix == 'normal':
                normal = nodes.new('ShaderNodeNormalMap')
                links.new(node.outputs['Color'], normal.inputs['Color'])
                links.new(normal.outputs['Normal'], bsdf.inputs['Normal'])
            else:
                channels = nodes.new('ShaderNodeSeparateColor')
                links.new(node.outputs['Color'], channels.inputs['Color'])
                links.new(channels.outputs['Green'], bsdf.inputs['Roughness'])
                links.new(channels.outputs['Blue'], bsdf.inputs['Metallic'])
        finishes[tag] = mat

    stone_light = finishes['stone'].copy()
    stone_light.name = 'VIP raked stone'
    stone_light.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value = .47
    finishes['stone_light'] = stone_light
    for tag, color, rough, metal, glow in (
        ('gun', (.10, .105, .12), .48, .65, .14),
        ('garnet', (.24, .048, .040), .61, .18, .21),
        ('acoustic_face', (.081, .070, .059), .76, .41, .16),
        ('soil', (.053, .034, .020), .89, .0, .10),
        ('leaf_dark', (.024, .095, .033), .50, .0, .36),
        ('leaf_light', (.109, .225, .056), .42, .0, .32),
    ):
        mat = material(f'VIP {tag}', color, rough, metal)
        bsdf = mat.node_tree.nodes.get('Principled BSDF')
        bsdf.inputs['Emission Color'].default_value = (*color, 1)
        bsdf.inputs['Emission Strength'].default_value = glow
        finishes[tag] = mat
    decanter=material('VIP tobacco glazed ceramic',(.22,.075,.023),.22,.24)
    glaze=decanter.node_tree.nodes.get('Principled BSDF')
    glaze.inputs['Coat Weight'].default_value=.66
    glaze.inputs['Emission Color'].default_value=(.068,.026,.009,1.)
    glaze.inputs['Emission Strength'].default_value=.32
    finishes['decanter']=decanter
    finishes['warm'] = material('VIP champagne opal', (.03, .02, .01), emission=(1,.59,.29), strength=2.3)
    finishes['grow'] = material('VIP botanical lens', (.03,.04,.03), emission=(.88,.95,.76), strength=1.65)
    finishes['cyan'] = material('VIP cyan diode', (.02, .03, .03), emission=(.07,.76,.80), strength=1.35)
    finishes['screen'] = material('VIP recessed screen glass', (.013,.035,.048), .27, .11)
    bsdf = finishes['screen'].node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Emission Color'].default_value = (.009,.026,.039,1)
    bsdf.inputs['Emission Strength'].default_value = .33
    art, relief = gallery_finishes(material, write_image, maps)
    finishes.update(art)
    return finishes, relief


def add_fitout(*, box, merged, materials, collection, all_names, relief, solids):

    def block(name, a, b, finish, solid=False, bevel=0):
        obj = box('P2R_VIP_' + name, a, b, materials[finish], solid=solid)
        if bevel:
            # _assemble gives each face its own vertices to preserve flat UVs.
            # Weld those vertices before rounding the installed edge.
            import bmesh
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.00001)
            bm.to_mesh(obj.data)
            bm.free()
            obj.data.update()
            modifier = obj.modifiers.new('Rounded edge', 'BEVEL')
            modifier.width = bevel
            modifier.segments = 4
            modifier.harden_normals = True
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_apply(modifier=modifier.name)
            # Project newly created bevel loops on their dominant face plane.
            # Interpolated face-corner UVs otherwise collapse on some bevels.
            uv = obj.data.uv_layers.active
            for polygon in obj.data.polygons:
                nx, ny, nz = polygon.normal
                if abs(nx) >= max(abs(ny), abs(nz)):
                    axis_u, axis_v, sign = 1, 2, math.copysign(1, nx)
                elif abs(ny) >= abs(nz):
                    axis_u, axis_v, sign = 0, 2, -math.copysign(1, ny)
                else:
                    axis_u, axis_v, sign = 0, 1, math.copysign(1, nz)
                for loop in polygon.loop_indices:
                    co = obj.data.vertices[obj.data.loops[loop].vertex_index].co
                    uv.data[loop].uv = (sign * co[axis_u] / 2, co[axis_v] / 2)
        if finish in ('ring_limestone','ring_walnut'):
            wall_light_uv(obj,name[0])
        return obj

    def parts(name, pieces, finish, solid=False):
        return merged('P2R_VIP_' + name, pieces, materials[finish], solid=solid)

    def lettering(name, text, location, rotation, size, finish):
        data = bpy.data.curves.new('VIP inscription ' + name, 'FONT')
        data.body, data.align_x, data.size, data.extrude = text, 'CENTER', size, .0006
        obj = bpy.data.objects.new('P2R_VIP_' + name, data)
        collection.objects.link(obj)
        obj.location, obj.rotation_euler = location, rotation
        data.materials.append(materials[finish])
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.convert(target='MESH')
        # Project the thickness of extruded letters on its own plane as well.
        mesh = obj.data
        uv = mesh.uv_layers.active or mesh.uv_layers.new(name='UVMap')
        for face in mesh.polygons:
            drop = max(range(3), key=lambda axis: abs(face.normal[axis]))
            u, v = [axis for axis in range(3) if axis != drop]
            for loop in face.loop_indices:
                point = mesh.vertices[mesh.loops[loop].vertex_index].co
                uv.data[loop].uv = (point[u], point[v])
        obj.select_set(False)
        all_names.append(obj.name)

    def foliage(name, x, depth, h, count, quarter_turn=False, scale=1.0):
        rng = random.Random(name)
        group = [([], []), ([], [])]
        for i in range(count):
            vertices, faces = group[i % 2]
            lateral, long = rng.uniform(-.054,.054), rng.uniform(-.22,.22)
            ox, oy = (long,lateral) if quarter_turn else (lateral,long)
            root = Vector((x+ox, depth+oy, h))
            angle = rng.uniform(0, math.tau)
            radial = Vector((math.cos(angle)*.58, math.sin(angle), 0))
            across = Vector((-radial.y*.66, radial.x, .13))
            length = rng.uniform(.21,.51)*scale
            size = rng.uniform(.031,.098)*scale
            start = len(vertices)
            for j in range(7):
                t = j/6
                mid = root + radial*length*.46*t**1.4 + Vector((0,0,length*(1.52*t-.57*t*t)))
                width = max(.002, math.sin(math.pi*t)**.78*size)
                vertices.extend([mid + across*width, mid + Vector((0,0,.015*math.sin(math.pi*t))), mid-across*width])
                if j:
                    a = start+3*(j-1)
                    faces.extend(((a,a+3,a+4,a+1),(a+1,a+4,a+5,a+2)))
        for i, (vertices, faces) in enumerate(group):
            key = 'P2R_VIP_' + name + f'_FOLIAGE_{i}'
            mesh = bpy.data.meshes.new(key)
            mesh.from_pydata(vertices, [], faces)
            mesh.update()
            uv = mesh.uv_layers.new()
            for poly in mesh.polygons:
                for loop, value in zip(poly.loop_indices, ((0,0),(0,1),(1,1),(1,0))):
                    uv.data[loop].uv = value
            mat = materials[('leaf_dark', 'leaf_light')[i]]
            mat.use_backface_culling = False
            mesh.materials.append(mat)
            obj = bpy.data.objects.new(key, mesh)
            collection.objects.link(obj)
            all_names.append(key)

    for side, doors, plants in ((-1, WEST_DOORS, WEST_PLANTS),(1, EAST_DOORS,EAST_PLANTS)):
        side_id = 'W' if side < 0 else 'E'

        def outer(key, xmin, xmax, d0, d1, h0, h1, finish, bevel=0):
            a,b = sorted((side*xmin, side*xmax))
            return block(side_id+'_'+key,(a,d0,h0),(b,d1,h1),finish,bevel=bevel)

        for name, (lo, hi) in doors.items():
            outer(name+'_LEFT_JAMB',17.535,17.93,lo-.095,lo+.052,.017,2.46,'copper')
            outer(name+'_RIGHT_JAMB',17.535,17.93,hi-.052,hi+.105,.017,2.46,'copper')
            outer(name+'_HEAD',17.535,17.94,lo+.052,hi-.052,2.308,2.46,'copper')
            for edge in (lo+.017, hi-.030):
                outer(name+f'_JAMB_LENS_{edge:.2f}',17.530,17.542,edge,edge+.014,.23,2.22,
                      'gallery_gold' if 'gallery_gold' in materials else 'warm')
            mid=(lo+hi)*.5
            for tag,a,b in (('LEFT',lo+.015,lo+.034),('RIGHT',hi-.034,hi-.015)):
                outer(name+'_DEEP_REVEAL_'+tag,17.935,18.164,a,b,.018,2.309,'ebony',.002)
            outer(name+'_DEEP_REVEAL_HEAD',17.942,18.163,lo+.034,hi-.034,2.308,2.326,'ebony',.002)
            for edge,x in enumerate((18.172,18.264)):
                outer(name+'_SILL_SEAL_'+str(edge),x,x+.006,lo,hi,.0124,.018,'ebony')
            # Each leaf is one closed rebated slab. Its stepped meeting edge
            # closes the sight line while leaving a physical running clearance.
            for index,(a,b) in enumerate(((lo-.024,mid),(mid,hi+.024))):
                key=name+f'_LEAF_{index}'
                if index==0:
                    profile=((18.188,a),(18.252,a),(18.252,mid+.010),(18.220,mid+.010),
                             (18.220,mid-.002),(18.188,mid-.002))
                else:
                    profile=((18.188,mid+.002),(18.218,mid+.002),(18.218,mid+.014),
                             (18.252,mid+.014),(18.252,b),(18.188,b))
                slab=Loft()
                slab.sweep([[(side*x,d,z) for x,d in profile] for z in (.016,2.316)])
                slab.smooth=[False]*len(slab.faces)
                slab.build('P2R_VIP_'+side_id+'_'+key,lambda x,d,z:(x,d,z),materials['ebony'],collection,all_names)
                for label,lower,upper,margin,finish in (
                    ('LOWER_INSERT',.71,1.02,.023,'acoustic_face'),
                    ('PANEL_SEAM',1.48,1.494,.035,'copper')):
                    skins=[]
                    for x0,x1 in ((18.184,18.1878),(18.2522,18.256)):
                        xa,xb=sorted((side*x0,side*x1))
                        skins.append(((xa,a+margin,lower),(xb,b-margin,upper)))
                    parts(side_id+'_'+key+'_'+label,skins,finish)
            install_vip_door_hardware(name, side, side_id, hi, materials, collection, all_names)
        cuts = list(doors.values()) + [(10.,12.4)] + list(plants)
        for index, (a,b) in enumerate(stretches(-3.56, 47.53, cuts)):
            def emit(key, setback, back, lo, hi, low, high, finish, bevel):
                outer(f'WALL_{index}_{key}',17.516+setback,17.526+back,
                      lo,hi,low,high,finish,bevel)
            cassette(emit,a,b)
        for run,(a,b) in enumerate(((.10,13.63),(16.78,44.18))):
            xa,xb=sorted((side*14.35,side*14.409))
            block(f'{side_id}_INNER_PANEL_{run}',(xa,a,1.067),
                  (xb,b,2.968),'ring_limestone',bevel=.002)
            block(f'{side_id}_INNER_WAINSCOT_{run}',(xa,a,.146),
                  (xb,b,1.055),'ring_walnut',bevel=.002)
            xc,xd=sorted((side*14.403,side*14.428))
            block(f'{side_id}_INNER_RAIL_{run}',(xc,a,1.052),
                  (xd,b,1.069),'copper',bevel=.002)
        outer('STAIR_SIGN_PLATE',17.495,17.555,9.03,9.81,1.72,2.13,'gun',.018)
        lettering(side_id+'_STAIR_WAYPOINT','02 / UP',(side*17.489,9.417,1.894),
                  (math.pi/2,0,-side*math.pi/2),.120,'warm')
        for i,(lo,hi) in enumerate(plants):
            key=f'PLANTER_{i}'
            outer(key+'_BED',17.68,18.01,lo+.022,hi-.022,.04,.32,'soil')
            outer(key+'_FRONT',17.55,17.70,lo+.028,hi-.028,.037,.344,'ebony',.014)
            outer(key+'_RIM',17.537,17.72,lo+.024,hi-.024,.331,.357,'copper',.008)
            outer(key+'_CANOPY',17.57,17.98,lo,hi,2.37,2.45,'gun',.016)
            outer(key+'_LENS',17.609,17.68,lo+.045,hi-.045,2.356,2.38,'grow',.004)
            outer(key+'_LENS_VISOR',17.584,17.607,lo+.037,hi-.037,2.337,2.390,'gun',.006)
            if hi-lo>1.60:
                x0,x1=sorted((side*17.165,side*17.57))
                block(side_id+'_'+key+'_BENCH_SOLID',(x0,lo+.053,.018),(x1,hi-.053,.40),
                      'acoustic_face',True,bevel=.035)
                outer(key+'_BACK',17.515,17.60,lo+.063,hi-.063,.425,.98,'upholstery',.026)
                quilt(side_id+'_'+key,(side*17.51,lo+.077,.438),(0,1,0),(-side,0,0),
                      hi-lo-.154,materials,collection,all_names)
            rock_wall(side_id+'_'+key,(side*17.91,(lo+hi)/2,.35),hi-lo-.04,2.015,
                      (-side,0,0),(0,1,0),materials,collection,all_names)
            planted_bay(side_id+'_'+key,lo,hi,side*17.80,.35,False,materials,collection,all_names,surface)
        # Gallery fields alternate with quiet bays and stop at the hall portals.
        for i,d in enumerate(SIDE_STONES):
            design_wall(side_id+f'_GALLERY_{i}',(side*14.45,d),(side,0,0),
                        (0,side,0),relief,materials,block,collection,all_names)
        for i,d in enumerate((4.05,27.14,38.45)):
            # Adjacent to the inner wall, out of every doorway and stair landing.
            cx=side*14.62
            key=side_id+f'_FLOOR_PALM_{i}'
            block(key+'_PLANTER',(cx-.236,d-.31,.017),(cx+.236,d+.31,.52),'acoustic_face',True,bevel=.075)
            block(key+'_LIP',(cx-.235,d-.307,.50),(cx+.235,d+.307,.544),'copper',bevel=.036)
            block(key+'_SOIL',(cx-.210,d-.281,.539),(cx+.210,d+.281,.554),'soil',bevel=.032)
            plant(key,cx,d,.55,False,1.28 if i==1 else 1.06,("ribbon","shield","fern")[i],materials,collection,all_names,surface)
        ceiling=block(side_id+'_SATIN_SOFFIT',(min(side*14.30,side*17.60),-.299,2.982),
                      (max(side*14.30,side*17.60),44.299,2.998),'soffit')
        floor_uv(ceiling,True,side*3.30,5.4,-14.30/3.30)
        for i,d in enumerate(np.arange(1.70,43.0,4.25)):
            fixture(side_id+'_COFFER_'+str(i),side*15.93,d,False,materials,collection,all_names,block,surface)
        for j,xc in enumerate((14.62,17.27)):
            cove(block,side_id+'_CEILING_COVE_'+str(j),side*xc,-.297,44.297,False)
    fit_ring_floor(materials,collection,all_names,surface,floor_atlas_uv)
    fit_front(block,materials,relief,collection,all_names)
    stage_passage(block, foliage, lettering, stretches, relief, materials, collection, all_names)

    def glass_box(name, lo, hi, finish, solid):
        return box(name, lo, hi, materials[finish], solid=solid)
    append_existing_bay_panes(glass_box)
    fit_display_returns(block)

    fit_casino(materials,collection,all_names,solids)
    fit_lounges({**WEST_DOORS, **EAST_DOORS}, block, parts, materials, collection, all_names, solids)


def batch_corridor_for_export(all_names, solids):
    """Keep the Blender source editable while limiting runtime draw calls."""
    group = defaultdict(list)
    for name in all_names:
        room = re.match(r'^P2R_VIP_([WE]0[1-4])_', name)
        if room:
            if name in solids or "_CAT_" in name or name.endswith(('_CUSHIONS','_CHANNEL_BACK')):
                continue
            obj=bpy.data.objects[name]
            group[room[1], 'INTERIOR', obj.data.materials[0].name].append(obj)
            continue
        if not name.startswith(('P2R_VIP_W_', 'P2R_VIP_E_', 'P2R_VIP_F_', 'P2R_VIP_R_')):
            continue
        if name in solids or '_LEAF_' in name or name.endswith(('_NUMBER','_TAG','_LABEL','_WAYPOINT')):
            continue
        obj = bpy.data.objects[name]
        side = name[8]
        axis, boundary = (0, 0.) if side in ('R','F') else (1, 22.65)
        center = sum(corner[axis] for corner in obj.bound_box) / 8
        zone = 'FRONT' if center < boundary else 'REAR'
        made_of = obj.data.materials[0].name
        group[side, zone, made_of].append(obj)
    for (side, zone, material), members in group.items():
        if len(members) < 2:
            continue
        originals = [obj.name for obj in members]
        bpy.ops.object.select_all(action='DESELECT')
        for obj in members:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = members[0]
        bpy.ops.object.convert(target='MESH')
        bpy.ops.object.join()
        result = bpy.context.view_layer.objects.active
        result.name = f'P2R_VIP_BATCH_{side}_{zone}_{material.replace("VIP ", "").upper()}'
        for name in originals:
            all_names.remove(name)
        all_names.append(result.name)
