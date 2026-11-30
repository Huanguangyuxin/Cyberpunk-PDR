"""Original light masks for the image plane of the chip and the radial projector curtains."""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parent
# Fine point-cloud islands and scan bands inside a translucent pale-blue field.
size=256
u=(np.arange(size)+.5)/size
x,y=np.meshgrid(u*2-1,1-u*2)
radius=np.hypot(x,y)
a=np.arctan2(y,x)
scan=.5+.5*np.cos((y+.07*x)*np.pi*54)
cross=.5+.5*np.cos((x-.04*y)*np.pi*46)
block=(scan*.80+cross*.20)**1.8
perforation=np.clip((block-.40)/.38,0,1)
center_ring=np.exp(-((radius-.50)/.025)**2)
edge_ring=np.exp(-((radius-.85)/.022)**2)
# A sparse central caustic and staggered dots produce a lit cross-section even
# at the standing view; the transparent raster gaps show the board beneath.
caustic=np.exp(-((radius-(.39+.07*np.sin(5*a+.4)))/.037)**2)
spark=np.clip((scan*cross-.59)/.35,0,1)
signal=np.clip(.35+.33*block+.24*center_ring+.26*edge_ring+.25*caustic+.3*spark,0,1)
field=np.zeros((size,size,4),dtype=np.float32)
field[:,:,0]=.20+.70*signal
field[:,:,1]=.60+.39*signal
field[:,:,2]=.96+.04*signal
field[:,:,3]=np.clip(.20+.54*perforation+.39*center_ring+.37*edge_ring+.46*caustic+.5*spark,0,.96)
field[radius>1,3]=0
Image.fromarray(np.uint8(np.rint(field*255))).save(ROOT/'chip-scan-field.png')

# One profile is reused by all the upward lobes. Across-panel falloff is much
# softer than a line. Each local Y end fades out before the upper marker.
u=(np.arange(96)+.5)/96
v=(1-(np.arange(128)+.5)/128)[:,None]
across=2*u-1
haze=np.exp(-(across/.66)**2*1.4)
hot=np.exp(-((across+.11)/.15)**2)
end=np.clip((1-v)/.35,0,1)
foot=np.clip(v/.14,0,1)*.65+.35
alpha=(.24*haze+.34*hot)*(end*end*(3-2*end)) * foot
rays=np.empty((128,96,4),dtype=np.uint8)
rays[:,:,0]=247
rays[:,:,1]=np.uint8(45+69*hot[None,:]+np.broadcast_to(21*(1-v),(128,96)))
rays[:,:,2]=np.uint8(14+17*hot[None,:])
rays[:,:,3]=np.uint8(255*alpha)
Image.fromarray(rays).save(ROOT/'projector-curtain.png')
