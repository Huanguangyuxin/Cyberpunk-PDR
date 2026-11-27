"""Package the four independent editable DCC rigs as one glTF joint table."""
import json
import struct

import numpy as np


def share_cat_joint_table(path):
    source = path.read_bytes()
    size = struct.unpack_from('<I', source, 12)[0]
    model = json.loads(source[20:20 + size])
    binary = bytearray(source[28 + size:])
    del source
    skins = model['skins']
    nodes = model['nodes']
    if len(skins) != 4 or any(len(s['joints']) != 2 for s in skins):
        raise ValueError('Expected the four independently posed two-bone cat rigs')
    joints = []
    inverse_bind = bytearray()
    offsets = []
    parents = []
    for skin in skins:
        offsets.append(len(joints))
        joints.extend(skin['joints'])
        parents.append(next(i for i, n in enumerate(nodes) if n.get('name') == skin['name']))
        matrices = model['accessors'][skin['inverseBindMatrices']]
        view = model['bufferViews'][matrices['bufferView']]
        if (matrices['type'], matrices['componentType'], matrices['count']) != ('MAT4', 5126, 2):
            raise ValueError('Invalid cat inverse bind matrices')
        start = view.get('byteOffset', 0) + matrices.get('byteOffset', 0)
        inverse_bind.extend(binary[start:start + 128])

    # Each source mesh uses its own joint index stream. Its weights and all
    # bind-space positions stay byte-identical. Only the indices are rebased.
    seen = set()
    for node in nodes:
        if 'skin' not in node:
            continue
        if '_CAT_BODY_' not in node['name']:
            raise ValueError('Unexpected skinned node: ' + node['name'])
        offset = offsets[node['skin']]
        for primitive in model['meshes'][node['mesh']]['primitives']:
            index = primitive['attributes']['JOINTS_0']
            if index in seen:
                raise ValueError('Expected an independent vertex stream per cat')
            seen.add(index)
            entry = model['accessors'][index]
            view = model['bufferViews'][entry['bufferView']]
            dtype = np.dtype({5121: 'u1', 5123: '<u2'}[entry['componentType']])
            start = view.get('byteOffset', 0) + entry.get('byteOffset', 0)
            indices = np.ndarray((entry['count'], 4), dtype, buffer=binary, offset=start,
                                 strides=(view.get('byteStride', 4 * dtype.itemsize), dtype.itemsize))
            if indices.max() > 1:
                raise ValueError('Joint outside the original feline rig')
            indices += offset
            del indices
        node['skin'] = 0

    # All joints in a glTF skin share a scene-space ancestor. Each of the
    # existing four rig transforms keeps its original local pose under it.
    scene_roots = model['scenes'][model.get('scene', 0)]['nodes']
    for rig in parents:
        scene_roots.remove(rig)
    root = len(nodes)
    scene_roots.append(root)
    nodes.append({'name': 'P2R_VIP_CAT_ARMATURES', 'children': parents})
    offset = len(binary)
    binary.extend(inverse_bind)
    view_index = len(model['bufferViews'])
    model['bufferViews'].append({'buffer': 0, 'byteOffset': offset, 'byteLength': len(inverse_bind)})
    bind_index = len(model['accessors'])
    model['accessors'].append({'bufferView': view_index, 'componentType': 5126,
                               'count': len(joints), 'type': 'MAT4'})
    model['skins'] = [{'name': 'Reclining cats', 'skeleton': root, 'joints': joints,
                       'inverseBindMatrices': bind_index}]
    model['buffers'][0]['byteLength'] = len(binary)
    header = json.dumps(model, separators=(',', ':'), ensure_ascii=False).encode()
    header += b' ' * (-len(header) % 4)
    with path.open('wb') as stream:
        stream.write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(header) + len(binary),
                                 len(header), 0x4e4f534a))
        stream.write(header)
        stream.write(struct.pack('<II', len(binary), 0x004e4942))
        stream.write(binary)
