"""Original reclining Egyptian cat study: bronze wedge head and folded limbs in metres (+X muzzle, +Z up)."""
from functools import lru_cache
import itertools
import math

import numpy as np


NECK = (.27, 0., .78)
HEAD_OFFSET = np.array((.145,0.,-.352))
TAIL_ROOT = (-1.04, .085, .49)
EAR_BASE = (.292, .136, 1.382)
HEAD_TURN = math.radians(-17.)
CORNERS = np.array(list(itertools.product((0, 1), repeat=3)))
EDGES = [(a, b) for a in range(8) for b in range(a+1, 8)
         if np.abs(CORNERS[a]-CORNERS[b]).sum() == 1]


def smooth_union(a, b, blend):
    h = np.maximum(blend - np.abs(a-b), 0.) / blend
    return np.minimum(a, b) - .25*blend*h*h


def ellipsoid(x, y, z, center, radii, tilt=0.):
    x, y, z = x-center[0], y-center[1], z-center[2]
    c, s = math.cos(tilt), math.sin(tilt)
    dx, dz = c*x+s*z, -s*x+c*z
    rx, ry, rz = radii
    return (np.sqrt((dx/rx)**2 + (y/ry)**2 + (dz/rz)**2) - 1.) * min(radii)


def tapered_bone(x, y, z, a, b, ra, rb, width=1.):
    delta = np.subtract(b, a)/[1., width, 1.]
    px, py, pz = x-a[0], (y-a[1])/width, z-a[2]
    along = np.clip((px*delta[0]+py*delta[1]+pz*delta[2]) / np.dot(delta,delta), 0., 1.)
    return np.sqrt((px-along*delta[0])**2 + (py-along*delta[1])**2
                   + (pz-along*delta[2])**2) - (ra+(rb-ra)*along)


# The Met 12.182.27: a deep, low hindquarter, bent forearms with paws below
# the brisket, and a single rising wither-to-occiput silhouette.
_AXIAL_X=np.array((-1.243,-1.18,-1.055,-.88,-.72,-.52,-.34,-.17,.0,.13,.245,.34,.45,.51))
_AXIAL_TOP=np.array((.396,.622,.789,.881,.900,.888,.874,.88,.921,.987,1.073,1.102,1.093,.988))
_AXIAL_BOTTOM=np.array((.383,.235,.137,.091,.117,.157,.176,.212,.322,.449,.585,.758,.865,.975))
_AXIAL_WIDTH=np.array((.007,.136,.22,.255,.251,.220,.217,.234,.228,.205,.176,.146,.105,.008))


