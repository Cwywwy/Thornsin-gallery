import io
p = r"D:\111\game\ThornSin\ThornSinGallery\web_gallery\server.js"
s = io.open(p, encoding="utf-8").read()

# base 选择：优先 skeleton.combo.json
old1 = """      const base = JSON.parse(fs.readFileSync(path.join(ROOT, item.spine.json), 'utf8'));"""
new1 = """      const comboFile = item.spine.combo ? path.join(ROOT, item.spine.combo) : null;
      const baseFile = comboFile && fs.existsSync(comboFile) ? comboFile : path.join(ROOT, item.spine.json);
      const base = JSON.parse(fs.readFileSync(baseFile, 'utf8'));"""
assert old1 in s
s = s.replace(old1, new1, 1)

# merge：若基础已含 gallery.combo，则以其为起点
old2 = """  const combo = { name: 'gallery.combo', attachments: {} };
  const add = (skinName) => {"""
new2 = """  const combo = { name: 'gallery.combo', attachments: {} };
  const existing = skinIndex(skins, 'gallery.combo');
  if (existing && existing.attachments) {
    for (const slot of Object.keys(existing.attachments)) {
      combo.attachments[slot] = Object.assign({}, existing.attachments[slot]);
    }
  }
  const add = (skinName) => {"""
assert old2 in s
s = s.replace(old2, new2, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("base uses prebuilt combo")
