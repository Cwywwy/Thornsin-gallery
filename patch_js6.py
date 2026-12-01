import io
p = r"D:\111\game\ThornSin\ThornSinGallery\web_gallery\gallery.js"
s = io.open(p, encoding="utf-8").read()

# 1) 查看器先回到校验过的组合皮肤文件
old = """    if (meta) {
      const picks = meta.categories
        .filter((c) => state.picks && state.picks[c.name])
        .map((c) => c.name + ":" + state.picks[c.name])
        .join(",");
      const q = `/api/combo?id=${encodeURIComponent(it.id)}&p=${encodeURIComponent(picks)}`;
      const merged = await fetch(q).then((r) => r.json());
      if (merged && merged.url) skelUrl = merged.url;
    }"""
new = """    if (meta) {
      const picks = meta.categories
        .filter((c) => state.picks && state.picks[c.name])
        .map((c) => c.name + ":" + state.picks[c.name])
        .join(",");
      const q = `/api/combo?id=${encodeURIComponent(it.id)}&p=${encodeURIComponent(picks)}`;
      const merged = await fetch(q).then((r) => r.json());
      if (merged && merged.url) skelUrl = it.spine.combo || merged.url;
    }"""
assert old in s
s = s.replace(old, new, 1)

# 2) 类别下拉暂置只读，等切换修好再开
old2 = """    const sel = document.createElement("select");"""
new2 = """    const sel = document.createElement("select");
    sel.disabled = true;
    sel.title = "分类切换待修复（当前显示合成后的默认搭配）";"""
assert old2 in s
s = s.replace(old2, new2, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("viewer fallback + readonly selects")
