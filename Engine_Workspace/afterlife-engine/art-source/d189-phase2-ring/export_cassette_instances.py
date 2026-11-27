"""Retain the individual fixture nodes but share rigidly identical meshes at export."""
import hashlib
import re
from collections import defaultdict

import bpy
import numpy as np
from mathutils import Matrix

COMPONENT = re.compile(r'^P2R_VIP_([WEFR]_(?:VEST_)?COFFER(?:_\d+)?)_(.+)$')
PARTS = frozenset(('GASKET','CAST_RETURN','MILLED_PERIMETER','CASSETTE_FACE',
                   'GIMBAL_SHADE','KNURLED_COLLARS','OPTICAL_CUT_OFF','SILVERED_THROAT',
                   'DOUBLE_CONVEX_LENS','LIVE_PUPIL','RECESSED_RAIL','OPAL_PRESSED_GLASS',
                   'LIVE_GLASS_REEDS','GLASS_END_SHOES'))


def _component(name):
    match = COMPONENT.fullmatch(name)
    return match if match and match[2] in PARTS else None


def _read(items, field, width, dtype):
    result = np.empty((len(items),width),dtype=dtype)
    items.foreach_get(field,result.reshape(-1))
    return result


def _surface_signature(mesh):
    """Uniqueness includes topology, UV seams, smooth edges and material routing."""
    h = hashlib.sha256()
    for values, field, width, dtype in (
            (mesh.loops,'vertex_index',1,np.int32),(mesh.polygons,'loop_total',1,np.int32),
            (mesh.polygons,'material_index',1,np.int32),(mesh.polygons,'use_smooth',1,bool)):
        h.update(_read(values,field,width,dtype))
    for layer in mesh.uv_layers:
        h.update(layer.name.encode('utf8'))
        h.update(_read(layer.data,'uv',2,np.float32))
    return tuple(m.name_full if m else None for m in mesh.materials), h.digest()


def _rigid_fit(proto, centered):
    if len(centered)!=len(proto):
        return None, float('inf')
    u, _, vh = np.linalg.svd(proto.T @ centered)
    rot = u @ vh
    if np.linalg.det(rot)<0:
        u[:,-1] *= -1
        rot = u @ vh
    error = float(np.linalg.norm(proto @ rot - centered, axis=1).max())
    return rot.T,error


def share_cassette_meshes(names):
    """Called ONLY on the transient export document after saving the editable source."""
    groups = defaultdict(list)
    for name in names:
        match = _component(name)
        if match:
            obj = bpy.data.objects[name]
            groups[(match[2], _surface_signature(obj.data))].append(obj)
    count=unique=0
    max_error=0.
    for (part,_),objects in groups.items():
        variants=[]
        for obj in objects:
            old=obj.data
            original=_read(old.vertices,'co',3,np.float32).astype(np.float64)
            pivot=original.mean(axis=0)
            centered=original-pivot
            for mesh,prototype in variants:
                rotation,error=_rigid_fit(prototype,centered)
                if error<.00002:
                    break
            else:
                # An independently edited fixture keeps its own geometry.
                mesh=old.copy()
                mesh.name='P2R_CASSETTE_RESOURCE_'+part
                local=centered.astype(np.float32)
                mesh.vertices.foreach_set('co',local.reshape(-1))
                mesh.update()
                prototype=local.astype(np.float64)
                variants.append((mesh,prototype))
                rotation=np.eye(3)
                error=float(np.linalg.norm(prototype-centered,axis=1).max())
                unique+=1
            transform=Matrix(rotation.tolist()).to_4x4()
            transform.translation=pivot
            obj.matrix_world=obj.matrix_world @ transform
            obj.data=mesh
            if old.users==0:
                bpy.data.meshes.remove(old)
            max_error=max(max_error,error)
            count+=1
    return {'nodeCount':count,'meshResourceCount':unique,'maximumPositionErrorMetres':max_error}


def batch_with_shared_cassettes(all_names, solids, batch_corridor):
    fixture_names=[name for name in all_names if _component(name)]
    fixture_set=set(fixture_names)
    others=[name for name in all_names if name not in fixture_set]
    stats=share_cassette_meshes(fixture_names)
    batch_corridor(others,solids)
    all_names[:]=others+fixture_names
    print('Ceiling cassette resources',stats)
    return stats
