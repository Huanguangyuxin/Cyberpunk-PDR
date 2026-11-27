"""Crowned leather seat pads over the original banquette bases, in metres."""
import math
from mathutils import Vector
from suite_mesh import Loft

UP = Vector((0, 0, 1))


def rounded_xy(u, v, width, depth, radius):
    x,y=u*width/2,v*depth/2
    a=max(0.,abs(x)-(width/2-radius))/radius
    b=max(0.,abs(y)-(depth/2-radius))/radius
    if a>0 and b>0:
        x-=math.copysign(radius*a*(1-math.sqrt(1-.5*b*b)),x)
        y-=math.copysign(radius*b*(1-math.sqrt(1-.5*a*a)),y)
    return x,y


def tailored_seats(name, origin, tangent, outward, width, material, collection, names):
    t,n=Vector(tangent),Vector(outward)
    front=.418 if name.startswith('F_') else .337 if name.startswith('R_') else .367
    back=-.068
    depth=front-back
    count=max(2,round(width/.64))
    pitch=width/count
    pad=pitch-.007
    nx,ny=math.ceil(pad/.016),math.ceil(depth/.014)
    shell,cord=Loft(),Loft()
    reverse=t.cross(n).z<0
    def face(group,ids,uvs):
        if reverse: ids,uvs=ids[::-1],uvs[::-1]
        group.face(ids,uvs,True)
    boundary=list(range(nx+1))+[j*(nx+1)+nx for j in range(1,ny+1)]
    boundary += [ny*(nx+1)+i for i in range(nx-1,-1,-1)]
    boundary += [j*(nx+1) for j in range(ny-1,0,-1)]
    for k in range(count):
        c=Vector(origin)+t*((k+.5)*pitch)+n*((front+back)*.5)
        c.z=0
        offset=len(shell.vertices)
        tex=[]
        ends=[]
        for j in range(ny+1):
            v=2*j/ny-1
            for i in range(nx+1):
                u=2*i/nx-1
                x,y=rounded_xy(u,v,pad,depth,.047)
                dx=(1-abs(u))*pad/2
                dy=(1-abs(v))*depth/2
                crown=(1-math.exp(-dx/.043))*(1-math.exp(-dy/.047))
                pressure=math.exp(-((u-.16*math.sin(k+1))/.56)**2-((v+.14)/.67)**2)
                tuck=0.
                for at,slope in ((-.64,.55),(-.47,-.36),(.55,-.65)):
                    line=(u-at-slope*(1-v))/.032
                    tuck-=.0028*math.exp(-line*line-dy/.06)
                h=.453+crown*(.031-.0065*pressure)+tuck
                shell.vertices.append(c+t*x*.968+n*y*.94+UP*h)
                tex.append((x/.64+k*.17,y/.64+.31))
                ends.append((x,y,h))
                if i and j:
                    b=j*(nx+1)+i
                    quad=[b-nx-2,b-nx-1,b,b-1]
                    face(shell,[offset+l for l in quad],[tex[l] for l in quad])
        # Upholstery turns down at the edge. The top uses a single planar UV
        # field; the boxing is separately unwrapped by perimeter distance.
        ordered=[ends[b] for b in boundary]
        previous=[offset+b for b in boundary]
        previous_h=.453
        perimeter=[0.]
        for j,(x,y,_) in enumerate(ordered):
            xx,yy,_=ordered[(j+1)%len(ordered)]
            perimeter.append(perimeter[-1]+math.hypot(xx-x,yy-y))
        for sx,sy,h in ((.982,.967,.451),(.992,.993,.446),(.988,.980,.441),
                        (1.,1.,.434),(1.,1.,.407),(.992,.988,.398),(.96,.91,.384)):
            row=[]
            for x,y,top in ordered:
                row.append(len(shell.vertices))
                shell.vertices.append(c+t*x*sx+n*y*sy+UP*(h+.66*(top-.453)))
            for j in range(len(row)):
                nxt=(j+1)%len(row)
                a,b=perimeter[j]/.64,perimeter[j+1]/.64
                face(shell,[previous[j],row[j],row[nxt],previous[nxt]],
                     [(a,previous_h/.64),(a,h/.64),(b,h/.64),(b,previous_h/.64)])
            previous,previous_h=row,h
        face(shell,previous[::-1],[(x/.64,y/.64) for x,y,_ in ordered[::-1]])

        # Closed sewn piping with its own rounded highlight and no end caps.
        centers=[c+t*x*.994+n*y*.991+UP*(.444+.66*(h-.453)) for x,y,h in ordered]
        start=len(cord.vertices)
        for j,p in enumerate(centers):
            axis=(centers[(j+1)%len(centers)]-centers[j-1]).normalized()
            radial=axis.cross(UP).normalized()
            vertical=radial.cross(axis).normalized()
            for m in range(8):
                phi=m*math.tau/8
                cord.vertices.append(p+.0027*(radial*math.cos(phi)+vertical*math.sin(phi)))
        for j in range(len(centers)):
            nxt=(j+1)%len(centers)
            for m in range(8):
                mm=(m+1)%8
                ids=[start+a*8+b for a,b in ((j,m),(nxt,m),(nxt,mm),(j,mm))]
                cord.face(ids,[(perimeter[j]/.64,m*.003),(perimeter[j+1]/.64,m*.003),
                          (perimeter[j+1]/.64,(m+1)*.003),(perimeter[j]/.64,(m+1)*.003)],True)
    def world(x,y,z):
        return x,y,z
    shell.build('P2R_VIP_'+name+'_TAILORED_SEATS',world,material,collection,names)
    cord.build('P2R_VIP_'+name+'_SEAT_WELTS',world,material,collection,names)
