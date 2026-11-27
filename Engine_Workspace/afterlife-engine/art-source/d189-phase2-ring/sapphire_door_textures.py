"""Rebake separate machined-metal and opaline transom layers at 1k without source-game art."""
from pathlib import Path
import numpy as np
from PIL import Image

N=1024
out=Path(__file__).with_name("sapphire-street-finishes")
rng=np.random.default_rng(250825)


def field(cols,rows):
    pixels=np.uint8(rng.uniform(0,255,(rows,cols)))
    return np.asarray(Image.fromarray(pixels).resize((N,N),Image.Resampling.BICUBIC),dtype='f')/128-1


def write(label,channels):
    Image.fromarray(np.uint8(np.clip(channels,0,255))).save(out/(label+'.png'),optimize=True)


def bake():
    out.mkdir(exist_ok=True)
    y,x=np.mgrid[:N,:N]/float(N)
    roll=.50*field(5,11)+.31*field(13,23)+.19*field(42,33)
    grit=rng.normal(0,.9,(N,N))
    brushing=.64*field(6,560)+.36*field(38,245)
    # Hairline scratches and low-frequency rolling marks have different width and roughness.
    score=np.maximum(0,field(9,425)-.71)*2.4
    metal=(1+.092*roll+.056*brushing+.013*grit-.052*score)[:,:,None]*np.array([101,106,113])
    rough=.35+.078*brushing+.039*roll+.043*score
    h=.000090*brushing+.000020*grit-.000100*score
    dy,dx=np.gradient(h,1/N,1/N)
    norm=np.dstack((-dx,dy,np.ones_like(dx)))
    norm/=np.linalg.norm(norm,axis=2,keepdims=True)
    write('metal-albedo',metal)
    write('metal-normal',255*(norm*.5+.5))
    write('metal-orm',np.dstack((np.ones_like(rough),rough,np.full_like(rough,.65)))*255)
    opal=.50*field(9,6)+.29*field(31,25)+.16*field(94,89)+.05*field(500,540)
    brightness=.81+.19*opal+.055*(1-(y-.48)**2*3.2)
    write('amber-diffuser',np.dstack((brightness*248,brightness**1.23*171,brightness**1.9*73)))


if __name__=='__main__':bake()
