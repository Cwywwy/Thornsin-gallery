import io
p = r"D:\111\game\ThornSin\ThornSinGallery\web_gallery\gallery.js"
s = io.open(p, encoding="utf-8").read()
old = """function pickDefaultAnim(anims) {
  const prefer = ["idle", "idle_birth", "normal_idle", "mix_normal", "run", "1", "aa"];
  const list = anims || [];
  for (const p of prefer) {
    if (list.indexOf(p) >= 0) return p;
  }
  return list.length ? list[0] : undefined;
}"""
new = """function pickDefaultAnim(anims, category) {
  const list = anims || [];
  if (!list.length) return undefined;
  const cgLike = category === "spine_cg" || category === "spine_enemy";
  if (cgLike) return list[0];
  const prefer = ["idle", "idle_birth", "normal_idle", "mix_normal", "run", "1", "aa"];
  for (const p of prefer) {
    if (list.indexOf(p) >= 0) return p;
  }
  return list[0];
}"""
assert old in s
s = s.replace(old, new, 1)
s = s.replace("await openSpine(it, pickDefaultAnim(it.spine.animations));",
              "await openSpine(it, pickDefaultAnim(it.spine.animations, it.category));", 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("default anim by category")
