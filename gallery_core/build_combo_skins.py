# build_combo_skins.py - 为网页画廊生成"组合皮肤"副本（分层皮肤合并为单个 skin）
# 输入：web_gallery/data/spine/<gid>/skeleton.json（spine 4.2）
# 输出：同目录 skeleton.combo.json（新增 skin "gallery.combo"）、skins.json（分类->可选值）
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPINE_DIR = os.path.join(ROOT, "web_gallery", "data", "spine")

COMBO = "gallery.combo"


def load(path):
    with io.open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def dump(path, obj):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))


def main() -> int:
    if not os.path.isdir(SPINE_DIR):
        print("spine dir missing:", SPINE_DIR)
        return 1
    made = 0
    skipped = 0
    for gid in sorted(os.listdir(SPINE_DIR)):
        gdir = os.path.join(SPINE_DIR, gid)
        if not os.path.isdir(gdir):
            continue
        sk = os.path.join(gdir, "skeleton.json")
        if not os.path.exists(sk):
            continue
        try:
            data = load(sk)
        except Exception as exc:
            print("skip", gid, "json error", exc)
            skipped += 1
            continue
        skins = data.get("skins") or []
        if isinstance(skins, dict):
            skins = [{"name": k, "attachments": v} for k, v in skins.items()]
        names = [s.get("name") for s in skins if isinstance(s, dict) and s.get("name")]
        by_name = {s.get("name"): s for s in skins if isinstance(s, dict) and s.get("name")}

        cats = {}
        for n in names:
            if "/" not in n:
                continue
            cat = n.split("/", 1)[0]
            cats.setdefault(cat, []).append(n)

        picks = {}
        for cat, opts in cats.items():
            pick = None
            for want in ("origin", "nude"):
                if cat + "/" + want in opts:
                    pick = cat + "/" + want
                    break
            picks[cat] = pick or opts[0]

        base_names = ["default"]
        if "_fullskin/_origin" in by_name:
            base_names.append("_fullskin/_origin")
        elif "skin-base" in by_name:
            base_names.append("skin-base")

        merged = {}
        order = []
        for n in base_names + [picks[c] for c in cats]:
            if n in by_name and n not in order:
                order.append(n)
        for n in order:
            att = by_name[n].get("attachments") or {}
            for slot, entries in att.items():
                if not isinstance(entries, dict):
                    continue
                merged.setdefault(slot, {}).update(entries)

        if not merged:
            skipped += 1
            continue

        combo_skin = {"name": COMBO, "attachments": merged}
        out = dict(data)
        out_skins = [s for s in skins if s.get("name") != COMBO]
        out_skins.append(combo_skin)
        out["skins"] = out_skins
        dump(os.path.join(gdir, "skeleton.combo.json"), out)
        meta = {
            "combo": COMBO,
            "base": base_names,
            "categories": [
                {"name": c, "pick": picks[c], "options": sorted(cats[c])} for c in sorted(cats)
            ],
        }
        dump(os.path.join(gdir, "skins.json"), meta)
        made += 1

    print("combo skins written:", made, "skipped:", skipped)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
