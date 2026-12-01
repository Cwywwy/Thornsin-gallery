import io, re
p = r"D:\111\game\ThornSin\ThornSinGallery\web_gallery\gallery.js"
s = io.open(p, encoding="utf-8").read()
s = s.replace("  buildSidePanel(it, panel);", "  buildSidePanel(it, panel, meta);", 1)
s = s.replace('function buildSidePanel(it, panel) {\n  panel.innerHTML = "";\n  const meta = it.spine.skins_meta;',
              'function buildSidePanel(it, panel, meta) {\n  panel.innerHTML = "";', 1)
s = s.replace("    name.textContent = cat;", "    name.textContent = cat.name;", 1)
s = s.replace("    for (const opt of meta.options[cat] || []) {", "    for (const opt of cat.options || []) {", 1)
s = s.replace("      if (state.picks && state.picks[cat] === opt) o.selected = true;",
              "      if (state.picks && state.picks[cat.name] === opt) o.selected = true;", 1)
s = s.replace("      state.picks[cat] = sel.value;", "      state.picks[cat.name] = sel.value;", 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("panel wired")
