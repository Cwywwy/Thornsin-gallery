import io
p = r"D:\111\game\ThornSin\ThornSinGallery\gallery_core\web_probe.js"
s = io.open(p, encoding="utf-8").read()
old = """  // 切一个皮肤类别：shoes -> long_boots"""
new = """  // 点第一个动画（CG 组一般第一段才是正片）
  await cdp.send("Runtime.evaluate", {
    expression: `(() => { const b = document.querySelector('.panel-item'); if (!b) return 'no anim btn'; b.click(); return 'anim clicked'; })()`,
    returnByValue: true,
  });
  await sleep(2500);
  // 切一个皮肤类别：shoes -> long_boots"""
assert old in s
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("probe clicks first animation")
