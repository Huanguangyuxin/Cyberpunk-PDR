"""Author and bake the gallery stone. All profiles are original cubic curves.

Coordinates use a 1000-unit plate, viewed upright. Surface elevations are in
millimetres. Run with Python + OpenCV + NumPy; the player only receives the
baked textures and the adaptive, editable stone mesh.
"""
import math
from pathlib import Path
import re
import cv2
import numpy as np
from PIL import Image

SIZE = 4096
WIDTH_MM, HEIGHT_MM = 2160., 2450.
OUT = Path(__file__).with_name('relief_maps')
OUT.mkdir(exist_ok=True)
cv2.setNumThreads(2)


def curve(path):
    tokens = re.findall(r'[MLCZ]|[-+]?(?:\d*\.\d+|\d+)', path)
    i, vertices = 0, []
    while i < len(tokens):
        cmd = tokens[i]
        i += 1
        if cmd == 'Z':
            vertices.append(vertices[0])
        elif cmd in ('M','L'):
            vertices.append(np.array(tokens[i:i+2], dtype=float))
            i += 2
        elif cmd == 'C':
            p = vertices[-1]
            a,b,q = np.array(tokens[i:i+6],dtype=float).reshape(3,2)
            i += 6
            count = max(6,math.ceil((np.linalg.norm(p-a)+np.linalg.norm(a-b)+np.linalg.norm(b-q))/2.5))
            for t in np.linspace(0,1,count+1)[1:]:
                s = 1-t
                vertices.append(s**3*p+3*s*s*t*a+3*s*t*t*b+t**3*q)
        else:
            raise ValueError(cmd)
    return np.array(vertices)


class Granite:
    def __init__(self, size):
        self.size = size
        self.height = np.zeros((size,size),np.float32)
        self.matrix = np.eye(2)
        self.origin = np.zeros(2)

    def axes(self,x=0,y=0,sx=1,sy=1,angle=0):
        c,s=math.cos(angle),math.sin(angle)
        self.matrix=np.array(((c*sx,s* sx),(-s*sy,c*sy)))
        self.origin=np.array((x,y))

    def form(self, points, height, bevel=2.5, dome=13, additive=False, width=0):
        if isinstance(points,str):
            points=curve(points)
        scale=(self.size-1)/1000
        coords=(points @ self.matrix+self.origin)*scale
        stroke=width*scale*(abs(np.linalg.det(self.matrix))**.5)
        margin=math.ceil(max(4,stroke*.5+4))
        lo=np.maximum(0,np.floor(coords.min(0)).astype(int)-margin)
        hi=np.minimum(self.size,np.ceil(coords.max(0)).astype(int)+margin+1)
        w,h=hi-lo
        if h<=1 or w<=1:return
        poly=np.int32(np.rint((coords-lo)*16))
        ink=np.zeros((h,w),np.uint8)
        if width:
            cv2.polylines(ink,[poly],False,255,max(1,round(stroke)),cv2.LINE_AA,shift=4)
        else:
            cv2.fillPoly(ink,[poly],255,lineType=cv2.LINE_AA,shift=4)
        mask=(ink>127).astype(np.uint8)
        dist=cv2.distanceTransform(mask,cv2.DIST_L2,5)
        dist=np.maximum(0,dist-.50+ink.astype(np.float32)/255-.5)/scale
        t=np.minimum(1,dist/bevel)
        crown=np.minimum(dist/max(.01,dome),1.)
        profile=t*(2-t)*(.68+.32*crown*(2-crown))
        patch=self.height[lo[1]:hi[1],lo[0]:hi[0]]
        if additive:patch+=profile*height
        else:np.maximum(patch,profile*height,out=patch)

    def line(self,points,width,depth):
        self.form(points,depth,max(.25,width*.45),max(.8,width*.8),True,width)


def ellipse(x,y,rx,ry):
    t=np.linspace(0,math.tau,65)
    return np.column_stack((x+rx*np.cos(t),y+ry*np.sin(t)))


