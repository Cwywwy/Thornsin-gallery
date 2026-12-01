import io
p = r"D:\111\game\ThornSin\ThornSinGallery\web_gallery\server.js"
s = io.open(p, encoding="utf-8").read()
old = """      const base = JSON.parse(fs.readFileSync(path.join(ROOT, item.spine.json), 'utf8'));
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify(mergeCombo(base, picks)));"""
new = """      const base = JSON.parse(fs.readFileSync(path.join(ROOT, item.spine.json), 'utf8'));
      const merged = mergeCombo(base, picks);
      const outDir = path.join(ROOT, 'data', '_combo');
      fs.mkdirSync(outDir, { recursive: true });
      const key = (item.id + (picks.length ? '_' + picks.map((x) => x.join('-')).join('_') : '')).replace(/[^a-zA-Z0-9_-]/g, '_');
      const outFile = path.join(outDir, key + '.json');
      fs.writeFileSync(outFile, JSON.stringify(merged));
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ url: 'data/_combo/' + key + '.json' }));"""
assert old in s
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("combo endpoint writes file")
