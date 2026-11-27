"""Public elevations in metres, from the completed floor to the R7 roof at 9.25 m.

Local U runs along the elevation, V rises, and depth projects into the hall.
The old wall linings are removed by retire_wall_finishes.py before import.
"""
from math import sin, cos, pi
from mathutils import Vector


def build_walls(Builder):
    built = []

    class Elevation:
        def __init__(self, name, side, plane):
            self.builder = Builder(name if name.startswith('SF_') else 'SF_WALL_' + name)
            self.side = side
            self.plane = plane

        def point(self, u, h, d):
            return ((self.plane - self.side*d, h, u) if self.side else
                    (u, h, self.plane + (d if self.plane < -40 else -d)))

        def panel(self, u0, u1, h0, h1, d0, d1, material, radius=.006):
            size = ((d1-d0,h1-h0,u1-u0) if self.side else (u1-u0,h1-h0,d1-d0))
            self.builder.add_box_e(size,self.point((u0+u1)/2,(h0+h1)/2,(d0+d1)/2),
                                   mat=material,bevel=radius,segments=2)

        def ribbon(self, path, width, depth, material):
            # Six-vertex folded section: back flange, bevels and raised crown.
            # Parallel transport in the wall plane gives mitred, joined corners.
            cross = [(-.5,-.012),(.5,-.012),(.5,.001),(.36,.013),(-.36,.013),(-.5,.001)]
            bm=self.builder.bm
            rings=[]
            for i,(u,h) in enumerate(path):
                a=Vector(path[max(0,i-1)]); b=Vector(path[min(len(path)-1,i+1)])
                tangent=(b-a).normalized()
                normal=Vector((-tangent.y,tangent.x))
                ring=[]
                for lateral,offset in cross:
                    x,y,z=self.point(u+normal.x*width*lateral,h+normal.y*width*lateral,depth+offset)
                    ring.append(bm.verts.new((x,-z,y)))
                rings.append(ring)
            slot=self.builder._slot(material)
            def face(vs):
                f=bm.faces.new(vs);f.material_index=slot
            for prev,nxt in zip(rings,rings[1:]):
                for j in range(6):
                    k=(j+1)%6;face((prev[j],prev[k],nxt[k],nxt[j]))
            face(list(reversed(rings[0])));face(rings[-1])

        def vertex(self,u,h,d):
            x,y,z=self.point(u,h,d)
            return self.builder.bm.verts.new((x,-z,y))

        def facet(self, corners, material):
            # Each panel is a closed folded plate; its face angles come from
            # section depth in metres. A very narrow rolled arris catches light.
            bm=self.builder.bm
            back=[self.vertex(u,h,.028) for u,h,d in corners]
            front=[self.vertex(u,h,d) for u,h,d in corners]
            slot=self.builder._slot(material)
            for vs in (list(reversed(back)),front):
                bm.faces.new(vs).material_index=slot
            for i in range(len(back)):
                k=(i+1)%len(back)
                bm.faces.new((back[i],back[k],front[k],front[i])).material_index=slot

        def reeds(self,a,b,h0,h1):
            # Fold one continuous sheet over seven ribs. Broad outer flanges,
            # deep smoke-black channels and softly crowned crest faces.
            width=b-a
            profile=[(a,.032),(a,.102)]
            for j in range(7):
                x=a+width*j/7;pitch=width/7
                for t,d in ((.09,.104),(.29,.16),(.48,.164),(.71,.104),(.95,.097)):
                    profile.append((x+pitch*t,d))
            profile.extend([(b,.097),(b,.032)])
            bottom=[self.vertex(u,h0,d) for u,d in profile]
            top=[self.vertex(u,h1,d) for u,d in profile]
            bm=self.builder.bm;slot=self.builder._slot('smoked_sheet')
            bm.faces.new(bottom).material_index=slot
            bm.faces.new(list(reversed(top))).material_index=slot
            for i in range(len(bottom)):
                k=(i+1)%len(bottom)
                bm.faces.new((bottom[i],bottom[k],top[k],top[i])).material_index=slot

        def bays(self,u0,u1,v0,v1,count,mode='stone'):
            width=(u1-u0)/count
            for i in range(count):
                a=u0+width*i+.008;b=u0+width*(i+1)-.008
                h0=v0+.009;h1=v1-.009;h=h1-h0
                reeded=width>1.8 and (i%3==0 or count==1)
                if reeded:
                    strip=min(.28,width*.11)
                    self.reeds(a,a+strip,h0,h1)
                    a+=strip+.016
                if width<1.4 or h<1.05:
                    self.panel(a,b,h0,h1,.028,.109,'mineral',.005)
                    continue
                # Broad mineral face and tapering folded metal flank. Mirror
                # selected cuts to avoid repeating a graphic chevron every bay.
                sweep=(i%4 in (0,3))
                ub=a+(b-a)*(.65 if sweep else .31)
                ut=a+(b-a)*(.95 if sweep else .06)
                leftmat='mineral' if sweep else 'smoked_sheet'
                rightmat='smoked_sheet' if sweep else 'mineral'
                self.facet([(a,h0,.066),(ub-.006,h0,.146),(ut-.006,h1,.146),(a,h1,.066)],leftmat)
                self.facet([(ub+.006,h0,.095),(b,h0,.065),(b,h1,.065),(ut+.006,h1,.095)],rightmat)
                if i%3==0:
                    self.ribbon([(ub,h0+.025),(ut,h1-.025)],.016,.148,'antique_bronze')

        def finish(self):
            self.builder.bm.normal_update()
            import bmesh
            bmesh.ops.recalc_face_normals(self.builder.bm,faces=list(self.builder.bm.faces))
            built.append(self.builder.build(uv_scale=.49))

    # A single architectural sunburst on the west casino wall behind the banquette.
    # Backplate, rays and domed half-disc occupy separate section depths.
    e=Elevation('SF_CASINO_FEATURE_WALL',-1,-13.98)
    for i in range(5):
        lo=-11.76+i*1.984
        e.panel(lo+.006,lo+1.978,.24,6.515,.034,.112,'patinated_sheet',.003)
    for lo,hi in ((-12.63,-11.78),(-1.82,-.97)):
        e.reeds(lo,hi,.24,6.515)
        mid=(lo+hi)/2
        e.panel(mid-.16,mid+.16,2.71,4.02,.167,.224,'antique_bronze')
        e.panel(mid-.053,mid+.053,2.79,3.94,.222,.26,'crystal_rod',.007)
    hub_u=-6.8; hub_h=1.31
    for i in range(-7,8):
        angle=i*pi/25
        du,dh=sin(angle),cos(angle)
        distance=min(5.04/dh,4.85/max(abs(du),.001))
        e.ribbon([(hub_u+du*.67,hub_h+dh*.67),
                  (hub_u+du*distance,hub_h+dh*distance)],.045,.162,'bronze')
    # Lathed domed bronze half-disc with a capped rear and horizontal lower return.
    bm=e.builder.bm
    slot=e.builder._slot('bronze'); base_depth=.145
    rings=[]
    for i in range(1,13):
        phi=i*pi/24
        radius=.72*sin(phi);depth=base_depth+.235*cos(phi)
        rings.append([e.vertex(hub_u+radius*cos(j*pi/48),
                               hub_h+radius*sin(j*pi/48),depth) for j in range(49)])
    centre=e.vertex(hub_u,hub_h,base_depth+.235)
    for j in range(48):
        f=bm.faces.new((centre,rings[0][j],rings[0][j+1]));f.material_index=slot;f.smooth=True
    for inner,outer in zip(rings,rings[1:]):
        for j in range(48):
            f=bm.faces.new((inner[j],outer[j],outer[j+1],inner[j+1]));f.material_index=slot;f.smooth=True
    bm.faces.new(list(reversed(rings[-1]))).material_index=slot
    bm.faces.new([centre]+[r[0] for r in rings]+[r[-1] for r in reversed(rings)]).material_index=slot
    e.panel(-12.62,-.98,6.54,6.595,.05,.335,'antique_bronze')
    e.panel(-12.46,-1.15,6.515,6.532,.283,.313,'warm_led',.003)
    e.finish()

    e=Elevation('SF_SOUTH_FOYER_WALL',0,0)
    for lo,hi in ((-13.92,-3.21),(3.21,13.92)):
        e.bays(lo,hi,.04,4.36,3,'tall')
        e.panel(lo,hi,.018,.059,.03,.13,'antique_bronze')
    e.finish()

    for side,tag in ((-1,'WEST'),(1,'EAST')):
        e=Elevation('FOYER_'+tag,side,14*side)
        # The west gaming backdrop and east bar shelving own their lower bays.
        # Side portal at -16.62..-13.78 stays physically open below its lintel.
        zones=([(-13.04,-.20,6.65,9.20,4,'upper'),(-13.73,-13.04,.09,9.20,1,'stone')]
               if side<0 else [(-13.66,-3.62,4.88,9.20,3,'tall'),
                               (-3.62,-.20,.09,9.20,1,'tall')])
        for args in zones+[(-16.74,-13.73,2.88,9.2,1,'tall'),
                           (-19.78,-16.74,.09,9.20,1,'tall')]:
            e.bays(*args)
        e.finish()
        e=Elevation('HALL_'+tag,side,14*side)
        # Behind lower booths a raised stone dado terminates at the deck.
        e.bays(-43.85,-23.24,.09,3.53,6,'stone')
        e.bays(-23.24,-19.8,.09,3.18,1,'stone')
        # The upper connector opening stops at 6.60 m.
        e.bays(-23.24,-19.8,6.65,9.2,1,'upper')
        e.bays(-43.85,-23.24,7.60,9.20,6,'upper')
        e.finish()
        e=Elevation('GALLERY_'+tag,side,10.47*side)
        for mid in (-28.35,-38.55):
            # A deep frame above each observatory window, keeping its view open.
            e.bays(mid-3.08,mid+3.08,6.07,6.99,2,'upper')
        for a,b in ((-30.45,-26.22),(-40.65,-36.42)):
            e.bays(a,b,3.79,4.45,2,'stone')
        e.finish()

    e=Elevation('ENTRY_TRANSOM',0,0)
    e.bays(-13.86,13.86,4.40,9.20,7,'tall')
    e.finish()
    e=Elevation('STAGE_CROWN',0,-44)
    e.bays(-13.87,13.87,6.32,9.20,7,'upper')
    for a,b in ((-13.87,-8.25),(8.25,13.87)):
        e.bays(a,b,.12,3.50,2,'stone')
    e.finish()
    return built
