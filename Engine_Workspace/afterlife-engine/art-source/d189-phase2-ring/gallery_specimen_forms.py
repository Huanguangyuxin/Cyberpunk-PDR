"""Editable plant forms for an existing planting station, in local metres."""
import math
import random
from botanical_specimens import (
    Specimen, V, UP, GOLDEN, arch, bell, flat, palm, nest, feather, prayer, satin,
)


class GallerySpecimen(Specimen):
    """Leaf grids and tubular shoots occupy the two original material surfaces."""

    def __init__(self, name):
        self.random = random.Random(name)
        self.batches = {key: ([], [], []) for key in ('leaf', 'stalk')}
        self.basal_stems = []

    def stem(self, path, radius, *args, **options):
        base = path(0)
        if abs(base.z) < .008 and not any((base-other).length < .028 for other, _ in self.basal_stems):
            self.basal_stems.append((base, radius))
        super().stem(path, radius, *args, **options)


    def grid(self, rows, tile, reverse=False, lower=False):
        vertices, faces, uv = self.batches['stalk' if tile == 'stem' else 'leaf']
        offset = len(vertices)
        width = len(rows[0])
        for j, row in enumerate(rows):
            for i, p in enumerate(row):
                vertices.append(p)
                # The existing leaf maps cover one whole lamina. Sampling atlas
                # quadrants here would move its midrib away from the leaf fold.
                uv.append((i/(width-1), j/(len(rows)-1)))
                if j and i:
                    q = offset+j*width+i
                    face = (q-width-1, q-width, q, q-1)
                    faces.append(face[::-1] if reverse else face)

    def blade(self, path, width, across, tile, profile, **options):
        # The original shader is double-sided. Thin blades only need one
        # curved surface. Large leaves retain the authored folds and margin.
        options['thick'] = False
        if tile == 'feather':
            options['rows'] = 10
        super().blade(path, width, across, tile, profile, **options)


def elephant_ear(s):
    phase = s.random.uniform(0, math.tau)
    for k in range(6):
        azimuth = phase+k*GOLDEN
        axis = flat(azimuth)
        side = flat(azimuth+math.pi/2)
        height = s.random.uniform(.38, .82)
        spread = s.random.uniform(.13, .30)
        stalk = arch(V(), axis*spread, height, .06)
        s.stem(stalk, .010, tip=.62, rings=13)
        length = s.random.uniform(.27, .44)
        width = length*s.random.uniform(.37, .46)
        rows = []
        for j in range(25):
            t = j/24
            core = stalk(1)+axis*(length*t)+UP*(length*(.18*bell(t)-.59*t*t))
            half_width = width*(.015+bell(t**.68)**.88)
            row = []
            for i in range(13):
                u = (i-6)/6
                # Two basal lobes project behind the petiole insertion. The
                # margin curves back at the shoulders and falls to a long tip.
                lobe = abs(u)**1.4*math.exp(-((t-.17)/.17)**2)
                margin = .029*math.sin(29*t+azimuth+u)*abs(u)**3
                fold = (.17*(1-abs(u))**3-.14*u*u+.23*u*math.sin(2*t+azimuth)+margin)*half_width
                row.append(core+side*(half_width*u)-axis*(width*1.19*lobe)+UP*(fold+width*.41*lobe))
            rows.append(row)
        # The breadth axis runs counter-clockwise around the upright petiole.
        s.grid(rows, 'shield', reverse=True)


def linear_hoya(s):
    # Opposite pairs of narrow succulent leaves on unequally long pendants.
    for k in range(5):
        angle = k*GOLDEN+s.random.uniform(-.25, .25)
        along = flat(angle)
        side = flat(angle+math.pi/2)
        length = s.random.uniform(.34, .77)
        spread = s.random.uniform(.11, .23)
        def shoot(t):
            return along*(spread*(1-math.exp(-5*t)))+side*(.024*t*math.sin(6*t+angle))-UP*(length*t)
        s.stem(shoot, .0032, tip=.38, rings=17, sides=6)
        for node in range(1, 12):
            t = node/12
            rotation = angle+1.40*node
            outward = flat(rotation)
            for sign in (-1, 1):
                blade_length = s.random.uniform(.038, .059)*(1-.23*t)
                delta = blade_length*(outward*(.51*sign)-UP*.85)
                s.blade(arch(shoot(t), delta, 0, .007), .0038, flat(rotation+math.pi/2),
                        'satin', lambda v: .07+bell(v**.72)**.51,
                        rows=7, columns=4, pleat=.45)


