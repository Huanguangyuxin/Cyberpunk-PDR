from __future__ import annotations
import hashlib
import io
import json
import os
import re
import struct
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(".")
ASSETS = ROOT / "assets"

# 1. Enable UASTC + mipmap: true on the 8 GLB .meta.json files currently missing/auto
UASTC_METAS = [
    "PDR-Step10-Ring-Walls.glb.meta.json",
    "PDR-Step6-Architectural-Props.glb.meta.json",
    "PDR-Step9-Obsidian-Ceiling.glb.meta.json",
    "PDR-Step3-Props-Stairs.glb.meta.json",
    "PDR-Step8-Botanicals.glb.meta.json",
    "PDR_Carpets_D113.glb.meta.json",
    "PDR_Fixtures_D051.glb.meta.json",
    "PDR-D181-Wall-Finishes.glb.meta.json",
]


def load_glb(path: Path):
    raw = path.read_bytes()
    magic, ver, length = struct.unpack_from("<4sII", raw, 0)
    assert magic == b"glTF" and ver == 2
    jlen, jtype = struct.unpack_from("<II", raw, 12)
    assert jtype == 0x4E4F534A
    gltf = json.loads(raw[20 : 20 + jlen].decode("utf-8"))
    bin_chunk = bytearray()
    off = 20 + jlen
    if off + 8 <= len(raw):
        blen, btype = struct.unpack_from("<II", raw, off)
        assert btype == 0x004E4942
        bin_chunk = bytearray(raw[off + 8 : off + 8 + blen])
    return gltf, bin_chunk


