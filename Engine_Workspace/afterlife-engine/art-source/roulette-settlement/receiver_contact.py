"""Bake the 39 mm chip's local indirect cyan response into the receiver's UV tile."""
from pathlib import Path
import numpy as np
from PIL import Image

size = 256
u = (np.arange(size) + .5) / size
u, v = np.meshgrid(u, 1-u)
# Existing upper surface UV is (Blender X/0.1, Blender Y/0.1). Optical
# glass is centered at (0,-57) mm. Distances across U=0 use periodic wrapping.
def tile_distance(value, origin):
    return ((value-origin+.5)%1.-.5)*100.

x = tile_distance(u,0)
y = tile_distance(v,-.57)
r = np.hypot(x,y)
viewer = np.divide(x,r,out=np.zeros_like(r),where=r>0)
# Grazing glow from the lowest lit rim. Compress the return under its shadow
# and extend it slightly toward the viewer (+X). The glass is black by 26 mm.
front = .5*(1+viewer)
edge = 18.1+.65*front
sigma = np.where(r<edge, 4.4, 1.85+.83*front)
core = .085*np.exp(-.5*(r/12.)**2)
rim = (.71+.22*front)*np.exp(-.5*((r-edge)/sigma)**2)
stop = np.clip((25.9-r)/2.4,0,1)
fade = stop*stop*(3-2*stop)
response = (core+rim)*fade
response /= response.max()
linear = response[:,:,None]*np.array([.015,.42,.46])[None,None,:]
srgb = np.where(linear <= .0031308,12.92*linear,1.055*linear**(1/2.4)-.055)
Image.fromarray(np.uint8(np.rint(srgb*255))).save(Path(__file__).with_name('receiver-contact.png'))
