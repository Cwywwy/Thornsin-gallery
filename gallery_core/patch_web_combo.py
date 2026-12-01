import io
import os

p = r"D:\111\game\ThornSin\ThornSinGallery\web_gallery\gallery.js"
s = io.open(p, encoding="utf-8").read()

old_fn = "function openItem(it) {"
if "async function openItem(it) {" not in s:
    assert old_fn in s
    s = s.replace(old_fn, "async function openItem(it) {", 1)

old = (
    "      state.player = new spine.SpinePlayer(host, {\n"
    "        skeleton: it.spine.json,"
)
new = (
    "      const combo = it.spine.combo ? it.spine.combo : null;\n"
    "      state.player = new spine.SpinePlayer(host, {\n"
    "        skeleton: combo ? combo : it.spine.json,\n"
    '        skin: combo ? "gallery.combo" : undefined,'
)
if "gallery.combo" not in s:
    assert old in s, "spine player block not found"
    s = s.replace(old, new, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("gallery.js combo wired")
