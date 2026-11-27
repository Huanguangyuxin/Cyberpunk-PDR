"""Full-size private listening rooms outside the phase-two perimeter gallery."""
import math
from collections import defaultdict
from suite_media_wall import cabinet_installation, metric_uv
from suite_plan import ROOMS, INNER, THICK
from suite_mesh import Loft, tube, vessel
from club_suite import furnishing
from gallery_planting import plant
from hands_gallery import surface


def fit_lounges(doors, block, parts, materials, collection, names, solids):
    for index,(room,(lo,hi,far,height,palette)) in enumerate(ROOMS.items()):
        side=-1 if room[0]=='W' else 1
        center=(lo+hi)/2
        half=(hi-lo)/2-THICK
        depth=far-INNER
        def world(u,v,z):
            return (side*(INNER+v),center-side*u,z)
        def bounds(u0,v0,z0,u1,v1,z1):
            a,b=world(u0,v0,z0),world(u1,v1,z1)
            return tuple(map(min,zip(a,b))),tuple(map(max,zip(a,b)))
        def board(label,u0,v0,z0,u1,v1,z1,finish,solid=False,bevel=0.):
            obj=block(room+'_'+label,*bounds(u0,v0,z0,u1,v1,z1),finish,solid,bevel)
            metric_uv(obj,finish,side,center)
            return obj
        groups=defaultdict(Loft)
        def mesh(label,finish,solid=False):
            return groups[(label,finish,solid)]
        entrance=sorted((side*(center-doors[room][0]),side*(center-doors[room][1])))
        front=17.85-INNER
        total=half+THICK
        floor=board('FLOOR',-total,front,-.014,total,depth+THICK,.012,'suite_floor',True)
        uv=floor.data.uv_layers.active
        for face in floor.data.polygons:
            if face.normal.z<.9:continue
            for li in face.loop_indices:
                x,d,_=floor.data.vertices[floor.data.loops[li].vertex_index].co
                uv.data[li].uv=(side*(center-d)/2.4,(side*x-INNER)/2.4)
        opening_top=2.32
        sections=[bounds(-total,depth,.012,total,depth+THICK,height),
                  bounds(-total,front,.012,-half,depth,height),
                  bounds(half,front,.012,total,depth,height),
                  bounds(-half,-.032,.012,entrance[0],0,height),
                  bounds(entrance[1],-.032,.012,half,0,height),
                  bounds(entrance[0],-.032,opening_top,entrance[1],0,height),
                  bounds(-total,front,height,total,depth+THICK,height+.13)]
        # The existing frontage (ending at |x|=18.14) fronts both pockets.
        # Back, outboard end and head enclose only the side cavities. The
        # 2.4 m opening stays clear and neither jamb crosses a moving leaf.
        for mouth,direction in ((entrance[0],-1),(entrance[1],1)):
            end=mouth+direction*1.335
            span=sorted((end,mouth))
            cap=sorted((end-direction*.030,end))
            sections.extend((
                bounds(span[0],.150,.012,span[1],.190,2.36),
                bounds(cap[0],0,.012,cap[1],.150,2.333),
                bounds(span[0],0,2.333,span[1],.150,2.36),
            ))
        sections.append(bounds(entrance[0],.150,2.308,entrance[1],.190,2.36))
        shell=parts(room+'_SHELL',sections,'acoustic_face',True)
        # Textile is visible on the full-height media wall. Ceiling and other walls
        # retain their independently specified existing acoustic finish.
        shell.data.materials.append(materials['media_cloth'])
        media_faces=[face for face in shell.data.polygons if face.normal.y*side>.99
                     and abs(side*(center-face.center.y)-half)<.004]
        for face in media_faces:
            face.material_index=1
        metric_uv(shell,'media_cloth',side,center,media_faces)
        for j,u in enumerate(entrance):
            board('DOOR_RETURN_'+str(j),u-.012,front,.012,u+.012,.003,opening_top,'copper')
        board('REVEAL_HEAD',entrance[0],front,opening_top-.006,entrance[1],.006,opening_top+.035,'ebony')
        furnishing(mesh,board,half,depth,height,index)
        for k in range(max(5,round(half*1.9))):
            count=max(5,round(half*1.9))
            u=(2*(k+.5)/count-1)*(half-.47)
            if index%2 and abs(u)<min(half*.45,2.55)+1.90:
                continue
            px,py,h=world(u,depth-.337,.527)
            plant(room+'_SILL_'+str(k),px,py,h,False,.47+.16*(k%3),
                  ('fern','ribbon','shield')[k%3],materials,collection,names,surface)
        # Offset wall battens and the inset lamp share a backplate and two end caps.
        wall_u=-half+.052
        board('ACOUSTIC_PLATE',-half+.008,.95,.20,wall_u,3.77,height-.28,'ebony',bevel=.012)
        for batten in range(23):
            v=1.02+batten*.12
            end=height-.38-.16*(.5+.5*math.cos(batten*.63))
            tube(mesh('RIBBED_WALL','copper' if batten%6==0 else 'acoustic_face'),
                 [(wall_u+.018,v,.29),(wall_u+.018,v,end)],.017,12)
        board('WALL_LIGHT_HOUSING',wall_u+.022,1.30,1.10,wall_u+.084,1.38,2.39,'copper',bevel=.014)
        board('WALL_LIGHT_DIFFUSER',wall_u+.082,1.319,1.15,wall_u+.091,1.363,2.34,'opal',bevel=.004)
        # Raked stone slabs. The illuminated wall texture uses floor-to-ceiling UVs on each slab.
        panels=max(3,round((2*half-.35)/1.23))
        for j in range(panels):
            step=(2*half-.24)/panels
            a=-half+.12+j*step
            panel=board('BACK_STONE_'+str(j),a,depth-.042,.18,a+step-.011,depth-.014,height-.18,'suite_wall')
            uv=panel.data.uv_layers.active
            for face in panel.data.polygons:
                if face.normal.x*side>-.9:continue
                for li in face.loop_indices:
                    x,d,z=panel.data.vertices[panel.data.loops[li].vertex_index].co
                    uv.data[li].uv=((side*(center-d)+half)/2.4,z/2.4)
        board('CROWN_RET',-half+.026,depth-.16,height-.165,half-.026,depth-.012,height-.073,'copper',bevel=.019)
        board('REAR_COVE',-half+.068,depth-.163,height-.167,half-.068,depth-.138,height-.145,'warm')
        for j,u in enumerate((-half+.042,half-.042)):
            board('COVE_CARRIER_'+str(j),u-.035,.12,height-.12,u+.035,depth-.18,height-.038,'copper')
            board('COVE_OPAL_'+str(j),u-.016,.15,height-.137,u+.016,depth-.19,height-.119,'opal')
            for k in range(3):
                v=1.22+k*1.95
                board('PILOT_'+str((j,k)),u-.021,v,height-.139,u+.021,v+.19,height-.130,'cyan')
        cabinet_installation(mesh,board,half)
        for (label,finish,solid),draft in groups.items():
            key='P2R_VIP_'+room+'_'+label
            if label=='DRIVER_DOME':
                key+='_'+finish.upper()
            obj=draft.build(key,world,materials[finish],collection,names)
            metric_uv(obj,finish,side,center)
            if solid:solids.append(key)
