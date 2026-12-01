import io
p = r"D:\111\game\ThornSin\ThornSinGallery\web_gallery\gallery.js"
s = io.open(p, encoding="utf-8").read()
s = s.replace("      success: (player) => {\n        try { if (meta) applyComboSkin(player, meta, state.picks); }",
              "      success: (player) => {\n        window.__p = player;\n        try { if (meta) applyComboSkin(player, meta, state.picks); }", 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("player exposed")
