"""Decode the installed hall wall mesh so phase-2 door openings are cut on real faces.

Pure stdlib: the workspace Python has no numpy, Blender's interpreter does.
"""
import json
import struct
import sys
from pathlib import Path

path = Path(sys.argv[1])
raw = path.read_bytes()
_, _, total = struct.unpack_from('<4sII', raw, 0)
off, chunks = 12, []
while off < total:
    n, kind = struct.unpack_from('<I4s', raw, off)
    off += 8
    chunks.append((kind, raw[off:off + n]))
    off += n
j = json.loads(chunks[0][1].decode())
blob = next(c for k, c in chunks if k == b'BIN\x00')

FMT = {5120: 'b', 5121: 'B', 5122: 'h', 5123: 'H', 5125: 'I', 5126: 'f'}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def read(accessor_idx):
    a = j['accessors'][accessor_idx]
    bv = j['bufferViews'][a['bufferView']]
    start = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    n = NC[a['type']]
    f = '<' + FMT[a['componentType']]
    size = struct.calcsize(f)
    stride = bv.get('byteStride') or size * n
    rows = []
    for i in range(a['count']):
        base = start + i * stride
        rows.append(struct.unpack_from('<' + FMT[a['componentType']] * n, blob, base))
    return rows


WANT = set(sys.argv[2:]) if len(sys.argv) > 2 else {'ARCH_WALLS_WEN', 'ARCH_WALL_SOUTH'}
for node in j['nodes']:
    if node.get('name') not in WANT:
        continue
    prim = j['meshes'][node['mesh']]['primitives'][0]
    p = read(prim['attributes']['POSITION'])
    flat = [v for row in read(prim['indices']) for v in row]
    print(node['name'], 'verts', len(p), 'tris', len(flat) // 3, 'mat', prim.get('material'))
    print('bbox', [min(v[k] for v in p) for k in range(3)], [max(v[k] for v in p) for k in range(3)])
    print('unique Y', sorted({round(v[1], 3) for v in p}))
    for ti in range(len(flat) // 3):
        t = flat[ti * 3:ti * 3 + 3]
        v = [p[k] for k in t]
        c = [sum(q[k] for q in v) / 3 for k in range(3)]
        if abs(c[0]) > 13.5:
            print('  T%d centroid %s x[%.2f,%.2f] y[%.2f,%.2f] z[%.2f,%.2f]' % (
                ti, [round(q, 2) for q in c],
                min(q[0] for q in v), max(q[0] for q in v),
                min(q[1] for q in v), max(q[1] for q in v),
                min(q[2] for q in v), max(q[2] for q in v)))

# Optional phase-2 upper-connector / stair-view triangle probe.  Coordinates
# are the GLB's native Y-up metres; the inspected finishing nodes have identity
# transforms, so POSITION triples are already Engine coordinates.
if len(sys.argv) > 2:
    boxes = [
        ('W_UPPER', (-14.65, 3.25, -22.50), (-13.85, 6.50, -19.90)),
        ('E_UPPER', (13.85, 3.25, -22.50), (14.65, 6.50, -19.90)),
        ('W_STAIR_VIEW', (-21.30, 0.00, -18.00), (-13.80, 6.50, -11.40)),
        ('E_STAIR_VIEW', (13.80, 0.00, -18.00), (21.30, 6.50, -11.40)),
    ]
    for node in j['nodes']:
        name = node.get('name', '')
        if name not in WANT or 'mesh' not in node:
            continue
        mesh = j['meshes'][node['mesh']]
        for pi, prim in enumerate(mesh.get('primitives', [])):
            p = read(prim['attributes']['POSITION'])
            flat = [v for row in read(prim['indices']) for v in row]
            print('--- UPPER PROBE', name, 'prim', pi,
                  'verts', len(p), 'tris', len(flat) // 3, 'mat', prim.get('material'))
            print('  bbox', [round(min(v[k] for v in p), 3) for k in range(3)],
                  [round(max(v[k] for v in p), 3) for k in range(3)])
            ys = sorted({round(v[1], 3) for v in p})
            print('  uniqueY', len(ys), 'first', ys[:8], 'last', ys[-8:])
            for label, lo, hi in boxes:
                allin = centroid = overlap = 0
                ext = [0.0, 0.0, 0.0]
                samples = []
                for ti in range(len(flat) // 3):
                    t = flat[ti * 3:ti * 3 + 3]
                    v = [p[k] for k in t]
                    mn = [min(q[k] for q in v) for k in range(3)]
                    mx = [max(q[k] for q in v) for k in range(3)]
                    if all(mn[k] <= hi[k] and mx[k] >= lo[k] for k in range(3)):
                        overlap += 1
                        for k in range(3):
                            ext[k] = max(ext[k], mx[k] - mn[k])
                    if all(lo[k] <= q[k] <= hi[k] for q in v for k in range(3)):
                        allin += 1
                    c = [sum(q[k] for q in v) / 3 for k in range(3)]
                    if all(lo[k] <= c[k] <= hi[k] for k in range(3)):
                        centroid += 1
                        if len(samples) < 8:
                            samples.append((ti, [round(q, 2) for q in c],
                                            [round(q, 2) for q in mn], [round(q, 2) for q in mx]))
                print(' ', label, 'overlap', overlap, 'allin', allin,
                      'centroid', centroid, 'maxExtent', [round(e, 3) for e in ext])
                for s in samples:
                    print('    sample', s)