def feather(s,x,y,tipx,tipy,width,depth):
    dx,dy=tipx-x,tipy-y
    length=math.hypot(dx,dy)
    n=np.array((-dy/length,dx/length))*width
    p=np.array((x,y))
    v=np.array((dx,dy))
    t=np.linspace(0,1,33)
    lane=np.sin(math.pi*t**.83)**.86
    center=p+t[:,None]*v+np.sin(math.pi*t)[:,None]*n*.40
    leaf=np.vstack((center+lane[:,None]*n, (center-lane[:,None]*n*.64)[::-1]))
    s.form(leaf,depth,1.9,5.2,True)
    s.line(center[3:-3],1.2,-.75)


def heron(s):
    # Left-facing to the viewer's right: thin limbs are carved first, with
    # the belly feathering crossing the hip joints. The neck is one S curve.
    s.line('M 65 139 C 66 162 62 171 66 177 C 69 184 66 201 61 221',4.6,7.4)
    s.line('M 102 140 C 111 155 118 167 123 172 C 116 186 111 202 110 217',4.2,6.9)
    for x,y in [(61,220),(110,216)]:
        for d in [-13,4,23]:
            s.line(f'M {x} {y-2} C {x+1} {y+1} {x+d*.65} {y+2} {x+d} {y+3}',2.1,4.5)
    s.form('M 0 144 C 15 122 41 91 67 86 C 83 81 106 84 125 90 C 142 96 144 87 140 80 C 134 72 116 66 117 51 C 117 36 130 20 146 14 C 157 9 166 13 175 17 C 182 19 185 21 191 24 L 224 34 L 187 29 C 179 36 169 28 163 30 C 152 33 143 43 143 50 C 143 61 168 67 174 82 C 182 104 162 124 143 137 C 122 154 99 162 72 157 C 58 155 53 151 48 148 L 15 159 L 30 145 L 4 151 Z',17,3.4,31)
    s.line('M 183 25 C 196 27 210 31 219 33',1.7,-1.9)
    s.form(ellipse(166,22,4.3,3.7),2.6,1.35,4,True)
    s.form(ellipse(166.5,22.1,1.5,1.7),-2.2,.65,2,True)
    s.line('M 169 18 C 155 11 142 16 134 23 C 123 33 109 33 97 31',2.4,2.6)
    s.line('M 158 17 C 142 16 129 35 113 39 C 103 42 91 39 87 36',1.8,2.0)
    s.line('M 157 30 C 142 32 133 46 134 54 C 135 65 150 69 155 79',1.65,-1.5)
    # Long primaries, then overlapping shorter coverts and a sculpted scapular.
    for i in range(9):
        k=i/8
        feather(s,89+24*k,101+7*k,12+60*k,148+8*k,4.0+1.4*k,2.5)
    for i in range(8):
        k=i/7
        feather(s,68+46*k,95+8*k,33+65*k,122+13*k,4.3,2.3)
    for i in range(7):
        k=i/6
        feather(s,83+35*k,91+11*k,62+43*k,109+12*k,4.4,2.0)
    for i in range(12):
        k=i/11
        s.line(f'M {142+k*13} {102+k*6} C {141+k*11} {111+k*6} {131+k*10} {125+k*5} {120+k*8} {137+k*4}',1.5,-1.35)


def ibis(s):
    # A feeding ibis lowers its head below the breast; its long decurved
    # bill is the diagnostic negative space of the second register.
    s.line('M 61 83 C 67 103 71 124 72 139 C 75 150 83 167 91 179',4.3,6.7)
    s.line('M 88 88 C 90 104 87 128 89 139 C 84 152 81 169 81 185',4.9,6.8)
    for x,y in [(90,178),(81,185)]:
        for d in [-16,6,23]:
            s.line(f'M {x} {y-3} C {x+2} {y+2} {x+d*.72} {y+3} {x+d} {y+2}',2.1,4.0)
    s.form('M 1 68 C 15 49 23 35 42 28 C 66 19 91 26 107 33 C 125 40 135 53 140 69 C 146 87 148 100 160 108 C 172 117 179 112 189 107 C 197 104 204 108 208 114 C 222 117 228 130 231 142 C 233 150 232 158 230 163 C 229 140 219 129 204 125 C 199 130 192 130 187 127 C 174 129 159 133 144 124 C 129 115 123 101 118 94 C 97 106 68 108 47 97 C 36 93 29 86 25 81 L -4 85 L 12 69 Z',18,3.5,33)
    s.form('M 28 74 C 41 41 65 30 94 39 C 104 42 110 48 114 54 C 94 64 66 82 37 83 Z',3.4,2.5,25,True)
    for i in range(10):
        k=i/9
        feather(s,67+42*k,48+6*k,10+49*k,79+17*k,3.65,2.15)
    for i in range(8):
        k=i/7
        feather(s,64+39*k,42+6*k,41+45*k,61+12*k,3.6,2.3)
    s.form(ellipse(196.0,115.7,3.1,3.2),1.8,1.1,3,True)
    s.form(ellipse(197,115.5,1.15,1.25),-1.6,.7,1.5,True)
    s.line('M 204 118 C 219 119 227 133 230 149',1.4,-1.4)
    for i in range(6):
        k=i/5
        s.line(f'M {125+k*7} {63+k*3} C {135+k*3} {72+k*2} {129+k*7} {89+k*3} {146+k*3} {111+k*4}',1.45,-1.3)


