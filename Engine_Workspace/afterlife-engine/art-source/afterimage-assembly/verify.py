"""Run with the saved D189 blend open in background; checks images and renders six review views."""
from pathlib import Path
import bpy
p=Path(bpy.data.filepath).parent
s=bpy.context.scene
assert len([o for o in s.objects if o.type=='MESH' and o.name.startswith('BOOTH_')])==21
assert len([o for o in s.objects if o.type=='LIGHT'])==62
# All three bases must contact this single deck. The discontinued second row
# had separate drink roots and lights, so check for them independently.
from mathutils import Vector
def bounds(obj):
    pts = [obj.matrix_world @ Vector(p) for p in obj.bound_box]
    return [(min(p[k] for p in pts), max(p[k] for p in pts)) for k in range(3)]
backing = bounds(s.objects['Bottle niche rear'])
assert abs(backing[0][0]-13.830)<.002 and abs(backing[2][0]-.01)<.002 and abs(backing[2][1]-2.47)<.002
for prefix in ('L04_','L05_'):
    lights = [o for o in s.objects if o.type=='LIGHT' and o.name.startswith(prefix)]
    assert len(lights)==1
    lamp = lights[0]
    import json
    merge_spec=json.loads((p.parents[1]/'assets/pdr-fixed-lighting.json').read_text())
    target=next(r['intensity'] for r in merge_spec['merges'] if r['owner']==int(prefix[1:3]))
    assert lamp.data.type=='AREA' and abs(lamp['engine_rect_radiance_scale']-target)<.01
    assert abs(lamp.location.x-13.711)<.001 and abs(lamp.location.z-2.405)<.001
    assert abs(lamp.data.size-.046)<.001 and abs(lamp.data.size_y-1.84)<.001
for number,x,height,z,length,width in [(2,12.196407,3.069895,-6.718037,4.5509,.034),(3,12.091407,2.714585,-11.688037,4.5325,.034),(13,0,8.555,-8.25,26.8,.12),(18,0,3.305,-20.65,16,.14)]:
    lamp=next(o for o in s.objects if o.type=='LIGHT' and o.name.startswith(f'L{number:02d}_'))
    assert lamp.data.type=='AREA' and (lamp.location-Vector((x,-z,height))).length<.001
    assert abs(lamp.data.size-length)<.001 and abs(lamp.data.size_y-width)<.001
assert all(s.objects.get(key) for key in ('Afterimage wordmark','Shelf working light','BAR_WORK_SURFACE'))
assert not any(o.name.startswith(('SIGN_', 'WPANEL_', 'HTABLE_')) for o in s.objects)
assert all(s.objects.get(name) is None for name in ('Wrought east stair handrail','West stair wall handrail'))
east_stair=s.objects['STAIR_E']
assert len(east_stair.data.polygons)>0
assert all(east_stair.material_slots[f.material_index].material.name.split('.')[0]!='WB015_M_CHROME' for f in east_stair.data.polygons)
platform = bounds(s.objects['Portrait lounge plinth'])
assert abs(platform[2][1] - .144) < .0002
assert not any('BOOTH_F2' in obj.name for obj in s.objects)
# v3: the three entrance/foyer bays now use the SAME refit module as the hall.
# The old Foyer donor was 2.457 x 3.118 x 1.483 m with a 1.487 m privacy screen;
# the refit is 2.556 x 2.837 m with a 1.192 m low glazed rail.  It still has to
# sit entirely on the .144 m portrait-lounge plinth and keep its lamp on the lens.
for name in ('BOOTH_F11','BOOTH_F12','BOOTH_F13'):
    booth = bounds(s.objects[name])
    assert abs(booth[1][1]-booth[1][0]-2.837)<.02,('foyer along-wall width',name,booth[1])
    assert abs(booth[0][1]-booth[0][0]-2.556)<.02,('foyer depth',name,booth[0])
    assert abs(booth[2][0] - platform[2][1]) < .001,('foyer must sit on the plinth',name,booth[2])
    assert abs(booth[2][1] - (platform[2][1]+1.192)) < .01,('low glazing height',name,booth[2])
    assert all(platform[k][0] <= booth[k][0] and booth[k][1] <= platform[k][1] for k in (0,1)), \
        ('foyer overhangs the plinth',name,booth,platform)
    fixture=s.objects[name]
    tabletop=fixture.matrix_world @ Vector((1.34,1.30,.690))
    lamp=s.objects[name+' · Opal table lamp']
    lamp_target=fixture.matrix_world @ Vector((1.53,1.54,.910))
    assert (lamp.matrix_world.translation-lamp_target).length < .001,('lamp off lens',name)
    for vessel in ('COUPE','TUMBLER'):
        glass = bounds(s.objects['DRINK_'+name+'_'+vessel+'_GLASS'])
        assert abs(glass[2][0] - tabletop.z) < .002,('glass off stone top',name,vessel)
        for x in glass[0]:
            for y in glass[1]:
                assert ((x-tabletop.x)**2+(y-tabletop.y)**2)**.5<.495, \
                    ('glass outside the 1.0 m table',name,vessel,x,y)
    assert s.objects[name+' · Opal table lamp'].type == 'LIGHT'
