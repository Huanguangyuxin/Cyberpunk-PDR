"""Install three Blender-exported mesh channels without renumbering imported ForgeaX IDs."""
import argparse
import json
import struct
from pathlib import Path

PARTS = ('Opal pendant envelopes', 'Pendant ferrule', 'Pendant cable')


def read_glb(path):
    data = path.read_bytes()
    length = struct.unpack_from('<I', data, 12)[0]
    return json.loads(data[20:20+length]), memoryview(data)[28+length:]


def channels(doc, name):
    prim, = next(mesh for mesh in doc['meshes'] if mesh['name'] == name)['primitives']
    return {**prim['attributes'], 'indices':prim['indices']}


def install(base, donor, out):
    doc, data = read_glb(base)
    parts, part_data = read_glb(donor)
    chunks = [data[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in doc['bufferViews']]
    for name in PARTS:
        src, dst = channels(parts, name), channels(doc, name)
        if src.keys() != dst.keys():
            raise ValueError(f'Missing original channel in {name}')
        for semantic, index in dst.items():
            accessor = doc['accessors'][index]
            replacement = dict(parts['accessors'][src[semantic]])
            v = parts['bufferViews'][replacement['bufferView']]
            n = accessor['bufferView']
            # Each channel has its own view in this exporter. No shared/interleaved mutations.
            if sum(item['bufferView'] == n for item in doc['accessors']) != 1:
                raise ValueError(f'Unexpected shared buffer in {name}/{semantic}')
            if 'byteStride' in doc['bufferViews'][n] or 'byteStride' in v:
                raise ValueError('Expected one tightly packed view per channel')
            offset = v.get('byteOffset',0)
            chunks[n] = part_data[offset:offset+v['byteLength']]
            doc['accessors'][index] = {**replacement, 'bufferView':n}
    binary = bytearray()
    for v, chunk in zip(doc['bufferViews'],chunks):
        v.update(byteOffset=len(binary), byteLength=len(chunk))
        binary.extend(chunk)
        binary.extend(b'\0'*(-len(binary)%4))
    doc['buffers'][0]['byteLength'] = len(binary)
    head = json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    head += b' ' * (-len(head)%4)
    temp = out.with_suffix('.pendant-tmp')
    with temp.open('wb') as f:
        f.write(struct.pack('<4sIIII', b'glTF',2,28+len(head)+len(binary),len(head),0x4E4F534A))
        f.write(head)
        f.write(struct.pack('<II',len(binary),0x004e4942))
        f.write(binary)
    temp.replace(out)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ('original','donor','destination'):
        p.add_argument(arg,type=Path)
    args = p.parse_args()
    install(args.original,args.donor,args.destination)