def torso(x, y, z):
    # The keel and the notch behind the mandible are two regions of the same
    # thoracic surface. A smooth local shear moves the anterior thorax forward
    # halfway up the breast and back again just below the throat.
    front=np.clip((x+.185)/.40,0.,1.)
    front=front*front*(3.-2.*front)
    keel=.024*np.exp(-((z-.47)/.259)**2)+.008*np.exp(-((z-.55)/.141)**2)
    hollow=.031*np.exp(-((z-.685)/.085)**2)
    ax=x-front*(keel-hollow)
    top=profile(ax,_AXIAL_X,_AXIAL_TOP);bottom=profile(ax,_AXIAL_X,_AXIAL_BOTTOM)
    width=profile(ax,_AXIAL_X,_AXIAL_WIDTH)
    rz=np.maximum(.004,.5*(top-bottom));mid=.5*(top+bottom)
    altitude=(z-mid)/rz
    flank=width*(.924+.076*np.tanh(1.5*altitude))
    section=2.06+.38*np.exp(-((ax+.64)/.40)**2)
    d=((np.abs(y/flank)**section+np.abs(altitude)**section)**(1./section)-1.)*np.minimum(flank,rz)
    d=np.maximum(d,np.maximum(_AXIAL_X[0]-ax,ax-_AXIAL_X[-1]))
    for s in (-1.,1.):
        lead=.014 if s<0 else -.028
        yy=s*.159
        shapes=[
            # The folded thigh makes the turn of the haunch. A flattened hind
            # paw rests under the flank while the forefeet sit under the breast.
            (ellipsoid(x,y,z,(-.816,yy*1.15,.375),(.275,.142,.291),-.48),.045),
            (tapered_bone(x,y,z,(-1.007,yy*1.08,.365),(-.786,yy*1.29,.106),
                          .121,.074,.86),.051),
            (ellipsoid(x,y,z,(-.655,yy*1.15,.099),(.21,.087,.064),.03),.037),
            (tapered_bone(x,y,z,(-.284,yy*.79,.746),(.112+lead,yy*1.06,.51),
                          .078,.112,.91),.076),
            (tapered_bone(x,y,z,(.122+lead,yy*1.12,.523),(-.013+lead,yy*1.33,.257),
                          .109,.076,.91),.043),
            (tapered_bone(x,y,z,(-.012+lead,yy*1.33,.255),(.179+lead,yy*1.24,.103),
                          .071,.045,.93),.026),
            (ellipsoid(x,y,z,(.180+lead,yy*1.23,.100),(.053,.046,.052),-.40),.018),
            (ellipsoid(x,y,z,(.230+lead,yy*1.19,.080),(.072,.054,.045),-.07),.015),
        ]
        for toe in (-1.,0.,1.):
            tip_x=.292+lead-.010*abs(toe)
            shapes.append((ellipsoid(x,y,z,(tip_x,yy*1.19+.032*toe,.068),
                                     (.052,.023,.032),-.055),.007))
        for shape,blend in shapes:
            d=smooth_union(d,shape,blend)
        # Upper metacarpal tendons separate the three visible toe tips.
        groove=np.abs(np.abs(y-yy*1.19)-.016)
        paw=np.exp(-((x-(.282+lead))/.046)**4)*np.clip((z-.060)/.026,0.,1.)
        d+=.0048*paw*np.exp(-(groove/.0070)**2)
    # A shallow flank fold separates vastus lateralis from the tucked hind shin.
    h=np.clip((z-.13)/.44,0.,1.)
    fold_x=-.73+.176*np.sin(np.pi*h)-.05*h
    d+=.0048*np.exp(-((x-fold_x)/.018)**2)*np.sin(np.pi*h)**1.3*np.clip((np.abs(y)-.14)/.09,0.,1.)
    return d


def integrated_cat(x,y,z):
    # Extract a single isosurface through the chest, cervical spine and skull.
    cranium=face(x-HEAD_OFFSET[0],y,z-HEAD_OFFSET[2])
    return smooth_union(torso(x,y,z),cranium,.066)


def cervical_weights(points):
    x,_,z=points.T
    def ease(value):
        t=np.clip(value,0.,1.)
        return t*t*(3.-2.*t)
    # Cervical flexion follows the rising neural axis. A low height gate pins toes
    # and forearm even when their distal tips project forward beyond the chin.
    return ease((x+.65*z-.368)/.423)*ease((z-.34)/.36)


def pose_skin(points,weights):
    rel=points-np.array(NECK)
    angle=HEAD_TURN*weights
    c,s=np.cos(angle),np.sin(angle)
    return np.column_stack((c*rel[:,0]-s*rel[:,1],s*rel[:,0]+c*rel[:,1],rel[:,2]))+NECK


# Original sagittal stations informed by the Gayer-Anderson scan. The summit
# lies between the ears. The forward forehead and nasal dorsum form one plane.
_SKULL_X=np.array((-.044,.012,.084,.144,.217,.285,.34,.397,.446,.485,.529,.566,.592,.609,.621))
_SKULL_WIDTH=np.array((.012,.106,.147,.178,.193,.199,.202,.196,.179,.156,.127,.103,.079,.054,.012))
_SKULL_CROWN=np.array((1.181,1.292,1.391,1.445,1.48,1.495,1.492,1.472,1.447,1.414,1.362,1.306,1.264,1.234,1.208))
_SKULL_JAW=np.array((1.160,1.075,1.036,1.03,1.052,1.076,1.083,1.085,1.084,1.08,1.075,1.09,1.132,1.171,1.20))


