import io
p = r"D:\111\game\ThornSin\ThornSinGallery\web_gallery\gallery.js"
s = io.open(p, encoding="utf-8").read()
old = """      const q = `/api/combo?id=${encodeURIComponent(it.id)}&p=${encodeURIComponent(picks)}`;
      const merged = await fetch(q).then((r) => r.json());
      if (merged && !merged.error) {
        blobUrl = URL.createObjectURL(new Blob([JSON.stringify(merged)], { type: "application/json" }));
        skelUrl = blobUrl;
      }"""
new = """      const q = `/api/combo?id=${encodeURIComponent(it.id)}&p=${encodeURIComponent(picks)}`;
      const merged = await fetch(q).then((r) => r.json());
      if (merged && merged.url) skelUrl = merged.url;"""
assert old in s
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("viewer uses combo url")
