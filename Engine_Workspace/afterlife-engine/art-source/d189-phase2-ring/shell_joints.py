"""Remove coincident outward faces from rectangular ring shell and reveal parts."""
from collections import defaultdict
import bpy

def split_face(rect,other):
    a,b,c,d=rect
    j,k=max(a,other[0]),min(b,other[1])
    l,m=max(c,other[2]),min(d,other[3])
    if k-j<.00001 or m-l<.00001:return [rect]
    return [(x,y,z,w) for x,y,z,w in
            ((a,j,c,d),(k,b,c,d),(j,k,c,l),(j,k,m,d))
            if y-x>.00001 and w-z>.00001]

def finish_shell(objects,solids):
    # Keep a covered structural surface in the union of collision meshes.
    # The editable decorative fittings with rounded or inclined surfaces are
    # deliberately outside this planar operation.
    owned=[o for o in objects if o.type=='MESH' and o.name.startswith('P2R_')
           and (not o.name.startswith('P2R_VIP_') or o.name in solids)
           and o.name!='P2R_HALL_WALL' and not o.modifiers
           and all(len(f.vertices)==4 for f in o.data.polygons)]
    planes=defaultdict(list)
    for o in sorted(owned,key=lambda q:(q.name not in solids,q.name)):
        mesh=o.data
        old_uv=mesh.uv_layers.active
        vertices=[];faces=[];uvs=[];material_indices=[];changed=False
        for f in mesh.polygons:
            xyz=[mesh.vertices[i].co.copy() for i in f.vertices]
            uv=[old_uv.data[i].uv.copy() for i in f.loop_indices]
            normal=f.normal
            axis=max(range(3),key=lambda k:abs(normal[k]))
            ab=[i for i in range(3) if i!=axis]
            points=[tuple(round(p[i],6) for i in ab) for p in xyz]
            u,v=zip(*points);rect=(min(u),max(u),min(v),max(v))
            corners={(x,y) for x in rect[:2] for y in rect[2:]}
            polys=[(xyz,uv)]
            if abs(normal[axis])>.999999 and set(points)==corners and len(corners)==4:
                plane=(axis,round(xyz[0][axis],6),normal[axis]>0)
                fragments=[rect]
                for claimed in planes[plane]:
                    fragments=[piece for r in fragments for piece in split_face(r,claimed)]
                planes[plane].extend(fragments)
                if fragments!=[rect]:
                    changed=True;polys=[]
                    lookup=dict(zip(points,uv))
                    for j,k,l,m in fragments:
                        coords=[];tex=[]
                        for pu,pv in points:
                            x=j if pu==rect[0] else k;y=l if pv==rect[2] else m
                            p=xyz[0].copy();p[ab[0]]=x;p[ab[1]]=y;coords.append(p)
                            s=(x-rect[0])/(rect[1]-rect[0]);t=(y-rect[2])/(rect[3]-rect[2])
                            low=lookup[(rect[0],rect[2])].lerp(lookup[(rect[1],rect[2])],s)
                            high=lookup[(rect[0],rect[3])].lerp(lookup[(rect[1],rect[3])],s)
                            tex.append(low.lerp(high,t))
                        polys.append((coords,tex))
            for coords,tex in polys:
                i=len(vertices);vertices.extend(coords);uvs.extend(tex);faces.append(tuple(range(i,i+4)))
                material_indices.append(f.material_index)
        if changed:
            if not faces:raise ValueError('Entire structural mesh coincident: '+o.name)
            mesh.clear_geometry();mesh.from_pydata(vertices,[],faces);mesh.update()
            mesh.polygons.foreach_set('material_index',material_indices)
            layer=mesh.uv_layers.active or mesh.uv_layers.new(name='UVMap')
            for i,coord in enumerate(uvs):layer.data[i].uv=coord