def mounted_antler(s):
    # Shield fronds clasp the underside of the existing lip. Fertile blades
    # sprout just below their shared crown and fork twice towards the ground.
    for k in range(3):
        offset = (k-1)*.068
        def shield(t):
            return V(offset*(.24+t*.76), .015+.06*bell(t), -.14*t)
        s.blade(shield, .094, V(1, .14, offset), 'shield',
                lambda t: .05+bell(t**.82)**.61, rows=18, columns=8, phase=k)
        s.stem(arch(V(offset*.19, 0, 0), V(offset*.20, .027, -.061), 0),
               .0060, tip=.38, rings=6, sides=6)
    def fork(root, direction, length, width, level):
        reach = V(math.sin(direction)*length, .034+.020*level, -math.cos(direction)*length)
        path = arch(root, reach, 0, .018)
        across = V(math.cos(direction), .16, math.sin(direction))
        profile = (lambda t: .70+.27*bell(t)) if level<2 else (lambda t: .04+.96*(1-t**2.2))
        s.blade(path, width, across, 'antler', profile, rows=12, columns=6,
                phase=direction+level)
        if level<2:
            for side in (-1, 1):
                fork(path(.97), direction+side*s.random.uniform(.30, .52),
                     length*s.random.uniform(.68, .81), width*.68, level+1)
    for k in range(5):
        angle = (k-2)*.44+s.random.uniform(-.10, .10)
        fork(V((k-2)*.014, .031, -.040), angle, s.random.uniform(.17,.24), .033, 0)


FORMS = {
    'palm': palm, 'nest': nest, 'feather': feather, 'prayer': prayer,
    'arrow': elephant_ear, 'satin': satin, 'hoya': linear_hoya, 'antler': mounted_antler,
}


class ConservatorySpecimen(GallerySpecimen):
    """Folded, species-specific blades and a separate crown/rhizome for the gallery only."""

    def __init__(self,name,species):
        super().__init__(name)
        self.species=species
        self.canopy_lean=self.random.uniform(-.21,.24)
        self.phase=self.random.uniform(0,math.tau)
        self.leaf_number=0

    def blade(self,path,width,across,tile,profile,**options):
        self.leaf_number+=1
        initial=self.random.uniform(-.13,.13)
        twist=self.random.uniform(-.63,.62)
        shift=self.random.uniform(-.090,.090)
        phase=self.random.uniform(-.7,.7)
        def curved(t):
            axis=across(t) if callable(across) else across
            sway=(shift*t*t+.021*math.sin(t*6+phase)*t)*min(.46,2.5*width)
            return path(t)+axis*sway
        def rolled(t):
            axis=across(t) if callable(across) else across
            tangent=(curved(min(1,t+.002))-curved(max(0,t-.002))).normalized()
            axis=(axis-tangent*axis.dot(tangent)).normalized()
            theta=initial+twist*t**1.45
            return axis*math.cos(theta)+tangent.cross(axis)*math.sin(theta)
        # Broad leaves have a distinct lower epidermis, principally visible
        # on the rolled distal third; fine leaflets remain double-sided.
        options['thick']=tile=='prayer' or (tile in ('nest','satin') and self.leaf_number%3==1)
        if tile=='feather':options['rows']=11
        Specimen.blade(self,curved,width,rolled,tile,profile,**options)

    def grid(self,rows,tile,reverse=False,lower=False):
        from conservatory_bed import atlas_uv
        if tile=='stem':
            return super().grid(rows,tile,reverse,lower)
        self._tile_rows(rows,reverse,lower,atlas_uv)
        # The custom peltate blade uses an off-centre petiole insertion and
        # constructs its own folded sheet. Give it an actual thin abaxial side.
        if self.species=='arrow' and tile=='shield' and not lower:
            self._tile_rows([[p-V(0,0,.0009) for p in row] for row in rows],not reverse,True,atlas_uv)

    def _tile_rows(self,rows,reverse,lower,atlas_uv):
        vs,faces,uv=self.batches['leaf']
        off=len(vs); cols=len(rows[0]); nrows=len(rows)
        for j,row in enumerate(rows):
            t=j/(nrows-1)
            for i,p in enumerate(row):
                u=i/(cols-1)
                vs.append(p)
                uv.append(atlas_uv(self.species,lower,u,t))
                if i and j:
                    k=off+j*cols+i
                    face=(k-cols-1,k-cols,k,k-1)
                    faces.append(face[::-1] if reverse else face)

    def mature_crown(self):
        # Tapered, overlapping leaf sheaths join the shoots into a fleshy
        # crown. Old sheaths arc out to the soil under their living fronds.
        if self.species in ('hoya','satin','antler'):return
        if self.species=='palm':
            bases=(V(-.17,-.025),V(.16,.03))
        else:
            bases=(V(),)
        for base in bases:
            for i in range(8):
                az=i*GOLDEN+self.phase
                d=flat(az)
                scale=self.random.uniform(.68,1.31)
                h=(.062 if self.species=='palm' else .042)*scale
                root=base+d*.011
                def sheath(t):
                    return root+d*(.014+.035*scale*t*t)+UP*(h*(1-t)+.011*bell(t)-.018*t*t)
                self.stem(sheath,.010*scale,.12,rings=8,sides=6)
        # Apply a small common phototropic lean while preserving the embedded
        # roots. The upper half of each mature clump has its own inclination.
        for vs,_,_ in self.batches.values():
            for p in vs:
                p.x+=self.canopy_lean*max(0,p.z)**1.6


