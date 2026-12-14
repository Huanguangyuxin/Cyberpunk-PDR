import json
import struct
from pathlib import Path

path = Path("assets/PDR-Step6-Architectural-Props.glb")
raw = path.read_bytes()
magic, ver, length = struct.unpack_from("<4sII", raw, 0)
assert magic == b"glTF" and ver == 2
jlen, jtype = struct.unpack_from("<II", raw, 12)
assert jtype == 0x4E4F534A
gltf = json.loads(raw[20 : 20 + jlen].decode("utf-8"))
bin_chunk = raw[20 + jlen :]

ext_used = set(gltf.get("extensionsUsed", []))
ext_used.update(["KHR_materials_transmission", "KHR_materials_ior", "KHR_materials_clearcoat"])
gltf["extensionsUsed"] = sorted(ext_used)

updated = []
for m in gltf.get("materials", []):
    name = m.get("name", "")
    if name == "S6_Cut_Crystal_Flask":
        m.clear()
        m.update({
            "name": "S6_Cut_Crystal_Flask",
            "doubleSided": True,
            "pbrMetallicRoughness": {
                "baseColorFactor": [0.82, 0.89, 0.92, 1.0],
                "metallicFactor": 0.0,
                "roughnessFactor": 0.035,
            },
            "extensions": {
                "KHR_materials_transmission": {"transmissionFactor": 0.95},
                "KHR_materials_ior": {"ior": 1.52},
            },
        })
        updated.append(name)
    elif name == "S6_Single_Malt_Amber_Spirit":
        m.clear()
        m.update({
            "name": "S6_Single_Malt_Amber_Spirit",
            "pbrMetallicRoughness": {
                "baseColorFactor": [0.84, 0.34, 0.05, 1.0],
                "metallicFactor": 0.02,
                "roughnessFactor": 0.06,
            },
            "extensions": {
                "KHR_materials_clearcoat": {"clearcoatFactor": 0.85, "clearcoatRoughnessFactor": 0.05},
            },
        })
        updated.append(name)
    elif name == "S6_Celadon_Ivory_Porcelain":
        # Transform chalky pale white tea set into dark kiln-glazed smoked celadon-jade porcelain
        m.clear()
        m.update({
            "name": "S6_Celadon_Ivory_Porcelain",
            "pbrMetallicRoughness": {
                "baseColorFactor": [0.085, 0.165, 0.155, 1.0],
                "metallicFactor": 0.03,
                "roughnessFactor": 0.14,
            },
            "extensions": {
                "KHR_materials_clearcoat": {"clearcoatFactor": 0.92, "clearcoatRoughnessFactor": 0.06},
            },
        })
        updated.append(name)

assert len(updated) == 3, f"Expected 3 updated materials, got {updated}"
assert len(gltf["meshes"]) == 35, f"Expected 35 meshes, got {len(gltf['meshes'])}"

jb = json.dumps(gltf, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
jpad = (-len(jb)) % 4
if jpad:
    jb += b" " * jpad

out = bytearray()
out += struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(jb) + len(bin_chunk))
out += struct.pack("<II", len(jb), 0x4E4F534A)
out += jb
out += bin_chunk
path.write_bytes(out)
print(f"Updated Step 6 VIP coffee table materials: {updated} (35 meshes, {len(gltf['nodes'])} nodes preserved)")
