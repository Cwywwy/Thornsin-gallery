# patch_index_combo.py - 给 web_gallery/data/index.json 的 spine 项补 combo 皮肤信息
# 依赖：gallery_core/build_combo_skins.py 已生成 skeleton.combo.json / skins.json
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "web_gallery", "data")
INDEX = os.path.join(DATA, "index.json")


def rel_to_local(url):
    """把 index.json 里的 URL（相对 web_gallery/）转成本地路径。"""
    if url.startswith("data/"):
        return os.path.join(DATA, url[len("data/"):])
    return os.path.join(os.path.dirname(DATA), url)


def rel_url(local_path):
    """本地路径 -> index.json 使用的 URL 形式。"""
    rel = os.path.relpath(local_path, os.path.dirname(DATA))
    return rel.replace(os.sep, "/")


def main() -> int:
    with io.open(INDEX, encoding="utf-8") as f:
        idx = json.load(f)
    hit = 0
    for it in idx.get("items") or []:
        if it.get("kind") != "spine":
            continue
        js = it.get("spine") or {}
        skel = js.get("json")
        if not skel:
            continue
        sdir = os.path.dirname(rel_to_local(skel))
        combo = os.path.join(sdir, "skeleton.combo.json")
        meta = os.path.join(sdir, "skins.json")
        if os.path.exists(combo):
            js["combo"] = rel_url(combo)
            hit += 1
        if os.path.exists(meta):
            js["skins_meta"] = rel_url(meta)
    with io.open(INDEX, "w", encoding="utf-8", newline="\n") as f:
        json.dump(idx, f, ensure_ascii=False)
    print("index patched, combo items:", hit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