# D189 stage-side refit v3: all thirteen ground-floor bays bind one reusable,
# symmetric horseshoe module; each round table/lamp is independent at the
# identical root transform.  Heights are unchanged (seat .504 m, back 1.063 m,
# glazing 1.192 m), while the plan grew to 2.556 x 2.754 m so both arms are
# equally long and the sofa reads at full booth scale.  The 1.0 m table keeps
# its original local centre, so the baked drink roots stay on the stone top.
stage_codes=['D'+side+str(i) for side in ('E','W') for i in range(1,6)]
foyer_codes=['F11','F12','F13']
refit_codes=foyer_codes+stage_codes
assert sorted(o.name for o in s.objects if o.type=='MESH' and o.name.startswith('SSB_TABLE_')) \
       == sorted('SSB_TABLE_'+c for c in refit_codes)
# glTF import splits vertices per material primitive, so the imported counts
# differ from the pre-export build report.  Sharing the exact same datablock is
# the stronger check: all thirteen roots are one editable template.
module_data=s.objects['D189 Stage Side Booth Module'].data
table_data=s.objects['D189 Stage Side Booth Table'].data
for code in refit_codes:
    booth=s.objects['BOOTH_'+code]
    table=s.objects['SSB_TABLE_'+code]
    assert booth.data is module_data,(code,'module mesh must share the reusable template')
    assert table.data is table_data,(code,'table mesh must share the independent template')
    assert (booth.matrix_world.translation-table.matrix_world.translation).length<.001
    assert all(abs(a-b)<1e-6 for row_a,row_b in zip(booth.matrix_world,table.matrix_world)
               for a,b in zip(row_a,row_b)),(code,'root transform')
# v2 regression: the right wing used to stop ~1 m early, so the highest local
# X reached by the two halves of the plan differed by ~1 m.  On the symmetric
# horseshoe they must coincide.  This assertion fails on the v1 donor.
mid_plan=1.38
low_arm=max(v.co.x for v in module_data.vertices if v.co.y<mid_plan)
high_arm=max(v.co.x for v in module_data.vertices if v.co.y>mid_plan)
assert abs(low_arm-high_arm)<.02,('asymmetric U arms',low_arm,high_arm)
box=bounds(s.objects['BOOTH_DW1'])
assert 2.54<box[0][1]-box[0][0]<2.58,('enlarged aisle-facing depth',box[0])
# The carcass rails overhang the nominal 2.55 m footprint by ~37 mm, so the
# true bounding box is 2.627 m * 1.08 = 2.837 m.
assert 2.82<box[1][1]-box[1][0]<2.86,('enlarged along-wall width',box[1])
assert abs(box[2][1]-1.196)<.01,('glazing height must stay human-scale',box[2])
# Enlarging the plan must not close the gaps between adjacent bays, on the
# dance-floor runs or on the three entrance bays on the portrait-lounge plinth.
for side in ('W','E'):
    ordered=[bounds(s.objects['BOOTH_D'+side+str(i)]) for i in range(1,6)]
    ordered.sort(key=lambda b:b[1][0])
    for a,b in zip(ordered,ordered[1:]):
        assert b[1][0]-a[1][1]>0,('adjacent bays overlap',side,a[1],b[1])
foyer_bays=sorted(bounds(s.objects['BOOTH_'+c]) for c in foyer_codes)
for a,b in zip(foyer_bays,foyer_bays[1:]):
    assert b[1][0]-a[1][1]>0,('adjacent entrance bays overlap',a[1],b[1])
# The 1.0 m table kept its original local centre; both baked drink roots must
# still land inside the stone top (radius .495 m), including the .22 m Foyer
# tableShift that only ever moved the drink roots.
for code in refit_codes:
    booth=s.objects['BOOTH_'+code]
    inv=booth.matrix_world.inverted()
    for vessel in ('COUPE','TUMBLER'):
        loc=inv@s.objects['DRINK_BOOTH_'+code+'_'+vessel].matrix_world.translation
        assert ((loc.x-1.34)**2+(loc.y-1.30)**2)**.5<.47,(code,vessel,'off the table')
assert all(im.packed_file for im in bpy.data.images if im.filepath)
stone=bpy.data.materials['Rear terrazzo']
normal=next(n for n in stone.node_tree.nodes if n.type=='NORMAL_MAP')
assert abs(normal.inputs['Strength'].default_value-.46)<1e-6
tile=bpy.data.objects['Garnet glazed running bond']
iron=bpy.data.materials['Rear garnet · iron-red bar apron']
hits=0
for face in tile.data.polygons:
    point=tile.matrix_world @ face.center
    expected=point.x>7 and point.z<.02
    assert (tile.material_slots[face.material_index].material==iron)==expected
    hits+=int(expected)
assert hits==696
assert bounds(s.objects['STAIR_W'])[1][0] - platform[1][1] > 3.59
print('Validated thirteen ground-floor refit booths (10 dance-floor + 3 entrance) sharing '
      f'one editable module ({len(module_data.vertices)} verts) and one independent table template '
      f'({len(table_data.vertices)} verts); symmetric U arms, plinth fit, 26 drink roots on stone, '
      '696 bar-apron faces and terrazzo normal strength',flush=True)
for cam,label in [('redesign-hall','舞台前'),('design-bar','前厅吧台'),('gallery-wall-wash','二层回廊'),('seating-foyer-entry','前厅卡座'),('vip-e2','二层观演窗'),('vip-e2-stage-sightline','包厢望向舞台')]:
    s.camera=bpy.data.objects['Review · '+cam]
    s.render.resolution_percentage=75
    s.cycles.samples=12
    s.render.image_settings.file_format='JPEG'
    s.render.image_settings.quality=93
    s.render.filepath=str(p/(label+'.jpg'))
    bpy.ops.render.render(write_still=True)
