#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# File: build_index.py
# Author: dsh-agent
# Purpose: 把解包产物组织成网页画廊数据（gallery_core 模块：分类、Spine 配对、缩略图、index.json）
# Module: gallery_core
# Revision History:
#   2026-12-01: 初版，Spine 骨架/图集/页面配对、静态图分组、缩略图生成、index.json 输出

import json
import re
import shutil
import sys
from pathlib import Path
from collections import defaultdict

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
EXTRACT = ROOT / "extract_tool" / "output"
DATA = ROOT / "web_gallery" / "data"

BUNDLES = [
    ("cg_assets_all", "CG 动画（HCG）", "回忆 CG 图集", "CG 其他图片"),
    ("characterres_assets_player", "玩家 ACT 动画", None, None),
    ("characterres_assets_enemy", "敌人 ACT 动画", None, None),
]

CATEGORY_LABELS = {
    "spine_cg": "CG 动画（HCG）",
    "stills_cg": "回忆 CG 图集",
    "stills_other": "CG 其他图片",
    "spine_player": "玩家 ACT 动画",
    "spine_enemy": "敌人 ACT 动画",
}

PAGE_RE = re.compile(r"^(?P<name>[^:\n]+\.(?:png|PNG|jpg|JPG))\s*$")
SIZE_RE = re.compile(r"^size:\s*(\d+)\s*,\s*(\d+)")
FRAME_RE = re.compile(r"^(RememberCG\d+)(?:_\d+)?$")


def load_manifest(bundle: str):
    p = EXTRACT / bundle / "manifest.json"
    return json.loads(p.read_text(encoding="utf-8"))


def parse_atlas_pages(atlas_path: Path):
    """解析 Spine atlas 文本，返回页面名列表（按出现顺序）。"""
    text = atlas_path.read_text(encoding="utf-8", errors="replace")
    pages = []
    # 页面名出现在 size: 行之前
    pending = None
    for line in text.splitlines():
        line = line.strip()
        if SIZE_RE.match(line):
            if pending and pending not in pages:
                pages.append(pending)
            pending = None
        else:
            m = PAGE_RE.match(line)
            if m:
                pending = m.group("name")
    if pending and pending not in pages:
        pages.append(pending)
    return pages


