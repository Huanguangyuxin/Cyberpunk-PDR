"""Blender --background master.blend --python-exit-code 1 -P verify_model.py"""
from pathlib import Path
from mathutils.bvhtree import BVHTree
import bpy,bmesh,json,numpy as np,sys
from collections import defaultdict
def audit():
    out=Path(bpy.data.filepath).parent
    deps=bpy.context.evaluated_depsgraph_get()
    errors=[];stat=defaultdict(list)
    report={'groups':{},'errors':errors}
    for c in bpy.context.scene.collection.children:
        low=np.full(3,np.inf);high=-low
        nt=0;worst=0.;uvmin=1.;edits=0
        for ob in c.objects:
            def err(k,n):
                if n:errors.append([ob.name,k,int(n)])
            assert ob.data and ob.data.vertices and not ob.library and ob['cage_vertices']==len(ob.data.vertices)
            v=ob.data.vertices[0];p=v.co.copy();v.co.x+=.002;assert abs(v.co.x-p.x-.002)<1e-5;v.co=p;edits+=1
            obj=ob.evaluated_get(deps)
            mesh=obj.to_mesh()
            bm=bmesh.new()
            bm.from_mesh(mesh)
            err('manifold',sum(not e.is_manifold or not e.is_contiguous for e in bm.edges))
            err('volume',bm.calc_volume(signed=True)<=0)
            bm.free()
            if any(len(f.vertices)>4 for f in mesh.polygons):
                print('ngon',ob.name)
                bm=bmesh.new();bm.from_mesh(mesh)
                bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4])
                bm.to_mesh(mesh);bm.free();mesh.update()
            mesh.calc_loop_triangles();mesh.calc_tangents()
            nt+=len(mesh.loop_triangles)
            points=[v.co.copy() for v in mesh.vertices]
            xyz=np.array([obj.matrix_world@v for v in points])
            low=np.minimum(low,xyz.min(0));high=np.maximum(high,xyz.max(0))
            tris=[tuple(t.vertices) for t in mesh.loop_triangles]
            tree=BVHTree.FromPolygons(points,tris,all_triangles=True)
            err('self',sum(1 for i,j in tree.overlap(tree) if i<j and set(tris[i]).isdisjoint(tris[j])))
            loops=np.array([tuple(t.loops) for t in mesh.loop_triangles])
            uv=np.array([l.uv[:] for l in mesh.uv_layers.active.data])
            a,b,d=uv[loops].transpose((1,0,2));u=b-a;w=d-a
            areas=np.abs(u[:,0]*w[:,1]-u[:,1]*w[:,0])
            uvmin=min(uvmin,float(areas.min()))
            err('uv',np.sum(areas<1e-12))
            assert np.isfinite(uv).all() and np.ptp(uv,axis=0).min()>0
            n=np.array([l.normal[:] for l in mesh.loops]);t=np.array([l.tangent[:] for l in mesh.loops])
            assert np.isfinite(n).all() and np.isfinite(t).all()
            err('unit',sum(np.sum(abs(np.linalg.norm(v,axis=1)-1)>1e-5) for v in (n,t)))
            dot=np.abs((n*t).sum(1))
            worst=max(worst,float(dot.max()))
            err('orthogonal',np.sum(dot>=1e-5))
            obj.to_mesh_clear()
        report['groups'][c.name]=dict(lo=low.tolist(),hi=high.tolist(),triangles=nt,editable=edits,maxDot=worst,minUV=uvmin)
    if out.name in ('v3','v4','v5'):
        specification={
          '01.Bridge':[-13.6115,19.748,2.424,13.6115,22.652,3.14],
          '02.Shoes':[-5.998,41.57,.445,5.998,43.032,.5306],
          '03.Booth':[.246,.119,.310,2.365,2.481,1.1254],
          '04.Bar':[-.219,-.219,0,.219,.219,.7603]}
        if out.name in ('v4','v5'):
            specification['02.Shoes'][1]=41.5683
            specification['03.Booth'][1]=.119
            specification['03.Booth'][3]=2.366
        if out.name=='v5':
            specification['03.Booth'][0]=.240
        for key,ref in specification.items():
            group=report['groups'][key]
            delta=float(np.abs(np.array(group['lo']+group['hi'])-ref).max())
            group['boundErrorM']=delta
            if delta>.001:errors.append([key,'bounds',delta])
    for image in bpy.data.images:
        if image.source=='FILE' and image.name!='Render Result':
            assert image.packed_file and min(image.size)>0,image.name
    print(json.dumps(report['groups']))
    (out/'audit.json').write_text(json.dumps(report,indent=2))
    print('issues',len(errors),errors[:8])
    assert not errors
    return report
if __name__=='__main__':audit()