def reed_palm_underplant(specimen, name):
    """Add a clumping Chamaedorea behind the original floor-pot specimen."""
    palm=ConservatorySpecimen(name+'_reed_palm','palm')
    rng=palm.random
    phase=rng.uniform(0,math.tau)
    for cane,nominal_height in enumerate((1.48,.83,1.19,1.37)):
        angle=phase+cane*GOLDEN
        axis=flat(angle)
        root=V(.10*axis.x,.055*axis.y-.06)
        height=nominal_height*rng.uniform(.94,1.06)
        lean=axis*rng.uniform(.09,.23)
        def trunk(t):
            return root+UP*(height*t)+lean*(.30*t+.70*t*t)
        radius=rng.uniform(.007,.010)
        palm.stem(trunk,radius,.60,rings=22,sides=8)
        # Raised leaf scars interrupt the smooth exposed lower internodes.
        for node in range(1,8):
            level=node/9
            collar=lambda t: trunk(level+.004*t)
            palm.stem(collar,radius*(1-.4*level)*1.19,.90,rings=2,sides=8)
        for rank in range(3):
            direction=flat(angle+rank*GOLDEN+rng.uniform(-.23,.23))
            sideways=V(-direction.y,direction.x)
            base=trunk(.72+.13*rank)
            reach=rng.uniform(.27,.38)*(1-.10*rank)
            rachis=arch(base,direction*reach,.045+.061*rank,.11)
            palm.stem(rachis,.0038,.18,rings=13,sides=6)
            # The paired pinnae emerge at slightly staggered points along
            # the rachis. Their crease, roll and sag set the facet normals.
            for pair in range(5):
                order=pair/4
                for side in (-1,1):
                    start=rachis(.24+.163*pair+.018*side)
                    outward=(direction*(.38+.36*order)+sideways*side).normalized()
                    length=rng.uniform(.100,.157)*(1-.19*order)
                    tip_drop=length*(.35+.43*(1-order))
                    blade=arch(start,outward*length,-tip_drop,.052+.016*rank)
                    across=V(-outward.y,outward.x,rng.uniform(-.28,.38))
                    palm.blade(blade,.013+.004*(1-order),across,'palm',
                               lambda t:.007+.99*bell(t)**.78,rows=9,columns=4,pleat=.31)

    # Use only the footprint the original plant already occupied. In particular
    # the high fronds must never reach farther into a corridor bottleneck.
    original=[p for verts,_,_ in specimen.batches.values() for p in verts]
    companion=[p for verts,_,_ in palm.batches.values() for p in verts]
    for axis in (0,1):
        factor=min(1.,min(p[axis] for p in original)/min(p[axis] for p in companion),
                   max(p[axis] for p in original)/max(p[axis] for p in companion))
        for p in companion:
            p[axis]*=factor
        for p,_ in palm.basal_stems:
            p[axis]*=factor
    for group,(verts,faces,uv) in palm.batches.items():
        out,out_faces,out_uv=specimen.batches[group]
        offset=len(out)
        out.extend(verts)
        out_faces.extend(tuple(offset+i for i in face) for face in faces)
        out_uv.extend(uv)
    specimen.basal_stems.extend(palm.basal_stems)