def main():
    if DATA.exists():
        shutil.rmtree(DATA)
    (DATA / "spine").mkdir(parents=True)
    (DATA / "stills").mkdir(parents=True)
    (DATA / "thumbs").mkdir(parents=True)

    images = {}          # (bundle, manifest_name, out_file_rel) -> abs path
    skeletons = {}       # (bundle, group_key) -> {"name", "path"}
    atlases = {}         # (bundle, group_key) -> {"name", "path"}
    still_candidates = defaultdict(list)

    for bundle, *_ in BUNDLES:
        m = load_manifest(bundle)
        root = EXTRACT / bundle
        for entry in m["manifest"]:
            t = entry.get("type")
            name = entry.get("name") or ""
            of = entry.get("out_file")
            if not of:
                continue
            if t == "TextAsset":
                if of.endswith(".json"):
                    key = name[:-len(".atlas")] if name.endswith(".atlas") else name
                    skeletons[(bundle, key)] = {"name": name, "path": root / of}
                elif of.endswith(".atlas"):
                    key = name[:-len(".atlas")] if name.endswith(".atlas") else name
                    atlases[(bundle, key)] = {"name": name, "path": root / of}
            elif t in ("Texture2D", "Sprite"):
                p = root / of
                images[(bundle, of)] = {"name": name, "path": p, "type": t,
                                        "width": entry.get("width"), "height": entry.get("height")}

    items = []
    used_images = set()
    group_seq = 0

    # ---------- Spine 分组 ----------
    all_keys = sorted(set(list(skeletons.keys()) + list(atlases.keys())))
    for (bundle, key) in all_keys:
        sk = skeletons.get((bundle, key))
        at = atlases.get((bundle, key))
        if not (sk and at):
            continue
        group_seq += 1
        gid = f"sp_{key}_{group_seq}"
        gdir = DATA / "spine" / gid
        gdir.mkdir()
        rel = f"data/spine/{gid}"
        shutil.copy2(sk["path"], gdir / "skeleton.json")
        shutil.copy2(at["path"], gdir / "skeleton.atlas")
        pages = parse_atlas_pages(gdir / "skeleton.atlas")
        page_files = []
        for pg in pages:
            pg_key = Path(pg).stem
            match = None
            for (b2, of), img in images.items():
                if b2 != bundle or (bundle, of) in used_images:
                    continue
                if img["name"] == pg_key or Path(of).stem == pg_key or img["name"] == pg:
                    match = (b2, of)
                    break
            if match:
                img = images[match]
                dest = gdir / pg  # 保持 atlas 原文文件名
                shutil.copy2(img["path"], dest)
                page_files.append(f"{rel}/{pg}")
                used_images.add(match)
            else:
                page_files.append(None)
        if not any(page_files):
            continue  # 没有页面图，播放不了，跳过该组
        # 读取动画名列表
        anims = []
        try:
            sk_json = json.loads((gdir / "skeleton.json").read_text(encoding="utf-8"))
            anims = list((sk_json.get("animations") or {}).keys())
        except Exception:
            pass
        cat = "spine_cg" if bundle == "cg_assets_all" else (
            "spine_player" if bundle == "characterres_assets_player" else "spine_enemy")
        thumb_src = page_files[0]
        items.append({
            "id": gid, "kind": "spine", "category": cat, "title": key,
            "bundle": bundle, "source_name": key,
            "spine": {"json": f"{rel}/skeleton.json", "atlas": f"{rel}/skeleton.atlas",
                      "pages": page_files, "animations": anims},
            "thumb_src": thumb_src, "images": [thumb_src],
        })

    # ---------- 静态图 ----------
    for bundle, spine_cat, stills_cat, other_cat in BUNDLES:
        if stills_cat is None:
            continue
        remain = [(of, img) for (b2, of), img in images.items()
                  if b2 == bundle and (bundle, of) not in used_images]
        stills = [(of, img) for of, img in remain if img["type"] == "Sprite"]
        # 无精灵时用贴图兜底
        sprite_stems = {Path(of).stem for of, _ in stills}
        for of, img in remain:
            if img["type"] == "Texture2D" and Path(of).stem not in sprite_stems:
                stills.append((of, img))
        frame_groups = defaultdict(list)
        singles = []
        for of, img in stills:
            stem = Path(of).stem
            m = FRAME_RE.match(stem)
            if m:
                frame_groups[m.group(1)].append((of, img))
            else:
                singles.append((of, img))
        for scene, lst in sorted(frame_groups.items()):
            lst.sort(key=lambda t: t[0])
            gid = f"fr_{scene}"
            gdir = DATA / "stills"
            files = []
            for i, (of, img) in enumerate(lst):
                dest = gdir / f"{scene}_{i:02d}.png"
                shutil.copy2(img["path"], dest)
                files.append(f"data/stills/{dest.name}")
            items.append({
                "id": gid, "kind": "frames", "category": "stills_cg", "title": scene,
                "bundle": bundle, "source_name": scene,
                "images": files, "thumb_src": files[0],
            })
        for of, img in sorted(singles):
            gid = f"im_{Path(of).stem}"
            dest = DATA / "stills" / f"{Path(of).stem}.png"
            shutil.copy2(img["path"], dest)
            items.append({
                "id": gid, "kind": "image", "category": "stills_other", "title": Path(of).stem,
                "bundle": bundle, "source_name": Path(of).stem,
                "images": [f"data/stills/{dest.name}"], "thumb_src": f"data/stills/{dest.name}",
            })

    # ---------- 缩略图 ----------
    for it in items:
        src = DATA.parent / it["thumb_src"]
        if not src.exists():
            continue
        tid = it["id"] + ".png"
        tpath = DATA / "thumbs" / tid
        with Image.open(src) as im:
            im = im.convert("RGBA")
            im.thumbnail((480, 480))
            im.save(tpath, "PNG", optimize=True)
        it["thumb"] = f"data/thumbs/{tid}"

    # ---------- 统计与输出 ----------
    cats = [{"id": k, "label": v} for k, v in CATEGORY_LABELS.items()]
    index = {
        "generated": "2026-12-01",
        "categories": cats,
        "items": items,
        "stats": {
            "total": len(items),
            "spine": sum(1 for i in items if i["kind"] == "spine"),
            "frames": sum(1 for i in items if i["kind"] == "frames"),
            "images": sum(1 for i in items if i["kind"] == "image"),
        },
    }
    (DATA / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(index["stats"], ensure_ascii=False))
    for it in items:
        if it["kind"] == "spine":
            print(f"  spine {it['category']}: {it['title']} anims={len(it['spine']['animations'])} pages={len(it['spine']['pages'])}")
        else:
            print(f"  {it['kind']} {it['category']}: {it['title']} n={len(it['images'])}")


if __name__ == "__main__":
    main()
