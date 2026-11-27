"""Transplant the authored meshes into the original two import authorities.
Node indices, transforms, mesh names and unrelated geometry stay intact.
Repack buffer views after replacement so displaced geometry doesn't ship.
"""
from pathlib import Path
import collections, copy, hashlib, json, struct
from stage_plenum import prune_stage_only
ROOT=Path(__file__).resolve().parent
ASSETS=ROOT.parent.parent/'assets'
class File:
    def __init__(self,path):
        self.path=path
        with path.open('rb') as f:
            f.seek(12);n,kind=struct.unpack('<II',f.read(8));assert kind==0x4E4F534A
            self.doc=json.loads(f.read(n));n,kind=struct.unpack('<II',f.read(8));assert kind==0x004e4942
            self.data=f.read(n)
        self.extra={}
        self.names={n.get('name'):n for n in self.doc['nodes']}
    def block(self,i):
        if i in self.extra:return self.extra[i]
        v=self.doc['bufferViews'][i];start=v.get('byteOffset',0)
        return memoryview(self.data)[start:start+v['byteLength']]
    def add(self,key,val):
        arr=self.doc.setdefault(key,[]);arr.append(val);return len(arr)-1
    def save(self):
        d=self.doc
        # Only remove retired materials owned by this renovation. Other material library donors
        # may be addressed by ForgeaX at runtime even when no default mesh references them.
        material_uses=[prim for mesh in d['meshes'] for prim in mesh['primitives'] if 'material' in prim]
        used={prim['material'] for prim in material_uses}
        keep=[i for i,m in enumerate(d['materials']) if i in used or not m.get('name','').startswith('Sapphire ')]
        remap={old:new for new,old in enumerate(keep)}
        for prim in material_uses:prim['material']=remap[prim['material']]
        d['materials']=[d['materials'][i] for i in keep]
        assert not d.get('animations') and not d.get('skins')
        access=[]
        for m in d['meshes']:
            for p in m['primitives']:
                assert not p.get('targets')
                access.append((p,'indices'))
                access.extend((p['attributes'],k) for k in p['attributes'])
        ids=sorted(set(row[k] for row,k in access));map_a={v:i for i,v in enumerate(ids)}
        for row,k in access:row[k]=map_a[row[k]]
        d['accessors']=[d['accessors'][i] for i in ids]
        refs=d['accessors']+d['images'];ids=sorted(set(r['bufferView'] for r in refs))
        map_v={v:i for i,v in enumerate(ids)}
        blocks=[];views=[];size=0
        for i in ids:
            raw=self.block(i);pad=b'\0'*(-len(raw)%4)
            v=d['bufferViews'][i].copy();v.update(byteOffset=size,byteLength=len(raw))
            views.append(v);blocks.extend((raw,pad));size+=len(raw)+len(pad)
        for r in refs:r['bufferView']=map_v[r['bufferView']]
        d['bufferViews']=views;d['buffers'][0]['byteLength']=size
        head=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode();head+=b' '*(-len(head)%4)
        temp=self.path.with_suffix('.r8temp')
        with temp.open('wb') as f:
            f.write(struct.pack('<4sIIII',b'glTF',2,28+size+len(head),len(head),0x4E4F534A));f.write(head)
            f.write(struct.pack('<II',size,0x004e4942));f.writelines(blocks)
        temp.replace(self.path)
class Transplant:
    def __init__(self,src,dst):
        self.src=src;self.dst=dst;self.cache={}
    def ref(self,key,i):
        ident=(key,i)
        if ident in self.cache:return self.cache[ident]
        d=self.dst;s=self.src
        val=copy.deepcopy(s.doc[key][i])
        found=None
        if key=='accessors':
            assert 'sparse' not in val
            val['bufferView']=self.ref('bufferViews',val['bufferView'])
        elif key=='bufferViews':
            j=d.add(key,val);d.extra[j]=s.block(i);self.cache[ident]=j;return j
        elif key=='samplers':
            found=next((j for j,v in enumerate(d.doc[key]) if v==val),None)
        elif key=='images':
            found=next((j for j,v in enumerate(d.doc[key]) if v.get('name')==val['name']),None)
            val['bufferView']=self.ref('bufferViews',val['bufferView'])
        elif key=='textures':
            val['source']=self.ref('images',val['source'])
            if 'sampler' in val:val['sampler']=self.ref('samplers',val['sampler'])
            found=next((j for j,v in enumerate(d.doc[key]) if v==val),None)
        elif key=='materials':
            found=next((j for j,v in enumerate(d.doc[key]) if v.get('name')==val['name']),None)
            if found is None or val['name'].startswith('Sapphire '):
                for dic,k in ((val,'normalTexture'),(val,'emissiveTexture'),(val,'occlusionTexture'),(val.get('pbrMetallicRoughness',{}),'metallicRoughnessTexture'),(val.get('pbrMetallicRoughness',{}),'baseColorTexture')):
                    if k in dic:dic[k]['index']=self.ref('textures',dic[k]['index'])
            else:
                self.cache[ident]=found;return found
        if found is not None:
            if key in ('materials','images'):d.doc[key][found]=val
            self.cache[ident]=found;return found
        j=d.add(key,val);self.cache[ident]=j;return j
    def mesh(self,src_name,dst_name):
        s,d=self.src,self.dst
        source=s.doc['meshes'][s.names[src_name]['mesh']]
        sink=d.doc['meshes'][d.names[dst_name]['mesh']]
        ps=[]
        for v in source['primitives']:
            p=copy.deepcopy(v);p['indices']=self.ref('accessors',p['indices'])
            for k,i in p['attributes'].items():p['attributes'][k]=self.ref('accessors',i)
            p['material']=self.ref('materials',p['material']);ps.append(p)
        sink['primitives']=ps
        return {'mesh':sink['name'],'primitives':len(ps),'triangles':sum(d.doc['accessors'][p['indices']]['count']//3 for p in ps)}
def strip_dead_fixture(d, name):
    node=d.names.get(name)
    if not node or 'mesh' not in node:return
    old=node.pop('mesh')
    if any(n.get('mesh')==old for n in d.doc['nodes']):return
    d.doc['meshes'].pop(old)
    for n in d.doc['nodes']:
        if n.get('mesh',-1)>old:n['mesh']-=1
parts=File(ROOT/'ceiling-parts.glb')
wall=File(ROOT.parent/'d189-phase2-ring/D189-Phase2-Wall.glb')
stats={}
for file,names in [('Club_Upper_WB015_bcf6514f.glb',['ARCH_ROOF_SLAB','ARCH_ROOF_BEAMS','CEIL_L_01']),('WB018_lizzie_badb10cd.glb',['WB018_CEIL_BAND_FRONT','WB018_ROOF_LIGHT_BANDS_COOL'])]:
    doc=File(ASSETS/file);ops=Transplant(parts,doc)
    stats[file]={k:ops.mesh(k,k) for k in names}
    if file.startswith('Club_'):
        stats[file]['ARCH_WALLS_WEN']=Transplant(wall,doc).mesh('P2R_HALL_WALL','ARCH_WALLS_WEN')
        strip_dead_fixture(doc,'FIX_ROOF_LIGHT_BANDS')
        strip_dead_fixture(doc,'FIX_SOFFIT_PENDANTS')
        stage_cleanup=prune_stage_only(doc)
        if any(stage_cleanup.values()):
            (ROOT/'舞台封板内旧件清理.json').write_text(json.dumps(stage_cleanup,indent=2)+'\n')
    doc.save()
    stats[file]['sha256']=hashlib.sha256(doc.path.read_bytes()).hexdigest()
(ROOT/'installation.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