def orangery_nest(s):
    """Juvenile leaves emerge erect; the long lower ranks unfold across the bed."""
    rng=s.random
    for i in range(14):
        age=i/13
        a=s.phase+i*GOLDEN+rng.uniform(-.22,.22)
        axis=V(math.cos(a),.65*math.sin(a),0)
        side=flat(a+math.pi/2)
        shoulder=(.045+.46*age)*rng.uniform(.85,1.14)
        base=axis*(.009+.027*age)
        rise=(.48-.105*age)*rng.uniform(.88,1.15)
        arch_height=.045+.18*age
        droop=.015+.14*age**1.6
        def spine(t):
            return base+axis*(shoulder*t*(.60+.40*t))+UP*(rise*t+arch_height*bell(t)-droop*t**3)
        width=(.025+.041*bell(.15+.75*age))*rng.uniform(.81,1.19)
        def profile(t):
            return .017+.98*bell(t**1.25)**.70
        s.blade(spine,width,side,'nest',profile,rows=30,columns=9,
                phase=a,edge_kind='ruffle',pleat=.36,ripple=.11)
        if i%3==0:
            def visible_rib(t):
                q=.10+t*.75
                return spine(q)+UP*.0022
            s.stem(visible_rib,.0025,tip=.26,rings=14,sides=6)
    for i in range(2):
        d=flat(s.phase+1.8*i)
        def crozier(t):
            return d*(.027*t)+UP*(.14*t)
        s.stem(crozier,.007,tip=.54,rings=9)


def case_nest(s):
    """A loose Asplenium rosette: curled inner blades and recurved outer fronds."""
    rng=s.random
    for i in range(13):
        age=i/12; a=s.phase+i*GOLDEN+rng.uniform(-.28,.29)
        axis=flat(a); side=flat(a+math.pi/2)
        base=axis*(.006+.039*age)
        reach=(.04+.52*age)*rng.uniform(.76,1.21)
        rise=(.34+.18*bell(age))*rng.uniform(.81,1.22)
        drop=(.08+.42*age**1.16)*rng.uniform(.77,1.19)
        sweep=rng.uniform(-.086,.088)
        def spine(t):
            return base+axis*(reach*t**1.31)+side*(sweep*t*t)+UP*(rise*t+.24*bell(t)-drop*t**2.18)
        width=rng.uniform(.041,.077)*(.67+.36*bell(.09+.78*age))
        twist=rng.uniform(-1.08,1.14); phase=rng.uniform(0,math.tau)
        waves=rng.uniform(2.05,3.15); rows=[]
        for j in range(38):
            t=j/37
            tangent=(spine(min(1,t+.002))-spine(max(0,t-.002))).normalized()
            across=(side-tangent*side.dot(tangent)).normalized()
            normal=tangent.cross(across).normalized()
            theta=.23*math.sin(phase)+twist*t**1.35
            across,normal=across*math.cos(theta)+normal*math.sin(theta),normal*math.cos(theta)-across*math.sin(theta)
            full=width*(.009+.99*bell(t**1.08)**.85)
            row=[]
            for k in range(11):
                u=(k-5)/5; rim=abs(u)
                wave=math.sin(math.tau*(waves*t+.09*t*t)+phase+.60*u)
                # An undulate outline and a rolled rim continue across the
                # blade. The midrib stays smooth and the tip twists as one.
                half=full*(1+.14*wave*rim**2)
                cup=(.26+.18*math.cos(phase+t*4))*(1-u*u)+.32*wave*rim**2.6
                row.append(spine(t)+across*(u*half)+normal*(full*cup))
            rows.append(row)
        s.grid(rows,'nest',reverse=True)
    for i in range(2):
        d=flat(s.phase+2.2*i); h=.16+.086*i; radius=.017+.007*i
        def crozier(t):
            return d*(.025*t)+UP*(h*t)
        s.stem(crozier,.007,tip=.62,rings=11)
        def coil(t):
            theta=math.tau*1.11*t; r=radius*(1-.73*t)
            return crozier(1)+d*(radius-r*math.cos(theta))+UP*(r*math.sin(theta))
        s.stem(coil,.0055,.44,rings=23,sides=7)


