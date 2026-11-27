"""Read-only structural probe of the installed D189 scene GLB.

Prints node names, world bounds of the architectural shells, and the accessor
layout of the walls so the phase-2 openings can be cut on real geometry.
"""
import json
import struct
import sys
from pathlib import Path

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else
           '/Users/arkliang/Documents/ChatGPT/chatGPT工作文件夹/UGit_Upload/forgeax-cedar-forest/.local-workdata/d189-phase2-ring/Cyberpunk-PDR-2026-11-02/Engine_Workspace/afterlife-engine/assets/Club_Upper_WB015_bcf6514f.glb')
data = SRC.read_bytes()
magic, version, length = struct.unpack_from('<4sII', data, 0)
assert magic == b'glTF'
off = 12
chunks = []
while off < length:
    n, kind = struct.unpack_from('<I4s', data, off)
    off += 8
    chunks.append((kind, data[off:off + n]))
    off += n
j = json.loads(chunks[0][1].decode('utf-8'))
bin_chunk = chunks[1][1] if len(chunks) > 1 and chunks[1][0] == b'BIN\x00' else b''

print('GLB', SRC.name, len(data), 'bytes', version, 'nodes', len(j.get('nodes', [])),
      'meshes', len(j.get('meshes', [])), 'materials', len(j.get('materials', [])))
print('scene nodes', j.get('scenes', [{}])[0].get('nodes', [])[:10])

want = {'ARCH_WALLS_WEN', 'ARCH_WALL_SOUTH', 'ARCH_UPPER_DECK', 'ARCH_DECK_BEAMS_FASCIA',
        'RAIL_BRIDGE_NORTH', 'RAIL_DECK_SOUTH', 'RAIL_GAL_W', 'RAIL_GAL_E',
        'STAIR_W', 'STAIR_E', 'STAIR_W_GLASS', 'STAIR_E_GLASS',
        'DECOR_ENTRANCE_DOORS', 'ARCH_FLOOR_SLAB', 'ARCH_DANCE_FLOOR',
        'STAGE_PLATFORM_DJ', 'BAR_COUNTER_L', 'BAR_BACK_BAR'}
for idx, node in enumerate(j.get('nodes', [])):
    name = node.get('name', '')
    if name not in want:
        continue
    mesh = j['meshes'][node['mesh']] if 'mesh' in node else None
    info = {'index': idx, 'name': name, 'translation': node.get('translation'),
            'rotation': node.get('rotation'), 'scale': node.get('scale'),
            'matrix': node.get('matrix'), 'mesh': mesh.get('name') if mesh else None}
    if mesh:
        for p in mesh.get('primitives', []):
            acc = j['accessors'][p['attributes']['POSITION']]
            info.setdefault('primitives', []).append({
                'posAccessor': p['attributes']['POSITION'], 'count': acc['count'],
                'min': acc.get('min'), 'max': acc.get('max'),
                'indices': p.get('indices'), 'material': p.get('material'),
                'mode': p.get('mode', 4)})
    print(json.dumps(info, ensure_ascii=False))

# All node names beginning ARCH / STAIR / RAIL, for a complete inventory.
print('--- architectural node inventory ---')
for idx, node in enumerate(j.get('nodes', [])):
    n = node.get('name', '')
    if n.startswith(('ARCH_', 'STAIR_', 'RAIL_', 'VIP_', 'DECOR_ENTRANCE')):
        print(idx, n, 'mesh' if 'mesh' in node else 'group')
