import io
p = r"D:\111\game\ThornSin\ThornSinGallery\web_gallery\styles.css"
s = io.open(p, encoding="utf-8").read()
old = """.viewer-body-row { display: flex; flex: 1; min-height: 0; gap: 10px; padding: 10px; }
#spine-host { flex: 1 1 auto; width: auto; height: auto; min-height: 0; border-radius: 6px; overflow: hidden; }
#skin-panel { flex: 0 0 300px; display: flex; flex-direction: column; gap: 6px; overflow-y: auto;
  background: #121019; border: 1px solid #2a2538; border-radius: 8px; padding: 10px; }"""
new = """.viewer-body-row { position: relative; flex: 1; min-height: 0; padding: 10px; }
#spine-host { position: absolute; left: 10px; top: 10px; right: 10px; bottom: 10px; border-radius: 6px; overflow: hidden; }
#skin-panel { position: absolute; right: 18px; top: 18px; width: 300px; max-height: calc(100% - 36px);
  display: flex; flex-direction: column; gap: 6px; overflow-y: auto; opacity: .96;
  background: #121019; border: 1px solid #2a2538; border-radius: 8px; padding: 10px; z-index: 5; }"""
assert old in s
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("panel overlaid")