def orangery_arrow(s):
    """Peltate Alocasia with rounded basal ears and a long deflexed drip tip."""
    rng=s.random
    for i in range(7):
        age=i/6; a=s.phase+i*GOLDEN+rng.uniform(-.28,.30)
        axis=flat(a); side=flat(a+math.pi/2)
        heel=axis*(.012+.027*age)
        stalk=arch(heel,axis*(.06+.25*age),rng.uniform(.50,.74)-.27*age,.076)
        s.stem(stalk,.009*(.81+.36*age),.59,rings=16)
        length=rng.uniform(.28,.46); width=length*rng.uniform(.35,.46)
        roll=rng.uniform(-.78,.83); phase=rng.uniform(0,math.tau)
        rows=[]
        for j in range(32):
            t=j/31
            core=stalk(1)+axis*(length*t)+UP*(length*((.10-.55*age)*t+.16*bell(t)-(.27+.23*age)*t**2.9))
            core+=side*(length*.11*math.sin(phase)*t**2)
            across=side*math.cos(roll*t)+UP*math.sin(roll*t)
            w=width*(.006+.99*bell(.03+.97*t**.72)**.84)
            row=[]
            for k in range(15):
                u=(k-7)/7; rim=abs(u)
                lobe=math.exp(-((t-.12)/.18)**2)*rim**1.12
                wave=math.sin(15.5*t+phase+.70*u)
                lobe_depth=width*1.06*lobe*(1+.10*u)
                across_span=u*w*(1+.075*wave*rim**2)+u*width*.39*lobe
                raised=(.16*(1-rim)**2-.12*rim**2+.18*wave*rim**2.5)*w
                row.append(core+across*across_span-axis*lobe_depth+UP*(raised+lobe_depth*.22))
            rows.append(row)
        s.grid(rows,'shield',reverse=True)


def orangery_feather(s):
    """Tapered sword-fern pinnae follow the age and gravity of each curved frond."""
    rng=s.random
    for k in range(8):
        age=k/7
        angle=s.phase+k*GOLDEN+rng.uniform(-.22,.22)
        d=V(math.cos(angle),.58*math.sin(angle),0)
        side=flat(angle+math.pi/2)
        reach=(.09+.41*age)*rng.uniform(.83,1.14)
        rise=(.47-.24*age)*rng.uniform(.79,1.22)
        droop=.04+.07*age
        def shaft(t):
            return d*(reach*t*(.38+.62*t))+UP*(rise*t+.15*bell(t)-droop*t**3)
        s.stem(shaft,.0049,tip=.10,rings=19,sides=6)
        for j in range(1,16):
            f=j/17
            length=(.03+.092*bell(f**.75)**.82)*(1-.43*f)
            for lr in (-1,1):
                q=f+lr*.010
                root=shaft(q)
                tip=(side*(lr*length)+d*(.016+.026*f)+UP*(.007-.026*f))*rng.uniform(.82,1.10)
                axis=d+.36*UP
                s.blade(arch(root,tip,0,.012),.0120*(.35+.65*bell(q)**.66),axis,
                        'feather',lambda t:.016+bell(t**.69)**.68,
                        rows=11,columns=4,phase=angle+j,edge_kind='serrated',thick=False,pleat=.18)
    for i in range(2):
        origin=V(.033*i-.014,0,0)
        dx=.04+.021*i
        def stipe(t): return origin+V(dx*t,0,(.26+.06*i)*t)
        s.stem(stipe,.0045,tip=.77,rings=12)
        def fiddle(t):
            a=math.pi+math.tau*1.20*t
            rad=.029*(1-.72*t)
            return stipe(1)+V(.029+rad*math.cos(a),.002*t,-rad*math.sin(a))
        s.stem(fiddle,.0042,tip=.68,rings=21)


ORANGERY_FORMS=dict(FORMS,nest=orangery_nest,feather=orangery_feather)


def orangery_prayer(s):
    """Several offset petioles emerge from a creeping rhizome, old foliage leans out."""
    rng=s.random
    orient=flat(s.phase)
    def rhizome(t):
        return orient*((t-.46)*.15)+V(0,.010*math.sin(t*math.pi),-.005+.006*bell(t))
    s.stem(rhizome,.012,.52,rings=14,sides=8)
    for i in range(8):
        q=(i+.40)/8
        age=i/7; az=s.phase+i*GOLDEN+rng.uniform(-.22,.22)
        out=flat(az)
        spread=(.08+.14*age)*rng.uniform(.84,1.18)
        rise=(.23+.14*(1-age))*rng.uniform(.77,1.24)
        petiole=arch(rhizome(q),out*spread,rise,.035+.032*age)
        s.stem(petiole,.0057*(1+.16*age),tip=.59,rings=12,sides=7)
        length=rng.uniform(.245,.395)
        def lamina(t):
            return petiole(1)+out*(length*t)+UP*((.05+.10*(1-age))*t+.075*bell(t)-.10*age*t**2)
        side=V(-out.y,out.x,.45*math.sin(az+.7))
        s.blade(lamina,length*.28,side,'prayer',lambda t:.012+bell(t**.83)**.83,
                rows=22,columns=8,phase=az,pleat=.16,ripple=.052)


ORANGERY_FORMS['prayer']=orangery_prayer
CASE_FORMS=dict(ORANGERY_FORMS,nest=case_nest,arrow=orangery_arrow)
