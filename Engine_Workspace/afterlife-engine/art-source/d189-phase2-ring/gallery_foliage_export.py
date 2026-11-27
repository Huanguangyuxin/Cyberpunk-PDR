"""Curvature-aware export tessellation for the gallery plants only, after saving the editable .blend."""
import json
import math
from collections import Counter

import bpy
import numpy as np

STATIONS=('P2R_VIP_W_PLANTER_','P2R_VIP_E_PLANTER_','P2R_VIP_F_PLANT_',
          'P2R_VIP_R_PLANT_','P2R_VIP_W_FLOOR_PALM_','P2R_VIP_E_FLOOR_PALM_',
          'P2R_VIP_R_FLOOR_PALM_')
CORK=('_EPIPHYTE_CORK','_FRACTURED_WOOD','_AERIAL_ROOTS')


def select_sections(lines,limit,anchors):
    """Split a span where linear interpolation would most distort its 3-D section."""
    selected=set(anchors)
    stack=list(zip(sorted(selected),sorted(selected)[1:]))
    while stack:
        a,b=stack.pop()
        if b-a<=1:
            continue
        t=np.arange(1,b-a,dtype=np.float32)[:,None,None]/(b-a)
        ref=lines[a]+t*(lines[b]-lines[a])
        delta=lines[a+1:b]-ref
        errors=np.einsum('ijk,ijk->ij',delta,delta).max(axis=1)
        k=int(np.argmax(errors))
        if errors[k]>limit*limit:
            mid=a+k+1
            selected.add(mid)
            stack.extend(((a,mid),(mid,b)))
    return sorted(selected)


def grid_spans(polys):
    """Each blade and shoot patch has a contiguous, row-major quad lattice."""
    begin=0
    high=-1
    for i,face in enumerate(polys):
        low=int(face.min())
        if low>high and i>0:
            yield begin,i
            begin=i
        high=max(high,int(face.max()))
    yield begin,len(polys)


