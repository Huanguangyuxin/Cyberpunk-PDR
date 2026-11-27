"""Closed lofts with explicit cap UVs. Paths are in a suite's right/depth/up frame."""
import math
import bpy
from mathutils import Vector


class Loft:
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.uvs = []
        self.smooth = []

    def face(self, indices, uv, smooth):
        self.faces.append(indices)
        self.uvs.extend(value for pair in uv for value in pair)
        self.smooth.append(smooth)

    def sweep(self, rows, cloth_uv=None, cap_uv=None):
        count = len(rows[0])
        first = len(self.vertices)
        centers = [sum((Vector(p) for p in row), Vector())/count for row in rows]
        n = sum(((Vector(p)-centers[0]).cross(Vector(rows[0][(i+1)%count])-centers[0])
                 for i,p in enumerate(rows[0])), Vector())
        direction=next((c-centers[0] for c in centers[1:] if (c-centers[0]).length>.00001),centers[-1]-centers[0])
        if n.dot(direction) < 0:
            rows = [list(reversed(row)) for row in rows]
            if cloth_uv is not None:
                cloth_uv = [list(reversed(row)) for row in cloth_uv]
            if cap_uv is not None:
                cap_uv = [list(reversed(row)) for row in cap_uv]
        distance = 0.
        for j,row in enumerate(rows):
            self.vertices.extend(row)
            if j:
                step=max((centers[j]-centers[j-1]).length,(Vector(row[0])-Vector(rows[j-1][0])).length,.000001)
                old=first+(j-1)*count
                across=0.
                for k,p in enumerate(row):
                    k1=(k+1)%count
                    edge=(Vector(row[k1])-Vector(p)).length
                    uv=[(across,distance),(across+edge,distance),
                        (across+edge,distance+step),(across,distance+step)]
                    if cloth_uv is not None:
                        uv=[cloth_uv[j-1][k],cloth_uv[j-1][k1],cloth_uv[j][k1],cloth_uv[j][k]]
                        if cap_uv is None and max(y for x,y in uv)-min(y for x,y in uv)>.5:
                            uv=[(x,y+1 if y<.5 else y) for x,y in uv]
                    self.face((old+k,old+k1,old+count+k1,old+count+k),uv,True)
                    across+=edge
                distance+=step
        for j,reverse in ((0,True),(len(rows)-1,False)):
            order=list(range(count))
            if reverse:order.reverse()
            row=rows[j]
            # Dominant-plane UVs also cover turned furniture end caps.
            norm=sum(((Vector(row[k])-centers[j]).cross(Vector(row[(k+1)%count])-centers[j])
                      for k in range(count)),Vector())
            uv_axes=sorted(range(3),key=lambda k:abs(norm[k]))[:2]
            self.face(tuple(first+j*count+k for k in order),
                      [cap_uv[0 if reverse else 1][k] if cap_uv is not None else (row[k][uv_axes[0]],row[k][uv_axes[1]]) for k in order],False)

    def build(self,key,world,material,collection,names):
        mesh=bpy.data.meshes.new(key+'_mesh')
        pivot = Vector(world(*self.pivot)) if hasattr(self,'pivot') else Vector((0.,0.,0.))
        mesh.from_pydata([Vector(world(*p))-pivot for p in self.vertices],[],self.faces)
        mesh.update()
        uv=mesh.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv',self.uvs)
        if hasattr(self,'metric_uvs'):
            metric=mesh.uv_layers.new(name='OpticalThickness')
            metric.data.foreach_set('uv',self.metric_uvs)
        mesh.polygons.foreach_set('use_smooth',self.smooth)
        mesh.materials.append(material)
        ob=bpy.data.objects.new(key,mesh)
        ob.location=pivot
        collection.objects.link(ob)
        if hasattr(self, 'turn_weights'):
            from cat_armature import bind_cat_neck
            bind_cat_neck(ob, world(*self.head_pivot), self.turn_weights, collection)
        names.append(ob.name)
        return ob


def outline(cx,cy,rx,ry,z,exponent=1.,count=72,turn=0):
    row=[]
    for i in range(count):
        a=i*math.tau/count
        co,si=math.cos(a),math.sin(a)
        x=rx*math.copysign(abs(co)**exponent,co)
        y=ry*math.copysign(abs(si)**exponent,si)
        row.append((cx+x*math.cos(turn)-y*math.sin(turn),cy+x*math.sin(turn)+y*math.cos(turn),z))
    return row


def vessel(group,cx,cy,profile,exponent=1.,turn=0):
    group.sweep([outline(cx,cy,rx,ry,z,exponent,72,turn) for z,rx,ry in profile])


def tube(group,centers,radius,sides=9):
    path=list(map(Vector,centers))
    rows=[]
    last=None
    for i,center in enumerate(path):
        axis=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        ref=last if last is not None else Vector((0,0,1)) if abs(axis.z)<.86 else Vector((1,0,0))
        x=(ref-ref.dot(axis)*axis).normalized()
        y=axis.cross(x);last=x
        rows.append([tuple(center+radius*(x*math.cos(k*math.tau/sides)+y*math.sin(k*math.tau/sides))) for k in range(sides)])
    group.sweep(rows)
