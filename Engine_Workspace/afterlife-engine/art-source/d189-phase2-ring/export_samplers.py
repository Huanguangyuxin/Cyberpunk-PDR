"""Keep the existing repeating sampler identity and name the optical displays' clamp sampler."""
import json
from pathlib import Path
import struct


def name_display_sampler(path):
    data=path.read_bytes()
    size=struct.unpack_from('<I',data,12)[0]
    header=json.loads(data[20:20+size])
    for sampler in header.get('samplers',[]):
        if sampler.get('wrapS')==33071 and sampler.get('wrapT')==33071:
            sampler['name']='Foyer optical display clamp'
    encoded=json.dumps(header,separators=(',',':'),ensure_ascii=False).encode()
    encoded+=b' '*(-len(encoded)%4)
    tail=memoryview(data)[20+size:]
    with path.open('wb') as f:
        f.write(struct.pack('<4sIIII',b'glTF',2,20+len(encoded)+len(tail),len(encoded),0x4e4f534a))
        f.write(encoded)
        f.write(tail)

if __name__=='__main__':
    import sys
    name_display_sampler(Path(sys.argv[1]))
