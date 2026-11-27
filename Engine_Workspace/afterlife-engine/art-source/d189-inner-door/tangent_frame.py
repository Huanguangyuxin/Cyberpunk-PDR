"""Rebuild and certify export tangent bases on genuinely degenerate machining corners."""
import json
import struct
import numpy as np

def certify(path,correct=True):
    data=bytearray(path.read_bytes())
    n=struct.unpack_from('<I',data,12)[0];desc=json.loads(data[20:n+20]);base=n+28
    def array(i):
        acc=desc['accessors'][i];view=desc['bufferViews'][acc['bufferView']]
        dtype=np.dtype({5123:'<u2',5125:'<u4',5126:'<f4'}[acc['componentType']])
        width={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[acc['type']]
        return np.ndarray((acc['count'],width),dtype,buffer=data,
            offset=base+view.get('byteOffset',0)+acc.get('byteOffset',0),
            strides=(view.get('byteStride',width*dtype.itemsize),dtype.itemsize))
    report=[]
    for mesh in desc['meshes']:
        for prim in mesh['primitives']:
            att=prim['attributes'];mat=desc['materials'][prim['material']]['name']
            idx=array(prim['indices']).ravel().reshape(-1,3);p=array(att['POSITION']).astype(float)
            norm=array(att['NORMAL']).astype(float);norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-30)
            uv=array(att['TEXCOORD_0']).astype(float);tangent=array(att['TANGENT'])
            a,b,c=idx.T;dp1=p[b]-p[a];dp2=p[c]-p[a];st1=uv[b]-uv[a];st2=uv[c]-uv[a]
            det=st1[:,0]*st2[:,1]-st1[:,1]*st2[:,0];area=np.linalg.norm(np.cross(dp1,dp2),axis=1)
            geometric=area>1e-13;valid=geometric & (abs(det)>1e-15)
            ts=tangent[:,:3].astype(float);tlen=np.linalg.norm(ts,axis=1);dot=(ts*norm).sum(axis=1)
            bad=(abs(tlen-1)>.0005)|(abs(dot)>.0005);before=int(bad[idx].sum())
            if correct and bad.any():
                # Average neighbouring UV derivatives over the indexing domain of this seam.
                # Smooth tangents stay untouched on healthy UV islands.
                sign=np.sign(det[valid,None])
                sdir=(dp1[valid]*st2[valid,1,None]-dp2[valid]*st1[valid,1,None])*sign
                tdir=(dp2[valid]*st1[valid,0,None]-dp1[valid]*st2[valid,0,None])*sign
                accum=np.zeros_like(ts);bit=np.zeros_like(ts)
                for corner in range(3):
                    np.add.at(accum,idx[valid,corner],sdir);np.add.at(bit,idx[valid,corner],tdir)
                v=accum-norm*np.sum(accum*norm,axis=1,keepdims=True)
                trivial=np.linalg.norm(v,axis=1)<1e-14
                axes=np.eye(3)[np.argmin(abs(norm),axis=1)]
                v[trivial]=np.cross(axes[trivial],norm[trivial])
                v/=np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-30)
                tangent[bad,:3]=v[bad]
                hasbit=np.linalg.norm(bit,axis=1)>1e-14
                wr=np.sum(np.cross(norm,v)*bit,axis=1)
                tangent[bad&hasbit,3]=np.where(wr[bad&hasbit]<0,-1.,1.)
                tangent[bad&~hasbit,3]=np.where(tangent[bad&~hasbit,3]<0,-1.,1.)
            t=tangent[:,:3];dot=np.abs(np.sum(t*norm,axis=1))
            after=np.count_nonzero((abs(np.linalg.norm(t,axis=1)-1)>.0005)|(dot>.0005))
            report.append(dict(node=mesh['name'],material=mat,triangles=len(idx),
                uvCollapsedRealTriangles=int((geometric & ~valid).sum()),
                zeroAreaTriangles=int((~geometric).sum()),badIndexedCornersBefore=before,
                badBasisVerticesAfter=int(after),maxOrthoError=float(dot.max()),
                maxLengthError=float(abs(np.linalg.norm(t,axis=1)-1).max())))
    if correct:path.write_bytes(data)
    return report
