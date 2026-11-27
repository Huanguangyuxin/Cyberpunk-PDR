"""UV atlas for six botanical families, their abaxial surfaces and stalks."""
import numpy as np

# Each leaf has its own small patch with a gutter in the atlas. The second
# row of each pair represents the reverse, including the underside veins.
SURFACES = {
    'palm': ((52, 107, 66), (103, 139, 76), .38),
    'antler': ((111, 145, 112), (149, 162, 124), .70),
    'nest': ((93, 148, 65), (118, 153, 84), .37),
    'feather': ((80, 121, 62), (115, 151, 82), .48),
    'satin': ((45, 98, 78), (97, 124, 96), .48),
    'prayer': ((56, 99, 69), (117, 69, 72), .44),
    'shield': ((125, 111, 65), (116, 106, 72), .75),
    'stem': ((91, 106, 67), (100, 86, 60), .66),
}

def patch_uv(kind, lower, u, v):
    idx = list(SURFACES).index(kind)
    col = idx % 4
    row = (idx//4)*2 + int(lower)
    return ((col + .025 + .95*u)/4, (row + .025 + .95*v)/4)

def indexed_leaves(finish):
    w, h = 256, 384
    Y, X = np.mgrid[0:h, 0:w]
    u = np.clip((X/(w-1)-.025)/.95, 0, 1)
    v = np.clip((Y/(h-1)-.025)/.95, 0, 1)
    a = abs(u*2-1)
    rgb = np.zeros((h*4, w*4, 3), np.float32)
    rough = np.zeros(rgb.shape[:2], np.float32)
    height = np.zeros_like(rough)
    light = np.zeros_like(rgb)
    rng = np.random.default_rng(15429)
    for idx, (kind, (upper, lower, gloss)) in enumerate(SURFACES.items()):
        for bottom, color in enumerate((upper, lower)):
            r = (idx//4)*2 + bottom
            c = idx%4
            region = np.s_[r*h:(r+1)*h, c*w:(c+1)*w]
            fleck = rng.normal(0, 1, u.shape)
            midrib = np.exp(-a*(57+15*v))*(1-.66*v)
            phase = (v*(13 if kind=='prayer' else 22)-a**.77*2.3+.12*np.sin(v*24))%1
            lateral = np.exp(-(np.minimum(phase,1-phase)/.081)**2)*(1-a*.71)
            tint = 1.0 + .080*np.cos(4*v-2*a)-.11*a**4 + .018*fleck
            mineral = .5+.5*np.sin(13*u+16*v+.92*np.sin(29*v)+.81*np.sin(u*30))
            stripe = .5+.5*np.cos(np.pi*2*(v*5-.58*a**.8))
            if kind=='palm':
                lateral = (.5+.5*np.cos(9*np.pi*a))**6*(.8+.2*np.cos(3*v))
            if kind=='antler':
                lateral *= .22
                tint += .032*mineral+.028*fleck
                midrib *= .35
            if kind=='satin':
                stain = np.clip((mineral+.13*np.sin(33*u+v*39)-.73)*2.8,0,1)*a
                tint += .47*stain
            if kind=='prayer':
                tint += .38 * stripe**2 * (1-a*.6)
            if kind=='stem':
                tint += .21*np.sin(u*74+.7*np.sin(v*18)) + .09*np.sin(v*50)
                lateral *= .34
            if kind=='shield':
                tint += .16*np.sin(v*30-np.sqrt(a+.02)*8)+.14*mineral
            value = np.asarray(color)[None,None,:]*tint[:,:,None]
            value += midrib[:,:,None]*np.array((39,38,14)) + lateral[:,:,None]*np.array((11,13,4))
            rgb[region] = value
            rough[region] = gloss + bottom*.08 + .035*mineral - .075*midrib - .038*lateral
            height[region] = (.00085*midrib+.00017*lateral+.000025*fleck)*(1+.27*bottom)
            light[region] = value*(.44+.16*v+.05*(1-a))[:,:,None]
    mat = finish('herbarium leaves and bark',rgb,rough,height,1.12,2.12,light)
    mat.use_backface_culling = False
    return mat
