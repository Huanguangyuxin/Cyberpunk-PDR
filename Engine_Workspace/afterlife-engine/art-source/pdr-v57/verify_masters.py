"""Blender 5.2 background validation of the installed master controls, in metres."""
from pathlib import Path
from mathutils.bvhtree import BVHTree
import bpy,bmesh,json,sys,numpy as np
out=Path(sys.argv[-1])
issues=[];report={}
def check(bool_,what):
    if not bool_:issues.append([name,what])
for idx,(source,limit,ext) in enumerate([
    ('PDR-Step2-Sapphire-Foyer',24000,[-14.015,19.675,1.725,14.015,22.725,3.575]),
    ('D189-hall-fittings',4500,[-5.994,41.634,.445,5.994,43.021,.525]),
    ('PDR-HighTech-Booth',26000,[3.21312,-.10688,.003,5.67,2.70688,1.1875]),
    ('PDR-R8-Bar-Stool',8500,[-.2195,-.2195,0,.2195,.2195,.7603])]):
    bpy.ops.wm.open_mainfile(filepath=str(out/(source+'.blend')))
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH' and
         (o.name=='SF_BRIDGE_TRUSS' if idx==0 else o.name.startswith('Fan blade') if idx==1
          else o.name=='D189 Stage Side Booth Module' if idx==2 else True)]
    assert len(obs)==[1,3,1,14][idx]
    group=report[source]={'pieces':{},'count':0}
    xyz=[]
    for ob in obs:
        name=ob.name
        mesh=ob.data.copy()
        v=ob.data.vertices[1]
        p=v.co.copy();v.co.x+=.002;check(abs(v.co.x-p.x-.002)<1e-5 and ob.library is None,'editable');v.co=p
        xyz.extend(tuple(ob.matrix_world@v.co) for v in mesh.vertices)
        bm=bmesh.new();bm.from_mesh(mesh)
        faces=[f for f in bm.faces if len(f.verts)>4]
        if faces:bmesh.ops.triangulate(bm,faces=faces)
        bm.verts.index_update();bm.faces.index_update()
        # Audit manifold topology and intersections per connected, closed fabrication piece.
        islands={};bad_edges={};island_count=0
        for v in bm.verts:
            if v.index in islands:continue
            island_count+=1
            islands[v.index]=island_count
            todo=[v]
            for a in todo:
                for e in a.link_edges:
                    b=e.other_vert(a)
                    if b.index not in islands:todo.append(b);islands[b.index]=island_count
                    if not(e.is_manifold and e.is_contiguous):bad_edges[island_count]=bad_edges.get(island_count,0)+1
        check(not bad_edges,'open / flipped edges '+str(bad_edges)[:150])
        bm.to_mesh(mesh);bm.free();mesh.update();mesh.calc_loop_triangles();mesh.calc_tangents()
        tris=[tuple(t.vertices) for t in mesh.loop_triangles]
        group['count']+=len(tris)
        pts=[v.co.copy() for v in mesh.vertices]
        tree=BVHTree.FromPolygons(pts,tris,all_triangles=True)
        fraud=[(i,j) for i,j in tree.overlap(tree) if i<j and islands[tris[i][0]]==islands[tris[j][0]] and set(tris[i]).isdisjoint(tris[j])]
        check(not fraud,'self-intersection '+str(len(fraud))+' '+str([list(pts[tris[i][0]]) for i,j in fraud[:2]]))
        loops=np.array([t.loops[:] for t in mesh.loop_triangles])
        uv=np.array([v.uv[:] for v in mesh.uv_layers.active.data])
        ab=uv[loops]; areas=np.abs(np.linalg.det(ab[:,1:]-ab[:,:1]))
        if areas.min()<1e-12:
            for ii in np.where(areas<=1e-12)[0][::5]:print('UV_ERROR',mesh.loop_triangles[ii].material_index,tuple(pts[tris[ii][0]]),ab[ii].ravel().tolist())
        check(areas.min()>1e-12 and np.ptp(uv,axis=0).min()>0,'UV '+str(int((areas<=1e-12).sum())))
        n,t=(np.array([getattr(l,k)[:] for l in mesh.loops]) for k in ('normal','tangent'))
        dot=float(abs((n*t).sum(axis=1)).max())
        if dot>=1e-5:
            ii=np.argmax(abs((n*t).sum(axis=1)));print("FRAME_ERROR",tuple(pts[mesh.loops[ii].vertex_index]),n[ii],t[ii])
        check(dot<1e-5 and all(abs(np.linalg.norm(v,axis=1)-1).max()<1e-5 for v in (n,t)),'tangent '+str(dot))
        if idx==1 and not name.endswith('shoes'):check(max(p.z for p in pts)-.445<=.07801,'lamp height')
        group['pieces'][name]=dict(tris=len(tris),quads=sum(len(f.vertices)==4 for f in ob.data.polygons),islands=island_count,dot=dot,uv=float(areas.min()))
    extent=np.r_[np.min(xyz,axis=0),np.max(xyz,axis=0)]
    group['bounds']=extent.tolist()
    group['error_mm']=float(max(abs(extent-ext))*1000)
    check(group['error_mm']<=1,'bounds '+str(group['error_mm']))
    check(group['count']<=limit,'triangle budget')
    print(source,group['count'],extent)
    for im in bpy.data.images:
        if im.source=='FILE' and im.users>0 and not im.packed_file:check(Path(bpy.path.abspath(im.filepath)).is_file(),im.name)
(out/'audit.json').write_text(json.dumps(dict(groups=report,errors=issues),indent=2))
print('CHECK',issues)
assert not issues
