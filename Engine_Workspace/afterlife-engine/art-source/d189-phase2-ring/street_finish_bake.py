"""Metric, seamlessly repeatable street-vestibule PBR ingredients. Standalone with NumPy/Pillow."""
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).with_name('sapphire-street-finishes')
N = 1024
rng = np.random.default_rng(251125)


def field(nx, ny, size=N):
    """Periodic bicubic float-valued field without a visible tile seam."""
    samples = rng.normal(0, .73, (ny,nx)).astype('f')
    tiled = np.tile(samples,(3,3))
    return np.asarray(Image.fromarray(tiled).resize((size*3,size*3), Image.Resampling.BICUBIC),
                      dtype=np.float32)[size:2*size,size:2*size]


def save(name, channels):
    Image.fromarray(np.uint8(np.clip(channels,0,255))).save(OUT/(name+'.png'), optimize=True)


def normal_map(name, height, width, length):
    du=(np.roll(height,-1,1)-np.roll(height,1,1))/(2*width/N)
    dv=(np.roll(height,-1,0)-np.roll(height,1,0))/(2*length/N)
    normals=np.dstack((-du,dv,np.ones_like(height)))
    normals/=np.linalg.norm(normals,axis=2,keepdims=True)
    save(name,(normals*.5+.5)*255)


def basalt():
    # Dark lava matrix, orthopyroxene/feldspar flecks and short geologic seams.
    # Each constituent has a separate color, height and honing response.
    y,x=np.mgrid[0:N,0:N]/N
    body=field(5,7); cluster=field(16,22); coarse=field(107,92); crystal=field(310,275)
    grain=rng.normal(0,1,(N,N))
    micro=np.clip((crystal-.30)*1.8,0,1)*(.68+.32*np.clip(cluster+.4,0,1))
    vesicle=np.clip((-crystal-.69)*1.65,0,1)
    winding=x*2+.16*np.sin(np.pi*2*(y+x))+.08*body+.025*cluster+.003*coarse
    seam=np.exp(-((np.sin(np.pi*2*winding))/.038)**2)*np.clip(.22+cluster*.63+coarse*.24,0,1)
    albedo=body*1.25+cluster*1.4+coarse*1.85+micro*12-vesicle*9+grain*1.45
    base=np.dstack([78+albedo,81+albedo,85+albedo])
    save('threshold-basalt-albedo',base+seam[:,:,None]*np.array((12,11,9)))
    rough=np.clip(.235+.009*cluster+.012*coarse+.047*vesicle-.015*micro+.007*grain,.20,.31)
    save('threshold-basalt-orm',np.dstack((.98-.075*vesicle,rough,np.zeros_like(rough)))*255.)
    height=.00024*coarse+.00031*micro-.00054*vesicle+.00005*grain+.00012*seam
    normal_map('threshold-basalt-normal', .45*height,1.35,1.60)


def blade():
    rolling=field(5,7); brush=.56*field(4,540)+.44*field(30,223)
    fine=rng.normal(0,.65,(N,N));cut=np.maximum(0.,field(6,312)-1.0)
    level=rolling*3.5+brush*6.6+fine*1.2-cut*2.8
    save('folded-blade-albedo',np.dstack((90+level,92+level,96+level)))
    rough=np.clip(.37+.034*rolling+.063*brush+.035*cut,.24,.49)
    save('folded-blade-orm',np.dstack((np.ones_like(rough),rough,np.full_like(rough,.72)))*255)
    machined=np.clip(.235+.014*rolling+.025*brush+.015*cut,.16,.30)
    save('milled-fold-orm',np.dstack((np.ones_like(rough),machined,np.full_like(rough,.83)))*255)


def pocket():
    # Viewed through 8mm smoke float glass. Two maintenance rails and their
    # occluded pockets read below the original polished rim and real contacts.
    h,w=512,192
    y,x=np.mgrid[:h,:w].astype('f');v=1-(y+.5)/h;u=(x+.5)/w
    light=.47+.43*np.sin(np.pi*(.89*v+.03))**2+.18*u
    base=light[:,:,None]*np.array((68,75,83))
    def band(lo,hi,value):
        nonlocal base
        mask=np.clip(np.minimum((u-lo)*w,(hi-u)*w)+.5,0,1)
        base=base+mask[:,:,None]*value
    band(.28,.34,11);band(.29,.304,12);band(.31,.325,-10)
    band(.71,.794,9);band(.727,.752,16);band(.773,.808,-13)
    for i in range(10):
        height=.069+i*.092
        slot=((v>height)&(v<height+.025)&((u>.15)&(u<.58))).astype('f')
        base-=slot[:,:,None]*np.array((16,16,17))
    base+=rng.normal(0,1.1,(h,w,1))
    save('sight-well-back',base)


if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    basalt();blade();pocket()
