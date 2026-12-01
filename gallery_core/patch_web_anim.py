import io

p = r"D:\111\game\ThornSin\ThornSinGallery\web_gallery\gallery.js"
s = io.open(p, encoding="utf-8").read()

if "pickDefaultAnim" not in s:
    anchor = "async function openItem(it) {"
    assert anchor in s
    helper = (
        "function pickDefaultAnim(anims) {\n"
        "  const prefer = [\"idle\", \"idle_birth\", \"normal_idle\", \"mix_normal\", \"run\", \"1\", \"aa\"];\n"
        "  const list = anims || [];\n"
        "  for (const p of prefer) {\n"
        "    if (list.indexOf(p) >= 0) return p;\n"
        "  }\n"
        "  return list.length ? list[0] : undefined;\n"
        "}\n\n"
    )
    s = s.replace(anchor, helper + anchor, 1)

old = '        skin: combo ? "gallery.combo" : undefined,'
new = (
    '        skin: combo ? "gallery.combo" : undefined,\n'
    '        animation: pickDefaultAnim(it.spine.animations),'
)
if "pickDefaultAnim(it.spine.animations)" not in s:
    assert old in s
    s = s.replace(old, new, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("default animation wired")
