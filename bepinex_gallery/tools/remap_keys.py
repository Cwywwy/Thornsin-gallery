#!/usr/bin/env python3
# remap_keys.py - map internal asset paths (bundle container paths) to real Addressables address keys
import json
import re

base = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery"
cs_path = base + r"\GalleryData.cs"
catalog = json.load(open(base + r"\tools\catalog_keys.json", encoding="utf-8"))

src = open(cs_path, encoding="utf-8").read()

def grab_array(name):
    m = re.search(name + r'\s*=\s*new string\[\]\s*\{(.*?)\};', src, re.S)
    if not m:
        raise SystemExit("array not found: " + name)
    return re.findall(r'"([^"]*)"', m.group(1))

keys = grab_array("KEYS")
names = grab_array("NAMES")
cats = grab_array("CATEGORIES")
print("current keys:", len(keys), "names:", len(names), "cats:", len(cats))

def segs(s):
    return [x for x in re.split(r"[/\\]", s) if x]

used = {}
out = []
miss = []
for k in keys:
    sg = segs(k)
    stem = sg[-1]
    cands = [c for c in catalog if c.endswith("/" + stem) or c == stem]
    if not cands:
        miss.append((k, "no candidate"))
        out.append(k)
        continue
    def score(c):
        cg = segs(c)
        common = 0
        for a, b in zip(reversed(sg[:-1]), reversed(cg[:-1])):
            if a == b:
                common += 1
            else:
                break
        return (common, -abs(len(cg) - len(sg)))
    cands.sort(key=score, reverse=True)
    best = cands[0]
    if len(cands) > 1:
        print("MULTI", k, "->", best, "| others:", len(cands) - 1)
    used[best] = used.get(best, 0) + 1
    out.append(best)

for m in miss:
    print("MISS", m)
print("mapped:", sum(1 for a, b in zip(keys, out) if a != b), "changed")

def arr(name, vals):
    body = ",\n        ".join('"' + v + '"' for v in vals)
    return "        public static readonly string[] " + name + " = new string[]\n        {\n        " + body + "\n        };"

hdr = "// GalleryData.cs | GENERATED - do not edit by hand. Regenerate with tools/remap_keys.py\n"
hdr += "// 76 spine groups: Addressables address keys + display names + categories.\n"
body = "using System;\n\nnamespace ThornSinGallery\n{\n    public static class GalleryData\n    {\n"
body += "        public static readonly int Count = " + str(len(out)) + ";\n"
body += arr("KEYS", out) + "\n\n"
body += arr("NAMES", names) + "\n\n"
body += arr("CATEGORIES", cats) + "\n"
body += "    }\n}\n"
open(cs_path, "w", encoding="utf-8").write(hdr + body)
print("written", cs_path)
print("sample:", out[:3])
