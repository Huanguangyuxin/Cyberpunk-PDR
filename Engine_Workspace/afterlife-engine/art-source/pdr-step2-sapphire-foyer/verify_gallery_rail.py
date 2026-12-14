"""Run with Blender -b PDR-Step2-Sapphire-Foyer.blend --python-exit-code 1 -P verify_gallery_rail.py."""

import json
import bmesh
import bpy


def check_panels(obj):
    mesh = obj.data
    assert mesh.uv_layers.active is not None
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        seen = set()
        uv = bm.loops.layers.uv.active
        counts = {'SF_Mesh_Glass': 0, 'SF_Mesh_Glass_Side': 0}
        for face in bm.faces:
            name = mesh.materials[face.material_index].name
            if name not in counts or face in seen:
                continue
            stack = [face]
            component = set()
            while stack:
                current = stack.pop()
                if current in component:
                    continue
                assert current.material_index == face.material_index
                corners = {(round(loop[uv].uv.x, 5), round(loop[uv].uv.y, 5)) for loop in current.loops}
                assert corners == {(0, 0), (1, 0), (1, 1), (0, 1)}, corners
                component.add(current)
                for edge in current.edges:
                    assert edge.is_manifold and edge.is_contiguous, 'Open pane or flipped winding'
                    stack.extend(edge.link_faces)
            seen.update(component)
            points = [obj.matrix_world @ v.co for f in component for v in f.verts]
            extent = [max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)]
            assert abs(min(extent) - .018) < 1e-5, extent
            assert abs(extent[2] - .872) < 1e-5, extent
            counts[name] += 1
        assert list(counts.values()) == [16, 14], counts
        print('GALLERY_OK', json.dumps(counts))
    finally:
        bm.free()


if __name__ == '__main__':
    check_panels(bpy.data.objects['SF_BRIDGE_BALUSTRADE'])