def flight(s):
    # A pintail crossing open water. Rear wing turns toward the viewer,
    # the nearer one exposes its layered flight feathers.
    s.form('M 49 85 C 56 64 54 37 34 9 C 57 15 83 33 94 54 C 99 65 99 72 102 78 L 108 89 Z',10,2.8,20)
    s.form('M -22 128 C -8 122 8 114 21 104 C 38 87 56 80 74 79 C 90 78 106 83 117 80 C 129 78 139 70 150 69 C 156 63 162 62 169 64 C 174 65 178 69 181 72 L 204 76 C 199 80 185 78 177 78 C 166 86 155 84 149 84 C 137 88 125 99 109 107 C 86 119 65 123 40 119 L 3 129 L 12 120 Z',17,2.8,26)
    s.form('M 33 106 C 48 96 56 81 55 66 C 52 49 41 37 31 23 C 25 15 22 7 22 1 C 35 12 43 16 52 19 L 48 10 C 65 20 71 22 77 31 L 75 21 C 93 30 109 52 114 66 C 119 80 109 87 99 91 C 77 99 61 109 40 113 Z',5.5,2.4,22,True)
    for i in range(10):
        k=i/9
        feather(s,90+12*k,81-9*k,30+52*k,16+17*k,4.0,2.0)
    for i in range(7):
        k=i/6
        feather(s,67+37*k,92-14*k,44+45*k,55-13*k,3.8,2.3)
    for i in range(5):
        s.line(f'M {62+i*8} {101-i*2} C {80+i*6} {108-i*3} {101+i*4} {102-i*4} {110+i*4} {97-i*5}',1.2,-1.2)
    s.form(ellipse(169,70,2.65,2.5),2.0,1,3,True)
    s.form(ellipse(169.4,69.8,1,1),-1.5,.6,1.3,True)


def fish(s):
    s.form('M 10 41 C 29 36 45 16 77 16 C 111 14 135 30 149 41 C 151 44 147 48 140 48 C 125 60 102 73 76 70 C 48 70 25 54 12 49 L -14 69 C -10 56 -10 40 -14 23 Z',13,2.8,21)
    s.form('M 47 23 C 56 13 63 8 70 3 C 77 9 91 10 105 20',6,2.1,9)
    s.form('M 62 64 C 72 72 87 76 91 82 L 105 64',5,2.3,8)
    s.line('M 110 23 C 102 37 108 53 120 58',2.15,-2.8)
    s.line('M 143 45 C 137 44 133 45 129 48',1.6,-2.0)
    s.form(ellipse(131,38,4.2,4.2),2.4,1.5,4,True)
    s.form(ellipse(132,38,1.8,1.9),-1.8,.7,2,True)
    for j in range(5):
        for i in range(7):
            x,y=38+i*9+j%2*4,28+j*6.4
            if ((x-73)/41)**2+((y-44)/19)**2<1:
                s.line(f'M {x+3} {y-3} C {x-3} {y-2} {x-3} {y+2} {x+3} {y+3}',1.2,-1.25)
    for y in [27,33,39,45,52,58,63]:
        s.line(f'M 9 45 L -10 {y}',1.0,-1.2)
    feather(s,108,47,84,62,3.8,2.8)


