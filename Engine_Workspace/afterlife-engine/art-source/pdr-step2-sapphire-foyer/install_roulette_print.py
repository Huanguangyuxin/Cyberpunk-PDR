"""Install the Blender-authored roulette additions into an accepted foyer without re-exporting its other rooms."""
import argparse
import runpy
import json
import struct
from pathlib import Path

def read(path):
    data=path.read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    g=json.loads(data[20:20+n]);raw=data[28+n:]
    return g,[raw[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in g['bufferViews']]

def install(base,donor,dest):
    g,chunks=read(base);other,replacements=read(donor)
    table=next(m for m in g['meshes'] if m['name'].startswith('SF_CASINO_TABLES'))
    assert not any(m['name'].startswith('SF_Roulette_Antiglare') for m in g['materials'])
    retired=runpy.run_path(str(Path(__file__).with_name('roulette_dimensions.py')))['retired']
    removed=0
    for p in table['primitives']:
        name=g['materials'][p['material']]['name']
        if name not in ('SF_Emerald_Felt','SF_Champagne_Bronze','SF_Antique_Bronze','SF_Obsidian_Marble'):continue
        pos=g['accessors'][p['attributes']['POSITION']];xyz=list(struct.iter_unpack('<3f',chunks[pos['bufferView']]))
        ix=g['accessors'][p['indices']];fmt={5123:'<3H',5125:'<3I'}[ix['componentType']]
        tris=list(struct.iter_unpack(fmt,chunks[ix['bufferView']]))
        keep=[t for t in tris if not retired(name,[xyz[i] for i in t])]
        if len(keep)==len(tris):continue
        removed+=len(tris)-len(keep)
        ids=sorted({i for t in keep for i in t});to={i:j for j,i in enumerate(ids)}
        for sem,am in p['attributes'].items():
            a=g['accessors'][am];v=a['bufferView'];dat=chunks[v];size=len(dat)//a['count']
            assert 'byteStride' not in g['bufferViews'][v] and len(dat)==size*a['count']
            chunks[v]=b''.join(dat[i*size:(i+1)*size] for i in ids);a['count']=len(ids)
            if sem=='POSITION':
                for key,fn in [('min',min),('max',max)]:
                    a[key]=[fn(xyz[i][k] for i in ids) for k in range(3)]
        chunks[ix['bufferView']]=b''.join(struct.pack(fmt,*(to[i] for i in t)) for t in keep);ix['count']=len(keep)*3
    assert 400<removed<1000,removed
    # Imported GUIDs for existing materials, samplers, meshes and the scene are positional. Append new definitions.
    assert g['samplers']==other['samplers']
    v0=len(chunks);g['bufferViews']+=other['bufferViews'];chunks+=replacements
    a0=len(g['accessors'])
    for a in other['accessors']:a['bufferView']+=v0
    g['accessors']+=other['accessors']
    i0=len(g['images'])
    for im in other['images']:im['bufferView']+=v0
    g['images']+=other['images']
    ti={}
    for i,t in enumerate(other['textures']):
        item=dict(t,source=t['source']+i0)
        if item not in g['textures']:g['textures'].append(item)
        ti[i]=g['textures'].index(item)
    mi={}
    for i,mat in enumerate(other['materials']):
        name=mat['name'];old=next((j for j,m in enumerate(g['materials']) if m['name']==name),None)
        if old is None:
            for obs in [mat,mat.get('pbrMetallicRoughness',{})]:
                for key,val in obs.items():
                    if key.endswith('Texture'):val['index']=ti[val['index']]
            old=len(g['materials']);g['materials'].append(mat)
        mi[i]=old
    added=0
    for p in other['meshes'][0]['primitives']:
        p['indices']+=a0;p['material']=mi[p['material']];p['attributes']={k:v+a0 for k,v in p['attributes'].items()}
        added+=g['accessors'][p['indices']]['count']//3;table['primitives'].append(p)
    raw=bytearray()
    for v,data in zip(g['bufferViews'],chunks):
        v.update(byteOffset=len(raw),byteLength=len(data));raw.extend(data);raw.extend(b'\0'*(-len(raw)%4))
    g['buffers'][0]['byteLength']=len(raw)
    head=json.dumps(g,separators=(',',':')).encode();head+=b' '*(-len(head)%4)
    dest.write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(head)+len(raw),len(head),0x4e4f534a)+head+struct.pack('<II',len(raw),0x4e4942)+raw)
    print('Original tabletop and wheel triangles removed:',removed,'New triangles:',added)
    print('Final table triangles',sum(g['accessors'][p['indices']]['count']//3 for p in table['primitives']))

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for key in ('base','donor','dest'):ap.add_argument(key,type=Path)
    args=ap.parse_args();install(args.base,args.donor,args.dest)