def profile(x,stations,samples):
    # Cubic Hermite along the face avoids edges at adjoining sculpted cross sections.
    slopes=np.gradient(samples,stations)
    i=np.clip(np.searchsorted(stations,x)-1,0,len(stations)-2)
    width=stations[i+1]-stations[i]
    t=np.clip((x-stations[i])/width,0.,1.)
    return ((1.-t)**2*((1.+2.*t)*samples[i]+t*width*slopes[i])
            +t*t*((3.-2.*t)*samples[i+1]+(t-1.)*width*slopes[i+1]))


def eyelid_frame(side):
    n=np.array((.72,side*.683,.12)); n/=np.linalg.norm(n)
    lateral=np.array((.677,-side*.72,-.075))
    lateral-=n*np.dot(lateral,n);lateral/=np.linalg.norm(lateral)
    up=np.cross(n,lateral)*(-side)
    center=np.array((.505,side*.128,1.338))-n*.026
    return center,lateral,up,n


def orbit_coords(x,y,z,side):
    center,u,v,n=eyelid_frame(side)
    dx,dy,dz=x-center[0],y-center[1],z-center[2]
    def project(axis):
        return dx*axis[0]+dy*axis[1]+dz*axis[2]
    return project(u),project(v),project(n)


EYE_WIDTH=.0815
EYE_HEIGHT=.0275


def almond(u,v):
    # The canthi taper before the upper lid rises. Scale is one at the limbus.
    t=np.clip(np.abs(u)/EYE_WIDTH,0.,1.)
    h=EYE_HEIGHT*(1.-.20*t)*(1.+.055*np.tanh(v/.016))
    return np.sqrt((u/EYE_WIDTH)**2+(v/h)**2)


def lip_features(x,y,z):
    # A continuous lip incision runs across the muzzle and turns upwards
    # toward its corners. Its location follows the skin, independent of width.
    yy=np.abs(y)
    lateral=np.clip(yy/.12,0.,1.)
    lip_z=1.146-.013*np.sin(lateral*np.pi)+.014*lateral**1.8
    rear=np.maximum(.533-x,0.)
    seam=np.sqrt((z-lip_z)**2+(rear*.7)**2)
    philtrum=tapered_bone(x,y,z,(.613,0.,1.146),(.617,0.,1.202),0.,0.)
    return np.minimum(seam,philtrum)


def face(x,y,z):
    width=np.maximum(.007,profile(x,_SKULL_X,_SKULL_WIDTH))
    top=profile(x,_SKULL_X,_SKULL_CROWN);bottom=profile(x,_SKULL_X,_SKULL_JAW)
    # A narrow nasal dorsum separates the two slightly concave cheek planes.
    top=top+.024*np.exp(-((x-.495)/.106)**2-(y/.046)**2)
    mid=(top+bottom)*.5;rz=np.maximum(.005,(top-bottom)*.5)
    altitude=(z-mid)/rz
    # Faceted zygomatic plane narrowing into the mandible, and a shallow
    # cheek break above the mouth. Both are carved into the same head.
    cheek=width*(.927+.128*np.exp(-((altitude-.085)/.45)**2)+.12*np.tanh(1.7*altitude))
    cheek*=1.+.035*np.exp(-((z-1.170)/.044)**2-((x-.534)/.071)**2)
    exponent=2.22+.46*np.exp(-((x-.4)/.17)**2)
    norm=(np.abs(y/cheek)**exponent+np.abs(altitude)**exponent)**(1./exponent)
    d=(norm-1.)*np.minimum(cheek,rz)
    d=np.maximum(d,np.maximum(_SKULL_X[0]-x,x-_SKULL_X[-1]))
    # A low planar rhinarium is continuous with the nasal dorsum. Its broad
    # upper edge folds back over two oblique nostril slits and tapers below.
    forward=.618+.16*(z-1.201)-.05*np.abs(y)
    sidewall=(np.abs(y)-(.011+.72*(z-1.180)))*.82
    leather=-smooth_union(-(z-1.240),-(1.180-z),.006)
    leather=-smooth_union(-leather,-sidewall,.007)
    leather=-smooth_union(-leather,-(x-forward),.008)
    leather=np.maximum(leather,.575-x)
    d=smooth_union(d,leather,.009)
    for side in (-1.,1.):
        slot_z=z-side*.19*(y-side*.032)
        nostril=ellipsoid(x,y,slot_z,(.616,side*.033,1.225),(.012,.013,.0050),-.34)
        d=-smooth_union(-d,nostril,.0031)
    d+=.0043*np.exp(-(lip_features(x,y,z)/.009)**2)
    # Seven whisker follicles are shallow depressions in each muzzle plane.
    for fx,fz in ((.502,1.181),(.525,1.182),(.549,1.180),(.513,1.167),
                  (.537,1.167),(.561,1.166),(.529,1.154)):
        d+=.0028*np.exp(-((x-fx)/.007)**2-((z-fz)/.0055)**2)*np.clip((np.abs(y)-.037)/.035,0.,1.)
    for side in (-1.,1.):
        u,v,n=orbit_coords(x,y,z,side)
        r=almond(u,v)
        # Hollow the orbital opening inward. The concave shelf meets the
        # original supraorbital bone at a tangent, including both canthi.
        depth=-.019+.016*np.minimum(r,3.)**3.3
        d=-smooth_union(-d,depth-n,.012)
        # The upper lid sweeps laterally into a fine supraorbital crease.
        u2=u/(1.20*EYE_WIDTH)
        brow_z=.009+.036*np.sqrt(np.maximum(.0,1.-u2*u2))-.003*u2
        brow=np.clip((1.07-np.abs(u2))/.20,0.,1.)
        d+=.0040*brow*np.exp(-((v-brow_z)/.0069)**2)*np.exp(-((n-.014)/.040)**2)
    return d