def reeds(s,seed,height=150):
    rng=np.random.default_rng(seed)
    for j in range(5):
        x=j*14
        h=height*(.51+.48*rng.random())
        lean=(rng.random()-.52)*47
        y=-h
        s.line(f'M {x} 0 C {x+2} {-h*.44} {x+lean*.5} {-h*.8} {x+lean} {y}',3.0,5.4)
        cx=x+lean
        crown=27*rng.uniform(.67,1.25)
        for a in np.linspace(-1.24,1.24,15):
            dx=crown*math.sin(a)
            dy=-crown*(.72*math.cos(a)+.32)
            s.line(f'M {cx} {y+2} C {cx+dx*.23} {y+dy*.53} {cx+dx*.66} {y+dy*.89} {cx+dx} {y+dy}',1.45,3.3)
        s.form(np.array([[cx-4,y],[cx+4,y],[cx+2,y+6],[cx-2,y+6]]),6.0,1.4,3)
        for side in [-1,1]:
            dx=side*rng.uniform(17,32)
            tip=-h*rng.uniform(.35,.54)
            s.form(curve(f'M {x} -4 C {x+dx*.24} {tip*.5} {x+dx*.77} {tip} {x+dx} {tip} C {x+dx*.63} {tip*.78} {x+3*side} {tip*.2} {x} -4 Z'),5.5,2.1,9)


def lotus(s):
    s.line('M 0 0 C 3 -19 1 -30 0 -43',3.1,4.2)
    for i in (-2,2,-1,1,0):
        x=i*12
        tip=-68-7*(2-abs(i))
        s.form(f'M 0 -40 C {x*.45-5} -46 {x-9} {tip+11} {x} {tip} C {x+5} {tip+10} {x*.54+12} -48 0 -40 Z',3.8,1.5,6,True)


def draw_panel(s):
    # Each independently framed register can be rearranged at full texel density.
    for row in range(3):
        y=row*1000/3
        s.axes(0,y)
        for level in (13.,319.):
            s.line(np.array([[10.,level],[990.,level]]),3.0,3.6)
            s.line(np.array([[10.,level+4.3],[990.,level+4.3]]),1.65,-1.9)
        for lane in (0,1):
            xs=np.linspace(18,981,680)
            ys=305+lane*5.8+1.9*np.sin(xs*.061+row*.8)
            s.line(np.column_stack((xs,ys)),1.75,2.75)
    # Two waders surrounding an island of reeds. The long bill overhangs the
    # throat. Each primary feather is a separate rounded plane from base to tip.
    for x,y,sx,sy,seed,h in [(78,300,1,1,4,144),(454,298,1.0,1.12,14,165),(867,302,1.05,1.18,63,176)]:
        s.axes(x,y,sx,sy); reeds(s,seed,h)
    s.axes(159,42,1.16,1.16); heron(s)
    s.axes(810,81,-1.11,1.14); ibis(s)
    s.axes(617,298,.81,.84); lotus(s)
    # A close register gives the wing and beak more room against bare stone.
    s.axes(415,639,1.18,1.21); reeds(s,48,169)
    s.axes(52,638,1.18,1.2); reeds(s,27,128)
    s.axes(320,416,-1.15,1.20); flight(s)
    s.axes(568,359,1.47,1.20); heron(s)
    for x,y in ((373,638),(503,640),(900,638)):
        s.axes(x,y,.84,.8);lotus(s)
    # Paired Nile fish; bottom lotuses tuck beneath stems and bodies.
    for x,y,sc,seed in ((112,968,.91,28),(518,971,.89,96),(863,968,.75,31)):
        s.axes(x,y,sc,sc);reeds(s,seed,166)
    s.axes(180,724,1.65,1.52);fish(s)
    s.axes(791,753,-1.51,1.40);fish(s)
    s.axes(92,970,.88,.96);lotus(s)
    s.axes(354,969,1.10,1.10);lotus(s)
    s.axes(697,973,.87,.88);lotus(s)
    s.axes(818,968,1.13,1.03);lotus(s)


