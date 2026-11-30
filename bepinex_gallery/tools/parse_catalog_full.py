#!/usr/bin/env python3
# parse_catalog_full.py - robust parse of Addressables catalog m_KeyDataString
import base64
import json
import struct

catalog_path = r"D:\111\game\ThornSin\ThornSin_Data\StreamingAssets\aa\catalog.json"
data = json.load(open(catalog_path, encoding="utf-8"))
kb = base64.b64decode(data["m_KeyDataString"])

def try_layout(buf, tag):
    n = struct.unpack_from("<i", buf, 0)[0]
    pos = 4
    out = []
    try:
        for _ in range(n):
            if tag:
                pos += 1  # skip tag byte
            ln = struct.unpack_from("<i", buf, pos)[0]
            pos += 4
            if ln < 0 or ln > 400 or pos + ln > len(buf):
                return None, "bad len %d at %d" % (ln, pos)
            out.append(buf[pos:pos + ln].decode("utf-8", "replace"))
            pos += ln
        return out, pos
    except Exception as e:
        return None, str(e)

for tag in (False, True):
    out, info = try_layout(kb, tag)
    status = "OK" if out is not None else "FAIL"
    print("tag=%s -> %s n=%s consumed=%s total=%s (%s)" % (tag, status, len(out) if out else "-", info, len(kb), "match" if out and info == len(kb) else "MISMATCH"))
    if out:
        print("  first3:", out[:3])
        hits = [k for k in out if k.endswith("_SkeletonData.asset")]
        print("  SkeletonData keys:", len(hits))
        for h in hits[:6]:
            print("   ", h)
        json.dump(out, open(r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\tools\catalog_keys.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("  saved catalog_keys.json")
        break