def facial_ink(verts):
    x,y,z=verts.T
    # Nasal leather, nostrils and the mouth seam absorb the cyan sweep. The
    # same soft control tapers around the eyelids and the whisker follicles.
    # A dark triangular leather plane follows the end of the nasal wedge.
    alt=np.clip((z-1.212)/.029,-1.,1.)
    nose=np.sqrt(((x-.617)/.021)**2+(y/(.034+.018*alt))**2+((z-1.209)/.034)**2)
    ink=.97*np.clip((1.09-nose)/.28,0.,1.)
    ink=np.maximum(ink,.96*np.exp(-(lip_features(x,y,z)/.011)**2))
    for s in (-1.,1.):
        u,v,dist=orbit_coords(x,y,z,s)
        rim=.92*np.exp(-((almond(u,v)-1.035)/.165)**2)*np.exp(-((dist-.005)/.035)**2)
        ink=np.maximum(ink,rim)
        for fx,fy,fz in ((.525,.144,1.182),(.548,.117,1.177),(.517,.148,1.164),
                         (.542,.132,1.157),(.497,.153,1.177)):
            spot=np.exp(-(((x-fx)/.0085)**2+((y-s*fy)/.017)**2+((z-fz)/.006)**2))
            ink=np.maximum(ink,.63*spot)
    return ink


