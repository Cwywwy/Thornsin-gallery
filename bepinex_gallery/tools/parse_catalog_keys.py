#!/usr/bin/env python3
# parse_catalog_keys.py - decode Addressables catalog key table (m_KeyDataString) empirically
import base64
import json
import struct
import sys

catalog_path = r"D:\111\game\ThornSin\ThornSin_Data\StreamingAssets\aa\catalog.json"
data = json.load(open(catalog_path, encoding="utf-8"))
kb = base64.b64decode(data["m_KeyDataString"])
eb = base64.b64decode(data["m_EntryDataString"])
print("keys bytes:", len(kb), "entries bytes:", len(eb))
print("keys head:", kb[:80].hex())
print("entries head:", eb[:80].hex())

def try_parse(buf):
    n = struct.unpack_from("<i", buf, 0)[0]
    pos = 4
    out = []
    try:
        for _ in range(n):
            ln = struct.unpack_from("<i", buf, pos)[0]
            pos += 4
            if ln < 0 or pos + ln > len(buf):
                raise ValueError(f"len {ln} out of bounds at {pos}")
            out.append(buf[pos:pos + ln].decode("utf-8"))
            pos += ln
        return out, pos
    except Exception as e:
        return None, str(e)

keys, res = try_parse(kb)
if keys is None:
    print("count-prefixed len-prefixed parse failed:", res)
    # variant: no count prefix, read until end
    pos = 0
    out = []
    ok = True
    while pos + 4 <= len(kb):
        ln = struct.unpack_from("<i", kb, pos)[0]
        pos += 4
        if ln < 0 or pos + ln > len(kb):
            ok = False
            break
        out.append(kb[pos:pos + ln].decode("utf-8", "replace"))
        pos += ln
    print("no-count variant ok:", ok, "n=", len(out), "pos=", pos, "total=", len(kb))
    keys = out
else:
    print("parsed keys:", len(keys), "consumed", res, "of", len(kb))

if keys:
    print("--- first 8 keys ---")
    for k in keys[:8]:
        print(repr(k))
    hits = [k for k in keys if "SkeletonData" in k or "Breastfeeding" in k]
    print("--- hits:", len(hits), "---")
    for k in hits[:12]:
        print(repr(k))