def save_glb(path: Path, gltf: dict, bin_chunk: bytes):
    jb = json.dumps(gltf, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    jpad = (-len(jb)) % 4
    if jpad:
        jb += b" " * jpad
    bpad = (-len(bin_chunk)) % 4
    bb = bytes(bin_chunk) + (b"\x00" * bpad if bpad else b"")
    if gltf.get("buffers"):
        gltf["buffers"][0]["byteLength"] = len(bb)
        # Re-encode JSON if buffer byteLength changed padding
        jb = json.dumps(gltf, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        jpad = (-len(jb)) % 4
        if jpad:
            jb += b" " * jpad
    total_len = 12 + 8 + len(jb) + (8 + len(bb) if bb else 0)
    out = bytearray()
    out += struct.pack("<4sII", b"glTF", 2, total_len)
    out += struct.pack("<II", len(jb), 0x4E4F534A)
    out += jb
    if bb:
        out += struct.pack("<II", len(bb), 0x004E4942)
        out += bb
    path.write_bytes(out)


def image_roles_map(gltf: dict):
    imgs = gltf.get("images", [])
    texs = gltf.get("textures", [])
    roles = {i: set() for i in range(len(imgs))}
    for mat in gltf.get("materials", []):
        for role, info in [
            ("baseColor", mat.get("pbrMetallicRoughness", {}).get("baseColorTexture")),
            ("metRough", mat.get("pbrMetallicRoughness", {}).get("metallicRoughnessTexture")),
            ("normal", mat.get("normalTexture")),
            ("occlusion", mat.get("occlusionTexture")),
            ("emissive", mat.get("emissiveTexture")),
        ]:
            if info and "index" in info and info["index"] < len(texs):
                src = texs[info["index"]].get("source")
                if src is not None and src in roles:
                    roles[src].add(role)
    return roles


def resize_png_bytes(chunk: bytes, is_normal: bool, max_dim: int = 1024) -> tuple[bytes, bool, str]:
    try:
        im = Image.open(io.BytesIO(chunk))
    except Exception:
        return chunk, False, "decode-err"
    w, h = im.size
    if max(w, h) <= max_dim:
        return chunk, False, f"{w}x{h}"
    # Preserve aspect ratio, cap largest side at max_dim
    scale = max_dim / max(w, h)
    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
    if is_normal:
        arr = np.asarray(resized.convert("RGB"), dtype=np.float32) / 255.0 * 2.0 - 1.0
        arr[:, :, 2] = np.maximum(arr[:, :, 2], 0.05)
        norms = np.linalg.norm(arr, axis=2, keepdims=True)
        arr = arr / np.maximum(norms, 1e-6)
        rgb = np.clip((arr * 0.5 + 0.5) * 255.0 + 0.5, 0, 255).astype(np.uint8)
        resized = Image.fromarray(rgb, mode="RGB")
    buf = io.BytesIO()
    resized.save(buf, format="PNG", optimize=True)
    new_bytes = buf.getvalue()
    if len(new_bytes) >= len(chunk):
        return chunk, False, f"{w}x{h}-kept-smaller"
    return new_bytes, True, f"{w}x{h}->{nw}x{nh}"


def repack_glb_buffers(gltf: dict, old_bin: bytearray, extra_blobs: dict[int, bytes] | None = None):
    """Repack only referenced bufferViews cleanly with 4-byte alignment."""
    extra_blobs = extra_blobs or {}
    bvs = gltf.get("bufferViews", [])
    used_bvs = set()

    for acc in gltf.get("accessors", []):
        if "bufferView" in acc:
            used_bvs.add(acc["bufferView"])
        sparse = acc.get("sparse")
        if sparse:
            if "indices" in sparse and "bufferView" in sparse["indices"]:
                used_bvs.add(sparse["indices"]["bufferView"])
            if "values" in sparse and "bufferView" in sparse["values"]:
                used_bvs.add(sparse["values"]["bufferView"])
    for img in gltf.get("images", []):
        if "bufferView" in img:
            used_bvs.add(img["bufferView"])
    for anim in gltf.get("animations", []):
        for samp in anim.get("samplers", []):
            pass

    bv_remap = {}
    new_bvs = []
    new_bin = bytearray()
    for old_idx in sorted(used_bvs):
        bv = dict(bvs[old_idx])
        if old_idx in extra_blobs:
            data = extra_blobs[old_idx]
        else:
            off = bv.get("byteOffset", 0)
            blen = bv["byteLength"]
            data = bytes(old_bin[off : off + blen])
        pad = (-len(new_bin)) % 4
        if pad:
            new_bin.extend(b"\x00" * pad)
        bv["byteOffset"] = len(new_bin)
        bv["byteLength"] = len(data)
        new_bin.extend(data)
        bv_remap[old_idx] = len(new_bvs)
        new_bvs.append(bv)

    for acc in gltf.get("accessors", []):
        if "bufferView" in acc:
            acc["bufferView"] = bv_remap[acc["bufferView"]]
        sparse = acc.get("sparse")
        if sparse:
            if "indices" in sparse and "bufferView" in sparse["indices"]:
                sparse["indices"]["bufferView"] = bv_remap[sparse["indices"]["bufferView"]]
            if "values" in sparse and "bufferView" in sparse["values"]:
                sparse["values"]["bufferView"] = bv_remap[sparse["values"]["bufferView"]]
    for img in gltf.get("images", []):
        if "bufferView" in img:
            img["bufferView"] = bv_remap[img["bufferView"]]

    gltf["bufferViews"] = new_bvs
    if gltf.get("buffers"):
        gltf["buffers"][0]["byteLength"] = len(new_bin)
    return new_bin


def deduplicate_images_and_resize(gltf: dict, bin_chunk: bytearray, skip_names: set[str], label: str):
    imgs = gltf.get("images", [])
    texs = gltf.get("textures", [])
    bvs = gltf.get("bufferViews", [])
    roles = image_roles_map(gltf)
    extra_blobs = {}
    resized_cnt = 0

    for i, img in enumerate(imgs):
        bv_idx = img.get("bufferView")
        if bv_idx is None:
            continue
        iname = img.get("name", "")
        if any(s in iname for s in skip_names):
            continue
        bv = bvs[bv_idx]
        chunk = bytes(bin_chunk[bv.get("byteOffset", 0) : bv.get("byteOffset", 0) + bv["byteLength"]])
        r = roles.get(i, set())
        is_norm = "normal" in r and "baseColor" not in r and "emissive" not in r
        new_chunk, did_resize, info = resize_png_bytes(chunk, is_norm, max_dim=1024)
        if did_resize:
            extra_blobs[bv_idx] = new_chunk
            resized_cnt += 1

    # Deduplicate by actual final bytes
    hash_to_img = {}
    img_remap = {}
    kept_imgs = []
    dup_cnt = 0
    for i, img in enumerate(imgs):
        bv_idx = img.get("bufferView")
        if bv_idx is None:
            img_remap[i] = len(kept_imgs)
            kept_imgs.append(img)
            continue
        if bv_idx in extra_blobs:
            data = extra_blobs[bv_idx]
        else:
            bv = bvs[bv_idx]
            data = bytes(bin_chunk[bv.get("byteOffset", 0) : bv.get("byteOffset", 0) + bv["byteLength"]])
        h = hashlib.sha256(data).hexdigest()
        if h in hash_to_img:
            img_remap[i] = hash_to_img[h]
            dup_cnt += 1
        else:
            new_i = len(kept_imgs)
            hash_to_img[h] = new_i
            img_remap[i] = new_i
            kept_imgs.append(img)

    for tex in texs:
        if "source" in tex and tex["source"] in img_remap:
            tex["source"] = img_remap[tex["source"]]
    gltf["images"] = kept_imgs
    new_bin = repack_glb_buffers(gltf, bin_chunk, extra_blobs)
    print(f"[{label}] resized={resized_cnt} imgs, deduped={dup_cnt} imgs (remaining {len(kept_imgs)} imgs)")
    return new_bin


def prune_d189_phase2_ring():
    path = ASSETS / "D189-Phase2-Ring.glb"
    before_mb = path.stat().st_size / 1048576
    gltf, bin_chunk = load_glb(path)

    # Protected nodes
    exp_ts = (ASSETS / "pdr-phase2-export-count.ts").read_text()
    solid_nodes = set(re.findall(r'"([^"]+)"', exp_ts[exp_ts.find("RING_SOLID_NODES") :]))

    s6_ts = (ASSETS / "pdr-step6-architectural-props.ts").read_text()
    despawn_block = s6_ts[s6_ts.find("DESPAWN_LEGACY_NAMES") : s6_ts.find("HIDE_LEGACY_COLLIDER_SEATS_RE")]
    despawn_p2r = set(re.findall(r"'PDR/([^']+)'", despawn_block))

    bot_re = re.compile(
        r"(?:ORANGERY LIVING BLADES|LIVING PETIOLE AND FIBRE|ORCHID BARK CHIPS|WEATHERED CAMBIUM AND AERIAL ROOT|FALLEN LEAF OCHRE CUTICLE|_FALLEN_LEAVES$|FERN LIVE LEAF|JADE LIVE LEAF|LEAF_DARK|SILL_11_FRONDS_jade|P2R_CLUB_SERVICE_PALMS)"
    )
    s10_re = re.compile(
        r"^(?:P2R_VIP_BATCH_[WEFR]_(?:FRONT|REAR)_(?:HONED GALLERY LIMESTONE|FLUTED GALLERY WALNUT)|P2R_VIP_[WEFR]_(?:PLANTER|PLANT)_[A-Z0-9]+_STONE_(?:LEFT|RIGHT)_RETURN|P2R_PORTAL_[WE]_THRESHOLD|P2R_AFTERIMAGE_THRESHOLD|P2R_SKIRT_[WE]|P2R_INNER_SKIRT)$"
    )
    s9_ts = (ASSETS / "pdr-step9-obsidian-ceiling.ts").read_text()
    s9_ret = set(
        re.findall(
            r"'PDR/([^']+)'",
            s9_ts[s9_ts.find("RETIRED_RING_SOFFIT_NAMES") : s9_ts.find("RETIRED_RING_SOFFIT_NAMES") + 2500],
        )
    )

    nodes = gltf["nodes"]
    pruned_idx = set()
    for i, n in enumerate(nodes):
        if "mesh" not in n or n.get("children"):
            continue
        nm = n.get("name", "")
        if nm in solid_nodes:
            continue
        if "CARVED BASALT" in nm or "COPPER" in nm or nm.startswith("P2R_VIP_BATCH_") and ("COPPER" in nm or "GUN" in nm or "EBONY" in nm or "CARVED BASALT" in nm):
            if nm not in despawn_p2r and not s10_re.match(nm):
                continue
        if nm in despawn_p2r or bot_re.search(nm) or s10_re.match(nm) or nm in s9_ret:
            pruned_idx.add(i)

    # Rebuild nodes preserving scene/parent structure
    old_to_new_node = {}
    kept_nodes = []
    for i, n in enumerate(nodes):
        if i in pruned_idx:
            continue
        old_to_new_node[i] = len(kept_nodes)
        kept_nodes.append(dict(n))

    for n in kept_nodes:
        if "children" in n:
            n["children"] = [old_to_new_node[c] for c in n["children"] if c in old_to_new_node]
            if not n["children"]:
                del n["children"]
    for sc in gltf.get("scenes", []):
        if "nodes" in sc:
            sc["nodes"] = [old_to_new_node[c] for c in sc["nodes"] if c in old_to_new_node]
    for skin in gltf.get("skins", []):
        if "joints" in skin:
            skin["joints"] = [old_to_new_node[j] for j in skin["joints"] if j in old_to_new_node]
        if "skeleton" in skin and skin["skeleton"] in old_to_new_node:
            skin["skeleton"] = old_to_new_node[skin["skeleton"]]
    for anim in gltf.get("animations", []):
        anim["channels"] = [
            {**ch, "target": {**ch["target"], "node": old_to_new_node[ch["target"]["node"]]}}
            for ch in anim.get("channels", [])
            if ch.get("target", {}).get("node") in old_to_new_node
        ]
    gltf["nodes"] = kept_nodes

    # Collect referenced meshes
    used_meshes = {n["mesh"] for n in kept_nodes if "mesh" in n}
    mesh_remap = {}
    kept_meshes = []
    for mi, m in enumerate(gltf.get("meshes", [])):
        if mi in used_meshes:
            mesh_remap[mi] = len(kept_meshes)
            kept_meshes.append(m)
    for n in kept_nodes:
        if "mesh" in n:
            n["mesh"] = mesh_remap[n["mesh"]]
    gltf["meshes"] = kept_meshes

    # Pin TS-referenced materials & textures from meta
    meta = json.loads((ASSETS / "D189-Phase2-Ring.glb.meta.json").read_text())
    all_ts = "\n".join(p.read_text(errors="ignore") for p in ASSETS.glob("*.ts"))
    pinned_mats = set()
    pinned_texs = set()
    for sub in meta.get("subAssets", []):
        if sub["guid"] in all_ts:
            sk = sub.get("sourceKey", "")
            if sk.startswith("material:"):
                pinned_mats.add(sk[len("material:") :])
            elif sk.startswith("texture:"):
                pinned_texs.add(sk[len("texture:") :])

    # Referenced materials (from kept meshes + pinned TS materials)
    used_mats = set()
    for m in kept_meshes:
        for p in m.get("primitives", []):
            if "material" in p:
                used_mats.add(p["material"])
    for mi, mat in enumerate(gltf.get("materials", [])):
        if mat.get("name") in pinned_mats:
            used_mats.add(mi)

    mat_remap = {}
    kept_mats = []
    for mi, mat in enumerate(gltf.get("materials", [])):
        if mi in used_mats:
            mat_remap[mi] = len(kept_mats)
            kept_mats.append(mat)
    for m in kept_meshes:
        for p in m.get("primitives", []):
            if "material" in p:
                p["material"] = mat_remap[p["material"]]
    gltf["materials"] = kept_mats

    # Referenced textures (from kept materials + pinned TS textures)
    used_texs = set()
    for mat in kept_mats:
        for info in [
            mat.get("pbrMetallicRoughness", {}).get("baseColorTexture"),
            mat.get("pbrMetallicRoughness", {}).get("metallicRoughnessTexture"),
            mat.get("normalTexture"),
            mat.get("occlusionTexture"),
            mat.get("emissiveTexture"),
        ]:
            if info and "index" in info:
                used_texs.add(info["index"])
    for ti, tex in enumerate(gltf.get("textures", [])):
        img_i = tex.get("source")
        iname = gltf["images"][img_i].get("name", "") if img_i is not None and img_i < len(gltf.get("images", [])) else ""
        if tex.get("name") in pinned_texs or iname in pinned_texs:
            used_texs.add(ti)

    tex_remap = {}
    kept_texs = []
    for ti, tex in enumerate(gltf.get("textures", [])):
        if ti in used_texs:
            tex_remap[ti] = len(kept_texs)
            kept_texs.append(tex)
    for mat in kept_mats:
        for info in [
            mat.get("pbrMetallicRoughness", {}).get("baseColorTexture"),
            mat.get("pbrMetallicRoughness", {}).get("metallicRoughnessTexture"),
            mat.get("normalTexture"),
            mat.get("occlusionTexture"),
            mat.get("emissiveTexture"),
        ]:
            if info and "index" in info:
                info["index"] = tex_remap[info["index"]]
    gltf["textures"] = kept_texs

    # Garbage-collect unreferenced images
    used_imgs = {t["source"] for t in kept_texs if "source" in t}
    img_remap = {}
    kept_imgs = []
    for ii, img in enumerate(gltf.get("images", [])):
        if ii in used_imgs:
            img_remap[ii] = len(kept_imgs)
            kept_imgs.append(img)
    for t in kept_texs:
        if "source" in t:
            t["source"] = img_remap[t["source"]]
    gltf["images"] = kept_imgs

    # Garbage-collect unreferenced accessors
    used_accs = set()
    for m in kept_meshes:
        for p in m.get("primitives", []):
            if "indices" in p:
                used_accs.add(p["indices"])
            for ai in p.get("attributes", {}).values():
                used_accs.add(ai)
            for tgt in p.get("targets", []):
                for ai in tgt.values():
                    used_accs.add(ai)
    for skin in gltf.get("skins", []):
        if "inverseBindMatrices" in skin:
            used_accs.add(skin["inverseBindMatrices"])
    for anim in gltf.get("animations", []):
        for samp in anim.get("samplers", []):
            if "input" in samp:
                used_accs.add(samp["input"])
            if "output" in samp:
                used_accs.add(samp["output"])

    acc_remap = {}
    kept_accs = []
    for ai, acc in enumerate(gltf.get("accessors", [])):
        if ai in used_accs:
            acc_remap[ai] = len(kept_accs)
            kept_accs.append(acc)
    for m in kept_meshes:
        for p in m.get("primitives", []):
            if "indices" in p:
                p["indices"] = acc_remap[p["indices"]]
            for k in list(p.get("attributes", {}).keys()):
                p["attributes"][k] = acc_remap[p["attributes"][k]]
            for tgt in p.get("targets", []):
                for k in list(tgt.keys()):
                    tgt[k] = acc_remap[tgt[k]]
    for skin in gltf.get("skins", []):
        if "inverseBindMatrices" in skin:
            skin["inverseBindMatrices"] = acc_remap[skin["inverseBindMatrices"]]
    for anim in gltf.get("animations", []):
        for samp in anim.get("samplers", []):
            if "input" in samp:
                samp["input"] = acc_remap[samp["input"]]
            if "output" in samp:
                samp["output"] = acc_remap[samp["output"]]
    gltf["accessors"] = kept_accs

    new_mesh_node_count = sum(1 for n in kept_nodes if "mesh" in n)
    print(
        f"[D189-Phase2-Ring] pruned {len(pruned_idx)} dead nodes -> meshNodes={new_mesh_node_count}, "
        f"meshes={len(kept_meshes)}, mats={len(kept_mats)}, texs={len(kept_texs)}, imgs={len(kept_imgs)}"
    )

    # Deduplicate + resize >1K auxiliary images (keep carved basalt relief albedo crisp)
    new_bin = deduplicate_images_and_resize(
        gltf, bin_chunk, skip_names={"HH carved basalt"}, label="D189-Phase2-Ring"
    )
    save_glb(path, gltf, new_bin)
    after_mb = path.stat().st_size / 1048576
    print(f"[D189-Phase2-Ring] {before_mb:.1f} MB -> {after_mb:.1f} MB")

    # Update RING_MESH_COUNT in pdr-phase2-export-count.ts
    ec_path = ASSETS / "pdr-phase2-export-count.ts"
    ec_txt = ec_path.read_text()
    new_ec = re.sub(r"export const RING_MESH_COUNT = \d+;", f"export const RING_MESH_COUNT = {new_mesh_node_count};", ec_txt)
    assert new_ec != ec_txt or str(new_mesh_node_count) in ec_txt
    ec_path.write_text(new_ec)
    print(f"[pdr-phase2-export-count.ts] RING_MESH_COUNT = {new_mesh_node_count}")


def slim_simple_glb(filename: str, skip_names: set[str]):
    path = ASSETS / filename
    before_mb = path.stat().st_size / 1048576
    gltf, bin_chunk = load_glb(path)
    new_bin = deduplicate_images_and_resize(gltf, bin_chunk, skip_names=skip_names, label=filename)
    save_glb(path, gltf, new_bin)
    after_mb = path.stat().st_size / 1048576
    print(f"[{filename}] {before_mb:.1f} MB -> {after_mb:.1f} MB")


def update_uastc_metas():
    for fn in UASTC_METAS:
        p = ASSETS / fn
        data = json.loads(p.read_text())
        imp = data.setdefault("importSettings", {})
        imp["compressionMode"] = "uastc"
        imp["mipmap"] = True
        p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"Updated UASTC + mipmap:true on {len(UASTC_METAS)} .meta.json files.")


if __name__ == "__main__":
    update_uastc_metas()
    prune_d189_phase2_ring()
    slim_simple_glb("Club_Upper_WB015_bcf6514f.glb", skip_names={"BIG_POSTER_ATLAS"})
    slim_simple_glb("PDR-D180-Installed-Finishes.glb", skip_names=set())
    slim_simple_glb("PDR_Carpets_D113.glb", skip_names=set())