def ear_section(side):
    """A closed triangular pinna with a hollow forward concha and a rolled helix."""
    z0=EAR_BASE[2]-.041
    height=.291 if side<0 else .286
    levels,samples=50,82
    vertices=[];faces=[];thickness=[]
    for j in range(levels):
        t=j/(levels-1)
        # The outside edge rises nearly upright. The inside edge tapers inward
        # from a broad triangular foot, leaving a lowered saddle between ears.
        cx=EAR_BASE[0]+(.003 if side<0 else -.003)+.03*t
        cy=side*(EAR_BASE[1]+.054*t)
        heel=.66+.34*np.sin(.5*np.pi*min(1.,t/.24))
        ry=heel*(.112*(1.-t)**.71+.007)
        rx=heel*(.091*(1.-t)**.76+.005)
        hollow=np.sin(np.pi*t)**.72
        for k in range(samples):
            a=math.tau*k/samples;co,si=math.cos(a),math.sin(a)
            shell=max(co,0.)
            front=co-1.48*shell**3.7*hollow
            # The inner ridge sweeps from the ear canal toward the lateral lip.
            # Two separate reliefs shape the antihelix and the basal tragus.
            antihelix=.27*np.exp(-((side*si-(.05+.62*t))/.19)**2-((t-.38)/.35)**2)
            tragus=.34*np.exp(-((side*si+.45)/.22)**2-((t-.27)/.16)**2)
            front+=shell**1.8*(antihelix+tragus)
            ear_x=cx+rx*front-.031*side*si*(1.-t)
            ear_y=cy+ry*si;ear_z=z0+height*t+.028*side*si*(1.-t)
            vertices.append((ear_x,ear_y,ear_z))
            thickness.append(2.*ry*max(.08,abs(co)))
            if j:
                q=(j-1)*samples+k;n=(j-1)*samples+(k+1)%samples
                faces.append((q,n,n+samples,q+samples))
    for j, bottom in ((0,True),(levels-1,False)):
        center=len(vertices)
        ring=np.array(vertices[j*samples:(j+1)*samples])
        vertices.append(tuple(ring.mean(axis=0)))
        thickness.append(max(.008,max(ring[:,1])-min(ring[:,1])))
        for k in range(samples):
            a=j*samples+k; b=j*samples+(k+1)%samples
            faces.append((center,b,a) if bottom else (center,a,b))
    return np.array(vertices),faces,np.array(thickness)


TAIL_POINTS=np.array([TAIL_ROOT,(-1.17,.067,.429),(-1.24,.012,.297),(-1.257,-.097,.168),
                      (-1.166,-.223,.106),(-.998,-.298,.091),(-.804,-.325,.083),
                      (-.583,-.325,.078),(-.436,-.298,.077),(-.350,-.251,.106)])
TAIL_RADII=np.array((.087,.083,.074,.064,.054,.047,.041,.036,.029,.021))


def tail(x,y,z):
    points = np.pad(TAIL_POINTS,((1,1),(0,0)),mode='edge')
    radii = np.pad(TAIL_RADII,(1,1),mode='edge')
    centers, widths = [], []
    for j in range(1,len(points)-2):
        for t in (0.,.25,.5,.75):
            a,b,c,d = points[j-1:j+3]
            centers.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
            widths.append((1.-t)*radii[j]+t*radii[j+1])
    centers.append(TAIL_POINTS[-1]); widths.append(TAIL_RADII[-1])
    distance = np.full(np.broadcast_shapes(x.shape,y.shape,z.shape),np.inf)
    for j in range(len(centers)-1):
        distance = np.minimum(distance,tapered_bone(x,y,z,centers[j],centers[j+1],widths[j],widths[j+1]))
    return distance


def rest_head(p):
    x,y,z=np.asarray(p)+HEAD_OFFSET
    dx,dy=x-NECK[0],y-NECK[1]
    c,s=math.cos(HEAD_TURN),math.sin(HEAD_TURN)
    return NECK[0]+c*dx-s*dy,NECK[1]+s*dx+c*dy,z


