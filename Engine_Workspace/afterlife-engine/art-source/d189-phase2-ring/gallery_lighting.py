"""Fixture joinery and the installed gallery lamp layout, in Blender metres."""
import math
from sapphire_surfaces import sample
import numpy as np

SIDE_STONES = (1.5, 6.2, 10.85, 19.3, 24.7, 30.1, 35.5, 41.1)
REAR_STONES = (-11.15, -6.7, -3.58, 3.65, 8.15, 12.45)
FRONT_STONES = (-12.0, -7.95, -4.32, 4.32, 8.55, 12.3)
STRIP_OFFSET = 2.16 * .5075
# Top edges of each Atlas band. Insets prevent filtering between unrelated runs.
RUNS = ((-3.60,47.60,14.30,17.60), (-3.60,47.60,14.30,17.60),
        (-17.60,17.60,44.30,47.60), (-17.60,17.60,-3.60,-.30))

def floor_atlas_uv(segment,x,d):
    start,end,edge,outer=RUNS[segment]
    long,cross=(d,abs(x)) if segment<2 else (x,d)
    return (.008+.984*(long-start)/(end-start),
            (segment+.035+.93*(cross-edge)/(outer-edge))/4)

def timber_maps(finish):
    # Use one contiguous UV field per run. Installation coordinates drive the
    # light independently of the plank joints, knots and timber grain.
    w,h=4096,1024
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    row=np.minimum(3,(4*yy/h).astype(int))
    bounds=np.asarray(RUNS,dtype=np.float32)[row]
    a,b,c,d=bounds.transpose(2,0,1)
    long=a+(b-a)*(xx/w-.008)/.984
    cross=c+(d-c)*(4*yy/h-row-.035)/.93
    wx=np.where(row<2,np.where(row==0,cross,-cross),long)
    wy=np.where(row<2,long,cross)
    lamp_points=[(s*14.514,q+s*STRIP_OFFSET) for s in (1,-1) for q in SIDE_STONES]
    lamp_points += [(q-STRIP_OFFSET,44.527) for q in REAR_STONES]
    lamp_points += [(q+STRIP_OFFSET,-.562) for q in FRONT_STONES]
    irradiance=np.zeros_like(wx)
    for x0,y0 in lamp_points:
        # Finite line shines onto a horizontal receiver. The longitudinal footprint
        # is wider than its throw across the passage.
        along=np.where(row<2,wy-y0,wx-x0)
        away=np.where(row<2,wx-x0,wy-y0)
        r2=(along/1.05)**2+(away/.86)**2
        irradiance += 1/(1+r2)**1.62
    overhead=[(side*15.93,q) for side in (-1,1) for q in np.arange(1.70,43.,4.25)]
    overhead += [(x,45.99) for x in (-14.4,-10.35,-5.45,-.80,3.95,8.65,13.5)]
    overhead += [(x,-1.98) for x in (-14.1,-9.55,-5.15,0,5.15,9.55,14.1)]
    for x0,y0 in overhead:
        irradiance+=.67*np.exp(-((wx-x0)/1.26)**2-((wy-y0)/1.26)**2)
    # Only low-frequency indirect light belongs on this 51.2 m UV set.
    # The finished timber supplies all courses, pores and cut ends on its
    # own metrically tiled 2K UV0; the atlas must never lay a second board
    # pattern over it, nor bake blurry grain over the grazing-angle normals.
    irradiance=(.26+1.43*np.sqrt(irradiance))[...,None]*np.array((55,43,30),np.float32)
    uniform=np.ones_like(wx)
    neutral=uniform[...,None]*np.array((76,57,41),np.float32)
    return finish('oiled ebony floor',neutral,.46*uniform,
                  np.zeros_like(uniform),51.2,13.2,irradiance)


def atlas_floor(obj,segment):
    uv=obj.data.uv_layers.active
    for face in obj.data.polygons:
        if abs(face.normal.z)<.9:continue
        for li in face.loop_indices:
            x,y,z=obj.data.vertices[obj.data.loops[li].vertex_index].co
            uv.data[li].uv=floor_atlas_uv(segment,x,y)

from gallery_ceiling_optics import cove, fixture