def compact_laminae(obj,summary):
    mesh=obj.data
    co=np.empty(len(mesh.vertices)*3,np.float32)
    mesh.vertices.foreach_get('co',co)
    co=co.reshape(-1,3)
    loops=np.empty(len(mesh.loops),np.int32)
    mesh.loops.foreach_get('vertex_index',loops)
    if len(mesh.polygons)*4!=len(loops):
        raise ValueError('Expected isolated quad patches in '+obj.name)
    polys=loops.reshape(-1,4)
    uv0=np.empty(len(loops)*2,np.float32)
    mesh.uv_layers.active.data.foreach_get('uv',uv0)
    uv=np.zeros((len(co),2),np.float32); uv[loops]=uv0.reshape(-1,2)
    verts=[]; faces=[]; vertex_uv=[]
    is_leaf=obj.name.endswith('_conservatory_leaf')
    for begin,end in grid_spans(polys):
        cells=polys[begin:end]
        first=np.sort(cells[0]); offset=int(first[0]); cols=int(first[2]-offset)
        count=int(cells.max())-offset+1
        if cols<2 or count%cols or (count//cols-1)*(cols-1)!=end-begin:
            raise ValueError(f'{obj.name}: invalid {count}-vertex patch at {offset}')
        rows=count//cols
        xyz=co[offset:offset+count].reshape(rows,cols,3)
        span=float(np.linalg.norm(np.ptp(xyz.reshape(-1,3),axis=0)))
        # High-fidelity leaf curvature retention (<= 2.2 mm deviation) eliminates low-poly angular kinks.
        limit=(min(.0022,max(.0011,span*.0055)) if is_leaf else
               min(.0018,max(.0007,span*.0048)))
        us={0,cols-1}
        if is_leaf and cols>3:
            us.add((cols-1)//2)
        # Closed rings need three distinct directions even on a tiny shoot.
        if not is_leaf and cols>=5:
            us.update((round((cols-1)/3),round(2*(cols-1)/3)))
        ui=select_sections(xyz.transpose(1,0,2),limit*.66,us)
        vi=select_sections(xyz,limit,{0,rows-1})
        ix=np.array(vi)[:,None]*cols+np.array(ui)
        start=len(verts)
        verts.extend(xyz.reshape(-1,3)[ix.ravel()].tolist())
        vertex_uv.extend(uv[offset+ix.ravel()].tolist())
        # Preserve source winding including underside, lateral and mirrored sheets.
        regular=int(cells[0,0])==offset
        w=len(ui)
        for j in range(1,len(vi)):
            for i in range(1,w):
                k=start+j*w+i
                f=(k-w-1,k-w,k,k-1)
                faces.append(f if regular else f[::-1])
        if summary is not None:
            # Evaluate the *triangulated* surface and its border at all author
            # lattice vertices, including every margin point, vein and tip.
            iy=np.arange(rows);iu=np.arange(cols)
            vy=np.clip(np.searchsorted(vi,iy,side='right')-1,0,len(vi)-2)
            ux=np.clip(np.searchsorted(ui,iu,side='right')-1,0,len(ui)-2)
            v0=np.asarray(vi)[vy];v1=np.asarray(vi)[vy+1]
            u0=np.asarray(ui)[ux];u1=np.asarray(ui)[ux+1]
            t=((iy-v0)/(v1-v0))[:,None,None]
            s=((iu-u0)/(u1-u0))[None,:,None]
            a=xyz[v0[:,None],u0];b=xyz[v0[:,None],u1]
            c=xyz[v1[:,None],u0];d=xyz[v1[:,None],u1]
            # Blender may triangulate a nonplanar quad along either diagonal.
            one=np.where(s>=t,(1-s)*a+(s-t)*b+t*d,(1-t)*a+(t-s)*c+s*d)
            other=np.where(s+t<=1,(1-s-t)*a+s*b+t*c,(1-t)*b+(1-s)*c+(s+t-1)*d)
            err=np.maximum(np.linalg.norm(xyz-one,axis=2),np.linalg.norm(xyz-other,axis=2))
            border=np.concatenate((err[0],err[-1],err[:,0],err[:,-1]))
            summary['samples'].append(err.ravel())
            summary['border'].append(border)
            summary['max_corner_error_m']=max(summary['max_corner_error_m'],float(err[0,0]),float(err[0,-1]),float(err[-1,0]),float(err[-1,-1]))
    out=bpy.data.meshes.new(mesh.name+'_real_time')
    out.from_pydata(verts,[],faces)
    for mat in mesh.materials:out.materials.append(mat)
    out.update()
    out.polygons.foreach_set('use_smooth',np.full(len(faces),True,dtype=bool))
    il=np.empty(len(out.loops),np.int32)
    out.loops.foreach_get('vertex_index',il)
    mapped=out.uv_layers.new(name=mesh.uv_layers.active.name)
    mapped.data.foreach_set('uv',np.array(vertex_uv,np.float32)[il].ravel())
    obj.data=out
    if mesh.users==0:bpy.data.meshes.remove(mesh)


def weld_cork(obj):
    """Reconnect duplicated face corners; preserve every position and every per-corner UV."""
    original=obj.data
    pts=np.empty(len(original.vertices)*3,np.float32)
    original.vertices.foreach_get('co',pts)
    coords,remap=np.unique(pts.reshape(-1,3),axis=0,return_inverse=True)
    vi=np.empty(len(original.loops),np.int32)
    original.loops.foreach_get('vertex_index',vi)
    uvs=np.empty(2*len(vi),np.float32)
    original.uv_layers.active.data.foreach_get('uv',uvs)
    lookup=remap[vi]
    polygons=[lookup[f.loop_start:f.loop_start+f.loop_total].tolist() for f in original.polygons]
    out=bpy.data.meshes.new(original.name+'_real_time')
    out.from_pydata(coords.tolist(),[],polygons)
    for mat in original.materials:out.materials.append(mat)
    out.update()
    if not obj.name.endswith('_FRACTURED_WOOD'):
        out.polygons.foreach_set('use_smooth',np.full(len(polygons),True,dtype=bool))
        out.set_sharp_from_angle(angle=math.radians(48))
    mapped=out.uv_layers.new(name=original.uv_layers.active.name)
    mapped.data.foreach_set('uv',uvs)
    obj.data=out
    if original.users==0:bpy.data.meshes.remove(original)


def simplify_gallery_foliage(names,report_path=None):
    """One pass on the export copy; no changes to rooms, glass, soil, or the saved sculpt."""
    total=Counter(); by_kind={k:Counter() for k in ('blade','stem','cork')}
    summary={'samples':[],'border':[],'max_corner_error_m':0} if report_path else None
    for name in names:
        if not name.startswith(STATIONS):continue
        obj=bpy.data.objects.get(name)
        if obj is None or obj.type!='MESH':continue
        if '_FRONDS_' in name:
            group='blade' if name.endswith('_conservatory_leaf') else 'stem'
        elif name.endswith(CORK):
            group='cork'
        else:
            continue
        tally=by_kind[group]
        tally['objects']+=1
        tally['source_vertices']+=len(obj.data.vertices)
        tally['source_polygons']+=len(obj.data.polygons)
        if group=='cork':
            weld_cork(obj)
        else:
            compact_laminae(obj,summary)
        tally['runtime_vertices']+=len(obj.data.vertices)
        tally['runtime_polygons']+=len(obj.data.polygons)
    for v in by_kind.values():total.update(v)
    result=dict(total)
    result['by_kind']=by_kind
    result['vertex_reduction']=1-total['runtime_vertices']/total['source_vertices']
    if summary:
        for source,prefix in (('samples','surface'),('border','border')):
            xs=np.concatenate(summary[source]);result[prefix+'_samples']=len(xs)
            result[prefix+'_p95_m']=float(np.percentile(xs,95))
            result[prefix+'_max_m']=float(xs.max())
        result['leaf_grid_tip_corner_error_m']=summary['max_corner_error_m']
        from pathlib import Path
        Path(report_path).write_text(json.dumps(result,indent=2))
    print('D189 foliage export',total['source_vertices'],total['runtime_vertices'],
          str(round(result['vertex_reduction']*100,1))+'% fewer vertices',flush=True)
    return result