def surface_net(fn, bounds, step):
    """Dual cell centres interpolate the sign-changing edges of a uniform metric field."""
    axes=[np.arange(lo+step*.173,hi+step,step) for lo,hi in bounds]
    samples=fn(*np.ix_(*axes))
    dims=np.array(samples.shape)-1
    slices=[tuple(slice(v,v+int(n)) for v,n in zip(c,dims)) for c in CORNERS]
    inside=np.stack([samples[s]<0 for s in slices])
    cells=np.argwhere(inside.any(axis=0)&~inside.all(axis=0))
    values=np.stack([samples[tuple((cells+c).T)] for c in CORNERS],axis=1)
    place=np.zeros_like(cells,dtype=float)
    counts=np.zeros(len(cells))
    for a,b in EDGES:
        use=(values[:,a]<0)!=(values[:,b]<0)
        t=values[use,a]/(values[use,a]-values[use,b])
        place[use]+=CORNERS[a]+t[:,None]*(CORNERS[b]-CORNERS[a])
        counts[use]+=1
    cell_points=cells+place/counts[:,None]
    vertices=np.array([a[0] for a in axes])+step*cell_points
    ids=np.full(dims,-1,dtype=np.int32)
    ids[tuple(cells.T)]=np.arange(len(cells))
    faces=[]
    for axis in range(3):
        low=[slice(None)]*3; high=low.copy()
        low[axis]=slice(None,-1); high[axis]=slice(1,None)
        start=samples[tuple(low)];end=samples[tuple(high)]
        grid=np.argwhere((start<0)!=(end<0))
        j=(axis+1)%3; k=(axis+2)%3
        columns=[]
        for dj,dk in ((-1,-1),(0,-1),(0,0),(-1,0)):
            c=grid.copy();c[:,j]+=dj;c[:,k]+=dk
            columns.append(ids[tuple(c.T)])
        quads=np.stack(columns,axis=1)
        assert (quads>=0).all()
        reverse=start[tuple(grid.T)]>0
        quads[reverse]=quads[reverse][:,::-1]
        faces.extend(quads.tolist())
    # Integrate occupied cells along Y for the physical thickness at each X/Z.
    thickness=(samples<0).sum(axis=1)*step
    ix=np.clip(np.rint(cell_points[:,0]).astype(int),0,len(axes[0])-1)
    iz=np.clip(np.rint(cell_points[:,2]).astype(int),0,len(axes[2])-1)
    thick=np.maximum(step*.54,thickness[ix,iz])
    return vertices, faces, thick


def contour_cat(axes):
    """Contour the six faces of each cell consistently, including eyelid and lip creases."""
    samples=integrated_cat(*np.ix_(*axes))
    samples=np.copysign(np.maximum(np.abs(samples),.000055),samples)
    dims=np.array(samples.shape)-1
    intervals=[np.diff(a) for a in axes]
    corners=np.stack([samples[tuple(slice(d,d+int(n)) for d,n in zip(c,dims))] for c in CORNERS])
    cells=np.argwhere((corners.min(axis=0)<0)&(corners.max(axis=0)>=0))
    lattice=(np.arange(samples.size).reshape(samples.shape))
    vertex_cache={}; vertices=[];faces=[]
    edge_index={tuple(sorted(edge)):i for i,edge in enumerate(EDGES)}
    panels=([0,1,3,2],[4,5,7,6],[0,1,5,4],[2,3,7,6],[0,2,6,4],[1,3,7,5])
    patterns={}
    for cell in cells:
        points=cell+CORNERS
        origin=np.array([axes[i][cell[i]] for i in range(3)])
        spacing=np.array([intervals[i][cell[i]] for i in range(3)])
        corner=tuple(points.T)
        values=samples[corner];solid=values<0
        bitmap=sum(int(v)<<i for i,v in enumerate(solid))
        flags=tuple(values[p].sum()<0 for p in panels)
        cache_key=bitmap,flags
        if cache_key not in patterns:
            links={}
            for panel,center_inside in zip(panels,flags):
                edges=[edge_index[tuple(sorted((panel[i-1],panel[i])))] for i in range(4)]
                crossed=[edges[i] for i in range(4) if solid[panel[i]]!=solid[panel[i-1]]]
                if len(crossed)==2:
                    pairs=[crossed]
                elif len(crossed)==4:
                    pairs=[(edges[i],edges[(i+1)%4]) for i in range(4) if solid[panel[i]]!=center_inside]
                else: continue
                for i,j in pairs:
                    links.setdefault(i,[]).append(j);links.setdefault(j,[]).append(i)
            rings=[]
            for begin in sorted(links):
                if any(begin in ring for ring in rings): continue
                ring=[begin];previous=None;edge=begin
                while True:
                    path=links[edge];other=path[1] if path[0]==previous else path[0]
                    if other==begin:break
                    ring.append(other);previous,edge=edge,other
                rings.append(ring)
            patterns[cache_key]=rings
        lattice_ids=lattice[corner]
        grad=np.array([values[CORNERS[:,i]==1].sum()-values[CORNERS[:,i]==0].sum() for i in range(3)])/spacing
        for ring in patterns[cache_key]:
            ids=[]
            for edge in ring:
                a,b=EDGES[edge]; key=(lattice_ids[a],lattice_ids[b])
                idx=vertex_cache.get(key)
                if idx is None:
                    f=values[a]/(values[a]-values[b])
                    p=origin+spacing*(CORNERS[a]+f*(CORNERS[b]-CORNERS[a]))
                    idx=len(vertices);vertices.append(p);vertex_cache[key]=idx
                ids.append(idx)
            coords=np.array([vertices[i] for i in ids])
            normal=np.sum(np.cross(coords-coords[0],np.roll(coords,-1,axis=0)-coords[0]),axis=0)
            if np.dot(normal,grad)<0:ids.reverse()
            if len(ids)<=4:
                faces.append(ids)
            else:
                center=len(vertices);vertices.append(coords.mean(axis=0))
                faces.extend((ids[i-1],ids[i],center) for i in range(len(ids)))
    verts=np.array(vertices)
    j,k=[np.clip(np.searchsorted(axis,verts[:,i]),0,len(axis)-1)
         for i,axis in ((0,axes[0]),(2,axes[2]))]
    thick=((samples<0)*np.gradient(axes[1])[None,:,None]).sum(axis=1)
    return verts,faces,np.maximum(.007,thick[j,k])


