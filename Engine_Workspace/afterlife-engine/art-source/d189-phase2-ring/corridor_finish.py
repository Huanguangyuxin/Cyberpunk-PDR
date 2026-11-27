"""D189 corridor joinery and the rear-of-stage service passage, in metres."""
import math
from gallery_lighting import REAR_STONES, atlas_floor, cove, fixture
from gallery_planting import plant, planted_bay
from hands_gallery import design_wall, floor_uv, quilt, rock_wall, surface

from gallery_glazing import REAR_PLANT_OPENINGS
REAR_OUTER_DEPTH = 47.6
REAR_POCKET_BACK = 48.14


def rear_floor_extensions(bottom, top):
    return [((lo, REAR_OUTER_DEPTH, bottom), (hi, REAR_POCKET_BACK, top))
            for lo, hi in REAR_PLANT_OPENINGS]


def rear_pocket_shells():
    pieces = []
    for lo, hi in REAR_PLANT_OPENINGS:
        pieces.extend([
            ((lo, 48.06, .68), (hi, REAR_POCKET_BACK, 2.49)),
            ((lo-.05, REAR_OUTER_DEPTH, .68), (lo, REAR_POCKET_BACK, 2.49)),
            ((hi, REAR_OUTER_DEPTH, .68), (hi+.05, REAR_POCKET_BACK, 2.49)),
            ((lo, REAR_OUTER_DEPTH, 2.39), (hi, REAR_POCKET_BACK, 2.49)),
        ])
    return pieces


def cassette(emit, a, b):
    """One continuous lining between real architectural openings."""
    if b-a < .05:
        return
    emit('LIMESTONE',.030,.084,a,b,.989,2.968,'ring_limestone',.002)
    emit('WALNUT',.018,.077,a,b,.144,.976,'ring_walnut',.002)
    emit('CAP',.012,.073,a,b,.973,.991,'copper',.002)


def stage_passage(block, foliage, lettering, stretches, relief, materials, collection, names):
    """Complete the missing rear link with visible service and decorative fittings."""
    def piece(name, x0, x1, d0, d1, h0, h1, finish, bevel=0):
        return block('R_'+name, (x0,d0,h0), (x1,d1,h1), finish, bevel=bevel)

    for i,(a,b) in enumerate(stretches(-17.54,17.54,REAR_PLANT_OPENINGS)):
        piece(f'OUTER_PLINTH_{i}',a,b,47.525,47.594,.017,.15,'gun',.008)
        
        def emit(key, setback, back, lo, hi, low, high, finish, bevel):
            piece(f'OUTER_{i}_{key}',lo,hi,47.50+setback,47.51+back,low,high,finish,bevel)
        cassette(emit,a,b)

    for i,(lo,hi) in enumerate(REAR_PLANT_OPENINGS):
        key = f'PLANT_{i}'
        piece(key+'_BASE',lo+.008,hi-.008,47.522,48.07,.65,.78,'stone',.021)
        piece(key+'_RIM',lo-.033,hi+.033,47.490,47.599,.757,.809,'copper',.013)
        piece(key+'_SOIL',lo+.048,hi-.048,47.603,48.048,.767,.866,'soil')
        piece(key+'_HEAD',lo-.033,hi+.033,47.495,47.637,2.263,2.391,'gun',.016)
        piece(key+'_LENS',lo+.051,hi-.051,47.567,47.619,2.239,2.270,'grow',.008)
        piece(key+'_LENS_VISOR',lo+.031,hi-.031,47.55,47.565,2.216,2.279,'gun',.005)
        for jamb,x in enumerate((lo,hi)):
            piece(key+f'_JAMB_{jamb}',x-.04,x+.04,47.493,47.622,.805,2.286,'copper',.01)
        block('R_'+key+'_BENCH_SOLID',(lo+.055,47.175,.02),(hi-.055,47.57,.399),'acoustic_face',True,bevel=.033)
        piece(key+'_PAD_BACK',lo+.06,hi-.06,47.501,47.575,.419,.979,'upholstery',.028)
        quilt('R_'+key,(lo+.074,47.493,.435),(1,0,0),(0,-1,0),hi-lo-.148,materials,collection,names)
        rock_wall('R_'+key,((hi+lo)/2,47.945,.844),hi-lo-.018,1.534,(0,-1,0),(1,0,0),
                  materials,collection,names)
        planted_bay('R_'+key,lo,hi,47.77,.864,True,materials,collection,names,surface)

    # The stage backing is continuous between the rear gallery bays.
    piece('INNER_DADO',-14.26,14.26,44.367,44.407,.153,.969,'ring_walnut',.012)
    piece('INNER_DADO_CAP',-14.26,14.26,44.385,44.438,.964,.986,'copper',.006)
    piece('INNER_LINER',-14.26,14.26,44.336,44.407,.984,2.968,'ring_limestone',.002)
    for i in (1,15):
        x=-14.21+i*1.67
        for rib in range(12):
            xx=x+.12+rib*.118
            piece(f'ACOUSTIC_RIB_{i}_{rib}',xx,xx+.056,44.403,44.45,1.05,2.78,'gun',.006)

    for i,x in enumerate(REAR_STONES):
        design_wall(f'R_GALLERY_{i}',(x,44.463),(0,1,0),(-1,0,0),
                    relief,materials,block,collection,names)
    for i,x in enumerate((-8.7,6.5)):
        key=f'R_FLOOR_PALM_{i}'
        block(key+'_PLANTER',(x-.32,44.381,.018),(x+.32,44.86,.55),'acoustic_face',True,bevel=.075)
        block(key+'_LIP',(x-.319,44.381,.53),(x+.319,44.86,.574),'copper',bevel=.036)
        block(key+'_SOIL',(x-.29,44.403,.57),(x+.29,44.838,.584),'soil',bevel=.027)
        plant(key,x,44.62,.58,True,1.22,('fern','shield')[i],materials,collection,names,surface)
    soffit=piece('SATIN_SOFFIT',-17.598,17.598,44.302,47.596,2.982,2.998,'soffit')
    floor_uv(soffit,False,3.30,5.4,-44.302/3.30)
    for i,x in enumerate((-14.4,-10.35,-5.45,-.80,3.95,8.65,13.5)):
        fixture('R_COFFER_'+str(i),x,45.99,True,materials,collection,names,block,surface)
    for j,d in enumerate((44.67,47.29)):
        cove(block,'R_CEILING_COVE_'+str(j),d,-17.48,17.48,True)

    for i,x in enumerate((-15.42,15.42)):
        piece(f'TURN_POST_{i}',x-.48,x+.48,47.481,47.578,1.83,2.18,'gun',.014)
        lettering(f'R_TURN_{i}_LABEL','RING / '+('W' if x<0 else 'E'),
                  (x,47.477,1.966),(math.pi/2,0,0),.136,'warm')
