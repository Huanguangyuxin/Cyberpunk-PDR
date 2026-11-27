"""Original Image swatches, mitred ring flooring and suite metalwork, in metres."""
from functools import lru_cache
from pathlib import Path
import math
import bpy
import numpy as np


@lru_cache(maxsize=1)
def swatches():
    image = bpy.data.images.load(str(Path(__file__).with_name('sapphire-materials.png')))
    image.colorspace_settings.name = 'Non-Color'
    w, h = image.size
    data = np.empty(h*w*4, np.float32)
    image.pixels.foreach_get(data)
    # Blender returns image rows from the bottom. Inset the crop at quadrant joins.
    rgb = data.reshape(h,w,4)[:,:,:3] * 255.
    tiles = {}
    for name, row, col in [('wood',1,0),('wool',1,1),('stone',0,0),('bronze',0,1)]:
        tile = rgb[row*h//2+3:(row+1)*h//2-3, col*w//2+3:(col+1)*w//2-3]
        tiles[name] = tile.copy()
    bpy.data.images.remove(image)
    return tiles


def sample(name, u, v):
    tile = swatches()[name]
    # Mirror repeat across the photographed edges, including subpixel interpolation.
    y = (1-np.abs(v%2-1))*(tile.shape[0]-1)
    x = (1-np.abs(u%2-1))*(tile.shape[1]-1)
    a,b = x.astype(int),y.astype(int)
    c,d = np.minimum(a+1,tile.shape[1]-1),np.minimum(b+1,tile.shape[0]-1)
    fx,fy=(x-a)[...,None],(y-b)[...,None]
    return ((1-fx)*tile[b,a]+fx*tile[b,c])*(1-fy)+((1-fx)*tile[d,a]+fx*tile[d,c])*fy


def fit_ring_floor(materials, collection, names, surface, atlas_uv):
    # Concentric rectangular contours. All adjacent legs terminate on the SAME
    # miter, including each thread of the border. No stacked timber under the rug.
    def corners(offset):
        x=15.95+offset
        front=-1.95-offset
        rear=45.95+offset
        return [(-x,front),(x,front),(x,rear),(-x,rear)]
    bands=[(-1.65,-.695,'timber'),(-.695,-.679,'copper'),(-.679,-.641,'runner'),
           (-.641,-.633,'copper'),(-.633,.633,'runner'),(.633,.641,'copper'),
           (.641,.679,'runner'),(.679,.695,'copper'),(.695,1.65,'timber')]
    for k,(inner,outer,finish) in enumerate(bands):
        inside,outside=corners(inner),corners(outer)
        for i,(leg,segment) in enumerate((('F',3),('E',0),('R',2),('W',1))):
            j=(i+1)%4
            pts=[outside[i],outside[j],inside[j],inside[i]]
            metres=2.4 if finish=='timber' else .83
            uv=[(x/metres,y/metres) if i%2==0 else (y/metres,-x/metres) for x,y in pts]
            obj=surface(f'{leg}_MITER_{k}',[(x,y,.032) for x,y in pts],[(0,1,2,3)],uv,
                    materials[finish],collection,names)
            if finish=='timber':
                layer=obj.data.uv_layers.new(name='InstalledLight')
                for loop in obj.data.loops:
                    x,y=pts[loop.vertex_index]
                    layer.data[loop.index].uv=atlas_uv(segment,x,y)


def suite_metalwork(mesh, half, depth, height):
    from suite_mesh import tube
    bronze=mesh('CROWN_REEDS','copper')
    light=mesh('CROWN_LENSES','opal')
    # Two banks of graduated ribs frame the mineral wall. The inlays spread
    # from the existing stepped reveal, safely behind the sofa back.
    pivot=(-half*.13,2.18)
    for s in (-1,1):
        for j in range(6):
            u=s*(half-.16-.053*j)
            tube(bronze,[(u,depth-.086,1.33),(u,depth-.086,height-.16)],.019,12)
        u=s*(half-.50)
        tube(light,[(u,depth-.087,1.41),(u,depth-.087,height-.25)],.012,12)
        for j in range(5):
            amount=(j+1)/5
            u=s*(half-.66)
            a=pivot[0]+s*.22
            z=1.42+amount*(height-1.67)
            tube(bronze,[(a,depth-.057,pivot[1]+(z-pivot[1])*.13),
                         (u,depth-.057,z)],.0042,8)
