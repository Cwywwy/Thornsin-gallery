import io
p = r"D:\111\game\ThornSin\ThornSinGallery\web_gallery\gallery.js"
s = io.open(p, encoding="utf-8").read()
s = s.replace("      if (merged && merged.url) skelUrl = it.spine.combo || merged.url;",
              "      if (merged && merged.url) skelUrl = merged.url;", 1)
s = s.replace('    sel.disabled = true;\n    sel.title = "分类切换待修复（当前显示合成后的默认搭配）";\n', "", 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("use merged url + enable selects")
