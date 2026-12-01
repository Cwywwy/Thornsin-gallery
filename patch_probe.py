import io
p = r"D:\111\game\ThornSin\ThornSinGallery\gallery_core\web_probe.js"
s = io.open(p, encoding="utf-8").read()
old = '  await cdp.send("Page.enable");\n  await cdp.send("Runtime.enable");'
new = '  await cdp.send("Page.enable");\n  await cdp.send("Runtime.enable");\n  await cdp.send("Emulation.setDeviceMetricsOverride", { width: 1600, height: 1000, deviceScaleFactor: 1, mobile: false });\n  await cdp.send("Emulation.setVisibleSize", { width: 1600, height: 1000 }).catch(() => {});'
assert old in s
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("probe viewport 1600x1000")
