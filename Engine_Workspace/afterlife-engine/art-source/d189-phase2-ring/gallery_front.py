"""Front cross-passage between street entrance and the AFTERIMAGE doors."""
from hands_gallery import design_wall, floor_uv, quilt, rock_wall, surface
from gallery_lighting import FRONT_STONES, atlas_floor, cove, fixture
from gallery_planting import planted_bay
from gallery_glazing import FRONT_PLANT_EXTENT
from street_door_materials import threshold_basalt

def fit_front(block, mats, relief, collection, names):
    def part(tag,x0,x1,y0,y1,h0,h1,mat,bevel=0,solid=False):
        return block('F_'+tag,(x0,y0,h0),(x1,y1,h1),mat,solid=solid,bevel=bevel)

    for j,x in enumerate(FRONT_STONES):
        design_wall('F_GALLERY_'+str(j),(x,-.498),(0,-1,0),(1,0,0),
                    relief,mats,block,collection,names)
    for side in (-1,1):
        a,b=sorted((side*2.60,side*14.27))
        part('INNER_LINER_'+str(side),a,b,-.466,-.427,.898,2.968,'ring_limestone',.002)
        part('INNER_DADO_'+str(side),a,b,-.472,-.427,.143,.882,'ring_walnut',.012)
        part('INNER_TRIM_'+str(side),a,b,-.479,-.427,.883,.901,'copper',.004)
        part('INNER_PLINTH_'+str(side),a,b,-.48,-.435,.025,.135,'gun',.008)
        low,high=sorted(side*v for v in FRONT_PLANT_EXTENT)
        for j,(l,r) in enumerate(((1.75,6.60),(10.1,17.49))):
            lo,hi=sorted((side*l,side*r))
            part(f'OUTER_DADO_{side}_{j}',lo,hi,-3.595,-3.452,.028,.876,'ring_walnut',.016)
            part(f'OUTER_TRIM_{side}_{j}',lo,hi,-3.463,-3.439,.865,.893,'copper',.008)
            part(f'SCREEN_{side}_{j}',lo,hi,-3.577,-3.468,.891,2.968,'ring_limestone',.002)
        key='F_PLANT_'+('WEST' if side==-1 else 'EAST')
        block(key+'_BENCH_SOLID',(low,-3.595,.018),(high,-2.99,.407),'acoustic_face',True,bevel=.034)
        block(key+'_BACK',(low+.07,-3.47,.44),(high-.07,-3.406,.98),'upholstery',bevel=.026)
        quilt(key,(low+.08,-3.395,.44),(1,0,0),(0,1,0),high-low-.16,mats,collection,names)
        for k,x in enumerate((low,high)):
            block(key+f'_JAMB_{k}',(x-.023,-3.555,.81),(x+.023,-3.29,2.66),'copper',bevel=.014)
        block(key+'_HEAD',(low-.025,-3.58,2.62),(high+.025,-3.28,2.72),'gun',bevel=.016)
        block(key+'_LENS',(low+.054,-3.410,2.598),(high-.054,-3.374,2.626),'grow',bevel=.009)
        # Relief varies by up to 111 mm. Clear the structural wall at -3.60 m
        # even in the deepest crevice, and extend the dressed edge behind each jamb.
        part(key+'_VISOR',low+.044,high-.044,-3.37,-3.35,2.577,2.64,'gun',.006)
        rock_wall(key,((low+high)/2,-3.453,.90),high-low-.018,1.75,(0,1,0),(1,0,0),mats,collection,names)
        planted_bay(key,low,high,-3.34,.90,True,mats,collection,names,surface)
    for i,(lo,hi) in enumerate(((-17.59,-1.74),(1.74,17.59))):
        cove(block,'F_STREET_COVE_'+str(i),-3.327,lo,hi,True)
    for i,(lo,hi) in enumerate(((-14.25,-2.55),(2.55,14.25))):
        cove(block,'F_HALL_COVE_'+str(i),-.686,lo,hi,True)
    for j,x in enumerate((-14.1,-9.55,-5.15,0,5.15,9.55,14.1)):
        fixture('F_COFFER_'+str(j),x,-1.98,True,mats,collection,names,block,surface)
    ceiling=part('SOFFIT',-17.598,17.598,-3.598,-.303,2.982,2.998,'soffit')
    floor_uv(ceiling,False,3.30,5.4)
    # Street vestibule is closed by a separate Engine shell. Carry finishes up
    # to the existing door frame; keep the transverse pedestrian opening clear.
    # The street-door study has a graphite threshold continuous from jamb to jamb.
    # Joint lines are real recesses with a dark backing beneath the flooring.
    part('VEST_SUBFLOOR',-2.98,2.98,-7.15,-3.55,.004,.014,'gun')
    mats['street_threshold'] = threshold_basalt()
    for ix in range(6):
        for iy in range(4):
            x0=-2.97+ix*.99
            y0=-7.12+iy*.89
            tile=part(f'VEST_FLOOR_{ix}_{iy}',x0+.002,x0+.988,y0+.002,y0+.888,
                      .014,.022,'street_threshold',.001)
            floor_uv(tile,False,1.35,1.60)
