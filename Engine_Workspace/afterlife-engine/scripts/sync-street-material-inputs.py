"""Resolve the street shader's UV0 inputs from the current imported Blender asset."""
import json
import struct
from pathlib import Path

assets = Path(__file__).resolve().parents[1] / 'assets'
source = assets / 'D189-Phase2-Ring.glb'
with source.open('rb') as handle:
    handle.seek(12)
    length, tag = struct.unpack('<I4s', handle.read(8))
    assert tag == b'JSON'
    model = json.loads(handle.read(length))

meta = json.loads(source.with_suffix('.glb.meta.json').read_text())
guids = {entry['sourceKey']: entry['guid'] for entry in meta['subAssets']}

def texture_guid(slot):
    if slot.get('texCoord', 0) != 0 or 'KHR_texture_transform' in slot.get('extensions', {}):
        raise ValueError('Door detail must use the authored UV0 coordinates')
    image = model['textures'][slot['index']]['source']
    return guids['texture:' + model['images'][image]['name']]

inputs = {}
for name in ('Street | Threshold basalt', 'Street | Folded blade', 'Street | Milled fold'):
    material = next(m for m in model['materials'] if m['name'] == name)
    pbr = material['pbrMetallicRoughness']
    inputs[name] = dict(color=pbr.get('baseColorFactor', [1,1,1,1]),
                        roughness=pbr.get('roughnessFactor', 1), metallic=pbr.get('metallicFactor', 1),
                        normalScale=material['normalTexture'].get('scale', 1),
                        albedo=texture_guid(pbr['baseColorTexture']),
                        orm=texture_guid(pbr['metallicRoughnessTexture']),
                        normal=texture_guid(material['normalTexture']))
(assets / 'pdr-street-finish-inputs.ts').write_text(
    '// From the ring GLB and its import receipt. Regenerate with scripts/sync-street-material-inputs.py.\n'
    + 'export const streetSolidInputs = ' + json.dumps(inputs, indent=2) + ' as const;\n')
