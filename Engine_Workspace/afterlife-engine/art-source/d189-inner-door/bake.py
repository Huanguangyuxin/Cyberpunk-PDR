"""Bake measured brushed sheets and an edge-etched smoke laminate. Run with Python + Pillow."""
from pathlib import Path
import numpy as np
from PIL import Image

OUT=Path(__file__).resolve().parent/'surfaces'
OUT.mkdir(exist_ok=True)
N=768
rng=np.random.default_rng(41422)
v,u=np.mgrid[0:N,0:N]/N

def cloud(kx,ky):
    # Wrapped interpolation keeps the seamless factory brush reels continuous.
    knots=rng.normal(0,1,(ky,kx))
    x,y=u*kx,v*ky
    i,j=np.floor(x).astype(int),np.floor(y).astype(int)
    sx,sy=x-i,y-j
    sx=sx*sx*(3-2*sx); sy=sy*sy*(3-2*sy)
    return (1-sy)*((1-sx)*knots[j%ky,i%kx]+sx*knots[j%ky,(i+1)%kx])+sy*((1-sx)*knots[(j+1)%ky,i%kx]+sx*knots[(j+1)%ky,(i+1)%kx])

def save(name,arr):
    Image.fromarray(np.clip(arr,0,255).astype('uint8')).save(OUT/(name+'.png'),compress_level=7)

def normals(name,height,strength):
    x=(np.roll(height,1,axis=1)-np.roll(height,-1,axis=1))*strength
    y=(np.roll(height,-1,axis=0)-np.roll(height,1,axis=0))*strength
    n=np.stack([x,y,np.ones_like(x)],axis=-1)
    n/=np.linalg.norm(n,axis=-1,keepdims=True)
    save(name,(n*.5+.5)*255+.5)

for name,color,rough,metal,brush in [
    ('anodised',(78,80,80),.34,.72,.080),('champagne',(165,139,103),.275,.80,.066),
    ('bright-cut',(181,158,118),.195,.86,.035),('kick',(89,85,78),.32,.73,.071)]:
    bath=cloud(8,6); coarse=cloud(90,6); fine=cloud(380,11)
    grain=rng.normal(0,1,(N,N))
    passline=coarse*.38+fine*.68+grain*.10
    albedo=1+.014*bath+.021*passline
    save(name+'-color',albedo[:,:,None]*np.array(color))
    r=np.clip(rough+.011*bath+.023*passline,.14,.48)
    save(name+'-mr',np.stack([np.ones_like(r),r,metal+.006*coarse],axis=-1)*255)
    normals(name+'-normal',passline,brush)

# Each UV island covers one pane. De-laminated haze stays inside its glazing bead.
edge=np.minimum(np.minimum(u,1-u),np.minimum(v*3.1,(1-v)*3.1))
etch=np.exp(-np.maximum(edge-.002,0)*29)
cloudy=cloud(28,52); grains=rng.normal(0,1,(N,N))
opaque=np.clip(.135+etch*(.18+.045*cloudy),.125,.385)
tone=np.array([79,126,125])[None,None,:]+etch[...,None]*np.array([23,13,9])+.62*cloudy[...,None]
save('laminate-color',np.concatenate([tone,opaque[...,None]*255],axis=2))
r=np.clip(.105+.13*etch+(.006+.011*etch)*cloudy,.08,.32)
save('laminate-mr',np.stack([np.ones_like(r),r,np.zeros_like(r)],axis=-1)*255)
normals('laminate-normal',grains*etch+.075*cloudy,.018)
# Rift-sawn dark Macassar-type decorative veneer: long fibres through gently bending bands.
warp=.0022*np.sin(2*np.pi*v)+.0011*np.sin(2*np.pi*(2*v+u))
growth=(.5+.5*np.cos(2*np.pi*(18*u+18*warp+.44*np.sin(2*np.pi*3*u))))**2
strand=cloud(310,9);grain=cloud(51,8);scatter=rng.normal(0,1,(N,N))
lum=1+.23*growth+.048*grain+.024*strand
save('ebony-color',lum[...,None]*np.array([72,49,36])+growth[...,None]*np.array([9,4,1]))
r=.295+.020*grain+.014*strand+.008*growth
save('ebony-mr',np.stack([np.ones_like(r),r,np.full_like(r,.025)],axis=-1)*255)
normals('ebony-normal',.64*strand+.33*growth+.12*scatter,.050)
