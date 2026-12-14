"""Export indexed triangles for the four existing ForgeaX mesh packages."""
from pathlib import Path
import sys,bpy,numpy as np
from collections import defaultdict
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
from verify_model import audit
audit()
dst=Path(sys.argv[-1])
dg=bpy.context.evaluated_depsgraph_get()
if Path(bpy.data.filepath).parent.name in ('v4','v5'):
    # Keep the full author cage. Use local object-space tolerances on the
    # render copy only, with explicit UV / topology checks after collapse.
    import bmesh,json
    from mathutils.bvhtree import BVHTree
    log=[]
    def reduce(ob,ratio,tolerance):
        ev=ob.evaluated_get(dg)
        old=ev.to_mesh()
        ref=[v.co.copy() for v in old.vertices]
        original=len(old.loop_triangles)
        ev.to_mesh_clear()
        mod=ob.modifiers.new('Runtime | surface tolerance','DECIMATE')
        mod.use_collapse_triangulate=True
        for strength in sorted({ratio,max(.205,ratio),max(.33,ratio),max(.43,ratio),max(.6,ratio),.75,1.}):
            mod.ratio=strength
            bpy.context.view_layer.update()
            ev=ob.evaluated_get(dg);mesh=ev.to_mesh()
            bm=bmesh.new();bm.from_mesh(mesh)
            ok=all(e.is_manifold and e.is_contiguous for e in bm.edges)
            bm.free()
            mesh.calc_loop_triangles()
            faces=[tuple(t.vertices) for t in mesh.loop_triangles]
            bvh=BVHTree.FromPolygons([v.co for v in mesh.vertices],faces,all_triangles=True)
            gap=max(bvh.find_nearest(p)[3] for p in ref)
            if gap>tolerance:ok=False
            if ok:ok=not any(i<j and set(faces[i]).isdisjoint(faces[j]) for i,j in bvh.overlap(bvh))
            if ok:
                uv=np.array([l.uv[:] for l in mesh.uv_layers.active.data])
                tri=uv[[tuple(t.loops) for t in mesh.loop_triangles]]
                ok=np.min(abs(np.linalg.det(tri[:,1:]-tri[:,:1])))>2e-11
            ev.to_mesh_clear()
            if ok:
                log.append([ob.name,original,len(faces),gap]);return
        raise RuntimeError('Runtime UV/topology or shape failure: '+ob.name)
    for c in bpy.context.scene.collection.children:
        for ob in c.objects:
            if ob.name.startswith(('Return pad','Channel back')) and Path(bpy.data.filepath).parent.name=='v5':reduce(ob,.215,.0007)
            elif c.name.startswith('03'):reduce(ob,.135,.00099)
            elif c.name.startswith('01'):reduce(ob,.21,.00099)
            elif c.name.startswith('04'):reduce(ob,.45,.0008)
    (dst/'lod.json').write_text(json.dumps(log,indent=1))
batches=defaultdict(list)
for col in bpy.context.scene.collection.children:
    for ob in col.objects:
        slot=ob['finish_id']
        key=col.name[:2]+'_'+(ob.name.split('.')[0] if col.name.startswith('02') else 'part')+'_'+str(slot)
        obj=ob.evaluated_get(dg);me=obj.to_mesh()
        me.calc_loop_triangles();me.calc_tangents()
        a=np.empty((len(me.loops),12),dtype='<f4')
        for j,l in enumerate(me.loops):
            x,y,z=obj.matrix_world@me.vertices[l.vertex_index].co
            u,v=me.uv_layers.active.data[j].uv
            nx,ny,nz=l.normal;tx,ty,tz=l.tangent
            a[j]=x,z,-y,nx,nz,-ny,u,1-v,tx,tz,-ty,-l.bitangent_sign
        batches[key].append(a[np.array([t.loops[:] for t in me.loop_triangles]).ravel()])
        obj.to_mesh_clear()
np.savez(dst/'parts.npz',**{k:np.concatenate(v) for k,v in batches.items()})
print('PARTS',list(batches))