@lru_cache(maxsize=1)
def body_sections():
    # Finer axial samples resolve the recessed eyes and muzzle; the broad ribcage
    # and upper thighs use larger cells. Shared grid indices weld the two regions.
    axes=(np.r_[np.arange(-1.301,-.355,.025),np.arange(-.346,.243,.0175),
                   np.arange(.253,.493,.014),np.arange(.503,.92,.0079)],
          np.r_[np.arange(-.410,-.224,.017),np.arange(-.220,.222,.0097),np.arange(.234,.43,.017)],
          np.r_[np.arange(-.041,.136,.0103),np.arange(.146,.638,.020),
                np.arange(.652,1.305,.0077)])
    return {
        'BODY':contour_cat(axes),
        'EAR_NEAR':ear_section(-1.),
        'EAR_FAR':ear_section(1.),
        'TAIL':surface_net(tail,((-1.43,-.26),(-.43,.23),(.011,.638)),.0178),
    }


def sculpted_lids(side):
    """Anatomical upper/lower rims grafted into the smooth orbital shelf."""
    center,lateral,up,normal=eyelid_frame(side)
    count,steps=112,12
    vertices=[];faces=[]
    for j in range(count):
        t=j*math.tau/count;c=math.cos(t);s=math.sin(t)
        upper=max(0.,s)
        w=(.052+.102*upper)*(1.-.33*abs(c))+.012*max(-c,0.)
        for k in range(steps):
            a=k*math.tau/steps
            r=1.045+w*math.cos(a)
            u=EYE_WIDTH*c*r
            v=EYE_HEIGHT*s*r*(1.-.20*abs(c))*(1.+.055*s)
            depth=-.0034+(.0055+.006*upper)*(1.-.34*abs(c))*math.sin(a)
            vertices.append(center+u*lateral+v*up+depth*normal)
            n=(j+1)%count;m=(k+1)%steps
            quad=(j*steps+k,n*steps+k,n*steps+m,j*steps+m)
            faces.append(quad if side<0 else quad[::-1])
    return np.array(vertices),faces,np.full(len(vertices),.012)


def cat_eye(side):
    """Single outward-facing planar cornea seated behind the sculpted eyelid."""
    center,lateral,up,normal=eyelid_frame(side)
    center=center-normal*.004
    rings,sides=7,48
    vertices=[center];uvs=[(.5,.5)]
    for i in range(1,rings+1):
        for j in range(sides):
            a=math.tau*j/sides
            qx=i/rings*math.cos(a); qy=i/rings*math.sin(a)
            x=EYE_WIDTH*qx
            y=EYE_HEIGHT*qy*(1.-.20*abs(qx))*(1.+.055*math.tanh(qy/.38))
            vertices.append(center+x*lateral+y*up)
            uvs.append((.5+.5*qx,.5+.5*y/EYE_HEIGHT))
    faces=[]
    for j in range(sides):
        a=1+j; b=1+(j+1)%sides
        faces.append((0,a,b))
        for i in range(rings-1):
            faces.extend(((a,a+sides,b+sides),(a,b+sides,b)))
            a+=sides;b+=sides
    pos=np.asarray(vertices)
    for i,f in enumerate(faces):
        a,b,c=pos[list(f)]
        if np.dot(np.cross(b-a,c-a),normal)<0: faces[i]=f[::-1]
    return pos,faces,np.full(len(pos),.003),np.array(uvs)