def adaptive_band(master, row):
    """Conforming triangle fans share every fine/coarse edge vertex."""
    nx,ny=512,192
    u=np.linspace(0,master.shape[1]-1,nx+1,dtype=np.float32)
    v=np.linspace(row*(master.shape[0]-1)/3,(row+1)*(master.shape[0]-1)/3,ny+1,dtype=np.float32)
    xx,yy=np.meshgrid(u,v)
    grid=cv2.remap(master,xx,yy,cv2.INTER_LINEAR)
    cells=[]
    def split(x,y,n):
        if n>2:
            patch=grid[y:y+n+1,x:x+n+1]
            # Flat chisel fields need few points; convex wings and hard rims
            # retain additional vertices. Test the whole patch, not only corners.
            variation=patch.max()-patch.min()
            if variation > (1.8 if n==4 else 1.2):
                m=n//2
                for ry,cx in ((0,0),(0,m),(m,0),(m,m)):
                    split(x+cx,y+ry,m)
                return
        cells.append((x,y,n))
    for y in range(0,ny,16):
        for x in range(0,nx,16):
            split(x,y,16)
    boundary=np.zeros_like(grid,dtype=bool)
    for x,y,k in cells:
        boundary[y,x]=boundary[y,x+k]=boundary[y+k,x]=boundary[y+k,x+k]=True
    verts=[];tri=[];index={}
    def vertex(x,y):
        key=(x,y)
        if key not in index:
            index[key]=len(verts)
            verts.append((x/nx,y/ny,grid[y,x]*.001))
        return index[key]
    for x,y,k in cells:
        top=[(x+i,y) for i in np.flatnonzero(boundary[y,x:x+k])]
        right=[(x+k,y+i) for i in np.flatnonzero(boundary[y:y+k,x+k])]
        bottom=[(x+i+1,y+k) for i in np.flatnonzero(boundary[y+k,x+1:x+k+1])[::-1]]
        left=[(x,y+i+1) for i in np.flatnonzero(boundary[y+1:y+k+1,x])[::-1]]
        edge=[vertex(px,py) for px,py in top+right+bottom+left]
        if len(edge)==4 and k==2:
            tri.extend([[edge[0],edge[1],edge[2]],[edge[0],edge[2],edge[3]]])
        else:
            mid=vertex(x+k//2,y+k//2)
            tri.extend((mid,edge[i-1],edge[i]) for i in range(len(edge)))
    return np.asarray(verts,np.float32),np.asarray(tri,np.int32)


def bake(preview_path=None):
    sculpt=Granite(SIZE)
    draw_panel(sculpt)
    h=sculpt.height
    smooth=cv2.GaussianBlur(h,(0,0),7.5)
    bandmesh={}
    for i in range(3):
        verts,tri=adaptive_band(smooth,i)
        bandmesh['verts'+str(i)]=verts
        bandmesh['faces'+str(i)]=tri
        print('register',i,len(verts),len(tri),flush=True)
    np.savez_compressed(OUT/'plate-geometry.npz',**bandmesh)
    rng=np.random.default_rng(281023)
    def noise(rows,cols):
        seeds=rng.uniform(-1,1,(rows,cols)).astype(np.float32)
        return cv2.resize(seeds,(SIZE,SIZE),interpolation=cv2.INTER_CUBIC)
    close=np.maximum(cv2.GaussianBlur(h,(0,0),6)-h,0)
    hewn=np.minimum(close*.44,1)
    hewn+=np.clip(h/18,0,1)*.065
    geology=noise(9,5)*.55+noise(43,15)*.31+noise(97,159)*.14
    bedding=noise(48,9)*.72+noise(160,41)*.28
    flecks=np.clip(noise(617,691)*1.5+.18*bedding-.91,0,1)
    # Hand-pecked depressions vary by mineral hardness. Micro height is mm,
    # while the feather's bevel and the channel shoulders are part of the cast.
    fine=np.float32(rng.standard_normal((SIZE,SIZE),dtype=np.float32))
    micro=bedding*.13+geology*.22-flecks*.23+fine*.023
    residual=h-smooth*.86+micro
    sy,sx=np.gradient(residual,HEIGHT_MM/SIZE,WIDTH_MM/SIZE)
    norm=np.sqrt(1+sx*sx+sy*sy)
    def rgb(path,r,g,b):
        arr=np.stack([np.clip(x,0,255).astype(np.uint8) for x in (r,g,b)],axis=2)
        Image.fromarray(arr).save(OUT/path,compress_level=5)
    # Pixel rows in a PNG run down; glTF tangent normal Y is positive upwards.
    rgb('engraving-normal.png',127.5-127.5*sx/norm,127.5+127.5*sy/norm,127.5+127.5/norm)
    del sx,sy,norm,residual,micro
    # Signed 16-bit source elevations, stored losslessly for sculpt refinement.
    microns=np.uint16(np.clip((h+12)*1000,0,65535))
    Image.fromarray(microns).save(OUT/'sculpt-microns.png',compress_level=6)
    bake_exhibition_material(preview_path)


def bake_exhibition_material(preview_path=None):
    """Integrate the fixed right jamb light against the cast surface in millimetres."""
    size=2048
    def field(raw):
        return cv2.resize(raw,(size,size),interpolation=cv2.INTER_AREA)
    h=field((np.array(Image.open(OUT/'sculpt-microns.png'),dtype=np.float32)-12000.)*.001)
    rng=np.random.default_rng(8024)
    def grain(rows,cols):
        return cv2.resize(rng.uniform(-1,1,(rows,cols)).astype(np.float32),
                          (size,size),interpolation=cv2.INTER_CUBIC)
    def rgb(file,*channels):
        encoded=np.stack(channels,axis=-1).clip(0,255).astype(np.uint8)
        Image.fromarray(encoded).save(OUT/file,compress_level=4)
    minerals=.50*grain(12,7)+.30*grain(53,22)+.20*grain(186,134)
    crystal=grain(642,795)
    sparkle=np.clip((crystal-.57)*2.6,0,1)
    pits=np.clip((-crystal-.64)*2.8,0,1)
    fleck=rng.standard_normal(h.shape,dtype=np.float32)
    crown=np.clip(h/20.,0,1)
    occlusion=np.clip((cv2.GaussianBlur(h,(0,0),3.5)-h)*.38,0,1)
    tone=1+.13*minerals+.028*crystal+.082*sparkle-.093*pits+.015*fleck+.105*crown-.14*occlusion
    rgb('mineral-base.png',131*tone+4*minerals,110*tone+2*minerals,86*tone)
    rough=np.clip(.74-.23*crown+.073*pits-.11*sparkle+.075*occlusion+.025*crystal,.38,.91)
    rgb('honed-surface.png',np.full_like(h,255),255*rough,np.zeros_like(h))

    # Sample the horizon towards the lamp. Thickness and horizontal distances
    # use the same units, so a tall shoulder really shadows its left flank.
    horizon=np.zeros_like(h)
    for step in (2,4,8,13,20,30,44,64,90):
        slope=(h[:,step:]-h[:,:-step])/(step*WIDTH_MM/size)
        np.maximum(horizon[:,:-step],slope,out=horizon[:,:-step])
    penumbra=np.clip((horizon-.19)*1.4,0,1)
    def lambert(surface):
        dy,dx=np.gradient(surface,HEIGHT_MM/size,WIDTH_MM/size)
        return np.clip((.34-.93*dx+.10*dy)/np.sqrt(1+dx*dx+dy*dy),0,1)
    diffuse=.56*lambert(h)+.27*lambert(cv2.GaussianBlur(h,(0,0),4.2))+.17*lambert(cv2.GaussianBlur(h,(0,0),13))
    u=np.linspace(0,1,size,dtype=np.float32)[None,:]
    falloff=.77+.23*np.exp(-(1-u)*3.4)
    incident=(.33+1.05*diffuse)*(1-.50*penumbra)
    bounce=falloff*(.28+incident-.16*occlusion+.14*crown)
    tint=(1+.072*minerals+.062*sparkle-.062*pits+.022*crystal+.006*fleck)
    shade=bounce*tint
    rgb('jamb-bounce.png',160*shade,135*shade,102*shade)
    if preview_path:
        # Swatch represents the lab's fixed-light term before scene exposure.
        sheet=Image.open(OUT/'jamb-bounce.png')
        sheet.resize((765,867),Image.Resampling.LANCZOS).save(preview_path)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview',type=Path,help='Optional image for inspecting the sculpt in raking light')
    parser.add_argument('--materials-only',action='store_true',help='Relight the saved 16-bit sculpt without rebaking normals or geometry')
    args=parser.parse_args()
    (bake_exhibition_material if args.materials_only else bake)(args.preview)
