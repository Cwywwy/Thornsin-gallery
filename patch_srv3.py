import io
p = r"D:\111\game\ThornSin\ThornSinGallery\web_gallery\server.js"
s = io.open(p, encoding="utf-8").read()
old = """  add('default');
  add('skin-base');
  add('_fullskin/_origin');
  for (const [cat, opt] of picks) add(cat + '/' + opt);"""
new = """  add('default');
  add('skin-base') || add('skin/base');
  const allNames = (Array.isArray(skins) ? skins.map((x) => x && x.name) : Object.keys(skins || {})).filter(Boolean);
  const full = allNames.filter((n) => n.indexOf('_fullskin/') === 0);
  const origin = full.find((n) => n.endsWith('/_origin')) || full[0];
  if (origin) add(origin);
  for (const [cat, opt] of picks) add(cat + '/' + opt);"""
assert old in s
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("merge aliases")
