"""Publish Blender attribute streams for the six named meshes. Cannot add materials, slots or textures."""
from pathlib import Path
import hashlib, json, struct,sys,copy
import numpy as np
folder=Path(sys.argv[1])
dest=folder/'ready';dest.mkdir(exist_ok=True)
targets={'SF_BRIDGE_TRUSS_mesh':24000, 'D189 Stage Side Booth Module':26000,
         'R8_Tailored_Swivel_Stool':8500, **{'Fan blade '+suffix:4500 for suffix in ('uplight housing','footlight glass','plinth shoes')}}
sha=lambda b:hashlib.sha256(b).hexdigest()
def load(f):
    b=f.read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    g=json.loads(b[20:20+n]); start=28+n
    return g,[b[start+v.get('byteOffset',0):start+v.get('byteOffset',0)+v['byteLength']] for v in g['bufferViews']]
def images(g,views):
    return [sha(views[i['bufferView']]) for i in g.get('images',[])]
def write(p,g,views):
    packed=bytearray()
    for v,b in zip(g['bufferViews'],views):
        v.update(byteOffset=len(packed),byteLength=len(b))
        packed+=b;packed+=b'\0'*(-len(b)%4)
    g['buffers'][0]['byteLength']=len(packed)
    d=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode()
    d+=b' '*(-len(d)%4)
    p.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(packed)+len(d)+28,len(d),b'JSON')+d+struct.pack('<I4s',len(packed),b'BIN\0')+packed)
def slots(g,m):
    return {g['materials'][p['material']]['name']:p for p in m['primitives']}
def streams(p):return dict(p['attributes'],indices=p['indices'])
def triangles(g,m):return sum(g['accessors'][p['indices']]['count']//3 for p in m['primitives'])
def allmeshes(g,views):
    return {m['name']:[[name,[(k,sha(views[g['accessors'][j]['bufferView']])) for k,j in streams(p).items()]] for name,p in slots(g,m).items()] for m in g['meshes']}
stats={};delta={};count=0
targets={k:v for k,v in targets.items() if k in ('SF_BRIDGE_TRUSS_mesh','Fan blade footlight glass','Fan blade uplight housing')}
for p in sorted((folder/'base').glob('*.glb')):
    g,v=load(p)
    native,nv=load(folder/'native'/p.name)
    authored={m['name']:m for m in native['meshes']}
    ref=images(g,v);before=allmeshes(g,v);count+=len(before)
    for m in g['meshes']:
        name=m['name']
        if name not in targets:continue
        replacement=authored[name]
        slots1=slots(g,m);slots2=slots(native,replacement)
        assert slots1.keys()==slots2.keys()
        old=triangles(g,m)
        for mat,orig in slots1.items():
            if name=='D189 Stage Side Booth Module' and mat not in ('HTB_Oxblood_Leather','HTB_Charcoal_Leather'):continue
            if name=='SF_BRIDGE_TRUSS_mesh' and mat not in ('SF_Dark_Gunmetal','SF_Forged_Steel','SF_Champagne_Bronze'):continue
            base=streams(orig);new=streams(slots2[mat])
            assert base.keys()==new.keys(),(p.name,name,mat,base,new)
            for key,j in base.items():
                a=g['accessors'][j];b=native['accessors'][new[key]]
                i=a['bufferView'];k=b['bufferView']
                assert sum(z['bufferView']==i for z in g['accessors'])==1
                assert not b.get('byteOffset') and not native['bufferViews'][k].get('byteStride')
                assert a['type']==b['type'] and g['bufferViews'][i].get('target')==native['bufferViews'][k].get('target')
                v[i]=nv[k];g['accessors'][j]=dict(b,bufferView=i)
            def attr(key,w):
                return np.frombuffer(v[g['accessors'][base[key]]['bufferView']],'<f4').reshape(-1,w)
            t=attr('TANGENT',4);n=attr('NORMAL',3)
            # Undo Blender glTF tangent quantisation without changing handedness.
            u=t.astype('d');norm=n.astype('d')
            u[:,:3]-=norm*(norm*u[:,:3]).sum(axis=1)[:,None]
            length=np.linalg.norm(u[:,:3],axis=1)
            assert length.min()>.999 and abs(length.max()-1)<.001
            u[:,:3]/=length[:,None]
            v[g['accessors'][base['TANGENT']]['bufferView']]=u.astype('<f4').tobytes()
            t=attr('TANGENT',4)
            assert np.all(np.isfinite(n)) and np.all(np.isfinite(t))
            assert np.max(abs(np.linalg.norm(n,axis=1)-1))<1e-5
            assert np.max(abs(np.linalg.norm(t[:,:3],axis=1)-1))<1e-5
            assert abs((n*t[:,:3]).sum(axis=1)).max()<1e-5,(name,mat)
            ix=g['accessors'][base['indices']]
            ids=np.frombuffer(v[ix['bufferView']],{5123:'<u2',5125:'<u4'}[ix['componentType']]).reshape(-1,3)
            uv=attr('TEXCOORD_0',2)[ids].astype('d')
            assert np.abs(np.linalg.det(uv[:,1:]-uv[:,:1])).min()>1e-12,(name,mat)
        total=triangles(g,m)
        assert total==triangles(native,replacement)<=targets[name]
        delta[name]=[old,total]
    final=dest/p.name
    write(final,g,v)
    h,z=load(final)
    assert images(h,z)==ref
    original,_=load(p)
    for key in ('nodes','scenes','materials','images','textures','samplers','meshes'):assert original.get(key)==h.get(key)
    after=allmeshes(h,z)
    assert {k for k in before if before[k]!=after[k]}==set(before).intersection(targets)
    stats[p.name]={'images':len(ref),'sha256':sha(final.read_bytes()),'imageSha256':ref}
    print(p.name,len(ref))
assert count>4 and sum(d['images'] for d in stats.values())==57
assert len({key for doc in stats.values() for key in doc['imageSha256']})==57, 'unexpected shared PNG'
assert delta.keys()==targets.keys()
assert sum(d[1] for k,d in delta.items() if k.startswith('Fan blade'))<=4500
print(delta)
(folder/'mesh-delta.json').write_text(json.dumps(delta,indent=2))
(folder/'textures.json').write_text(json.dumps(stats,indent=2))