def append_surface(group, verts, faces, thickness, local, scale, mirror, head_part=False, eye_uv=None, ink=None):
    """Author valid tangent UVs and a separate metric thickness channel."""
    first=len(group.vertices)
    if ink is None:
        ink=np.zeros(len(verts))
    if head_part:
        verts=np.array([rest_head(v) for v in verts])
    group.vertices.extend(local(*p) for p in verts)
    triangles=[]
    for face in faces:
        if len(face)==3:
            triangles.append(face)
            continue
        a,b,c,d=face
        # Shorter diagonals minimise distortion on strongly curved quads.
        if np.dot(verts[a]-verts[c],verts[a]-verts[c]) <= np.dot(verts[b]-verts[d],verts[b]-verts[d]):
            triangles.extend(((a,b,c),(a,c,d)))
        else:
            triangles.extend(((a,b,d),(b,c,d)))
    tris=np.asarray(triangles,dtype=int)
    if mirror:
        tris=tris[:,::-1]
    points=verts[tris]
    normals=np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])
    areas=np.linalg.norm(normals,axis=1)
    if np.min(areas)<1.e-11:
        raise ValueError('Degenerate cat surface triangle')
    # A separate charts projection per face keeps even near-vertical patches nondegenerate.
    if eye_uv is None:
        omit=np.argmax(np.abs(normals),axis=1)
        cols=np.array(((1,2),(2,0),(0,1)))[omit]
        uv=np.take_along_axis(points,cols[:,None,:],axis=2)
    else:
        uv=eye_uv[tris]
    group.faces.extend(map(tuple,tris+first))
    group.smooth.extend([True]*len(tris))
    group.uvs.extend(uv.ravel().tolist())
    if not hasattr(group,'metric_uvs'):
        group.metric_uvs=[]
    group.metric_uvs.extend(np.stack((thickness[tris]*scale,1.-ink[tris]),axis=2).ravel().tolist())


def build_reclining_cat(mesh, local, suffix, scale, mirror):
    ear_near=(EAR_BASE[0]+.016,-EAR_BASE[1],EAR_BASE[2])
    ear_far=(EAR_BASE[0]-.012,EAR_BASE[1],EAR_BASE[2])
    pivots={'BODY':(-.33,0.,.025),'HEAD':NECK,'EYES':NECK,'TAIL':TAIL_ROOT,
            'EAR_NEAR':rest_head(ear_near),'EAR_FAR':rest_head(ear_far)}
    for part,(vertices,faces,thickness) in body_sections().items():
        group=mesh('CAT_'+part+'_'+suffix,'cat_projection_skin')
        group.pivot=local(*pivots[part])
        ink=None
        if part=='BODY':
            weights=cervical_weights(vertices)
            group.turn_weights=weights.tolist()
            group.head_pivot=local(*NECK)
            ink=facial_ink(vertices-HEAD_OFFSET)
            vertices=pose_skin(vertices,weights)
        append_surface(group,vertices,faces,thickness,local,scale,mirror,
                       head_part=part in ('EAR_NEAR','EAR_FAR'),ink=ink)
    lids=mesh('CAT_HEAD_'+suffix,'cat_projection_skin')
    lids.pivot=local(*NECK)
    for side in (-1.,1.):
        lv,lf,lt=sculpted_lids(side)
        append_surface(lids,lv,lf,lt,local,scale,mirror,head_part=True,ink=np.full(len(lv),.86))
    eyes=mesh('CAT_EYES_'+suffix,'cat_projection_eye')
    eyes.pivot=local(*NECK)
    for side in (-1.,1.):
        verts,faces,thickness,uv=cat_eye(side)
        append_surface(eyes,verts,faces,thickness,local,scale,mirror,head_part=True,eye_uv=uv)
