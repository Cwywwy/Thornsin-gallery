#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# File: extract_bundle.py
# Author: dsh-agent
# Purpose: 解包 Addressables bundle，导出贴图/精灵/文本资产与类型树清单（extract_tool 模块）
# Module: extract_tool
# Revision History:
#   2026-12-01: 初版，支持 Texture2D/Sprite/TextAsset 导出 + 全量类型树转储 + manifest 清单

import sys
import json
import os
import re
import hashlib
from pathlib import Path
import UnityPy


SAFE_RE = re.compile(r'[\\/:*?"<>|\x00-\x1f]')


def safe_name(name: str, max_len: int = 180) -> str:
    name = SAFE_RE.sub("_", name or "unnamed").strip(" .")
    return name[:max_len] or "unnamed"


def main():
    bundle_path = Path(sys.argv[1])
    out_root = Path(sys.argv[2]) / bundle_path.stem
    img_dir = out_root / "_images"
    txt_dir = out_root / "_textassets"
    tree_dir = out_root / "_typetree"
    for d in (img_dir, txt_dir, tree_dir):
        d.mkdir(parents=True, exist_ok=True)

    env = UnityPy.load(str(bundle_path))
    container = getattr(env, "container", None) or {}
    path_by_pid = {}
    for asset_path, info in container.items():
        try:
            pid = int(info.path_id)
        except Exception:
            try:
                pid = int(getattr(info, "asset", None) or info)
            except Exception:
                pid = None
        if pid is not None:
            path_by_pid.setdefault(pid, []).append(str(asset_path))

    manifest = []
    errors = []
    used_names = {}
    for obj in env.objects:
        tname = obj.type.name
        pid = obj.path_id
        entry = {
            "type": tname,
            "path_id": pid,
            "container_paths": path_by_pid.get(pid, []),
        }
        try:
            data = obj.read()
        except Exception as e:
            errors.append({"type": tname, "path_id": pid, "error": f"read: {e}"})
            manifest.append(entry)
            continue
        name = getattr(data, "m_Name", None) or getattr(data, "name", None)
        entry["name"] = name

        out_file = None
        if tname in ("Texture2D", "Sprite"):
            try:
                img = data.image
                if img is not None:
                    base = safe_name(name or f"{tname}_{pid}")
                    if base in used_names:
                        used_names[base] += 1
                        base = f"{base}_{used_names[base]}"
                    else:
                        used_names[base] = 0
                    out_file = img_dir / f"{base}.png"
                    img.save(out_file)
                    entry["out_file"] = str(out_file.relative_to(out_root))
                    entry["width"], entry["height"] = img.size
            except Exception as e:
                errors.append({"type": tname, "path_id": pid, "name": name, "error": f"image: {e}"})
        elif tname == "TextAsset":
            try:
                raw = data.m_Script
                if isinstance(raw, str):
                    raw = raw.encode("utf-8")
                raw = bytes(raw)
                base = safe_name(name or f"TextAsset_{pid}")
                if raw.lstrip().startswith(b"{") or b'"skeleton"' in raw[:512]:
                    ext = ".json"
                elif b"size:" in raw[:1024] or b"format:" in raw[:1024]:
                    ext = ".atlas"
                else:
                    ext = ".txt"
                if base in used_names:
                    used_names[base] += 1
                    base = f"{base}_{used_names[base]}"
                else:
                    used_names[base] = 0
                out_file = txt_dir / f"{base}{ext}"
                out_file.write_bytes(raw)
                entry["out_file"] = str(out_file.relative_to(out_root))
                entry["size"] = len(raw)
            except Exception as e:
                errors.append({"type": tname, "path_id": pid, "name": name, "error": f"textasset: {e}"})
        elif tname == "MonoBehaviour":
            try:
                tree = obj.read_typetree()
                fname = safe_name(f"{tname}_{name or 'unnamed'}_{pid}")
                out_file = tree_dir / f"{fname}.json"
                out_file.write_text(json.dumps(tree, ensure_ascii=False, indent=1), encoding="utf-8")
                entry["typetree_file"] = str(out_file.relative_to(out_root))
            except Exception as e:
                errors.append({"type": tname, "path_id": pid, "name": name, "error": f"typetree: {e}"})

        manifest.append(entry)

    manifest_path = out_root / "manifest.json"
    manifest_path.write_text(json.dumps(
        {"bundle": str(bundle_path), "manifest": manifest, "errors": errors},
        ensure_ascii=False, indent=1,
    ), encoding="utf-8")
    print(json.dumps({
        "bundle": str(bundle_path),
        "out": str(out_root),
        "objects": len(manifest),
        "errors": len(errors),
        "manifest": str(manifest_path),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
