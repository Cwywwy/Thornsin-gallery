import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

# 1) margin 0.8 -> 0.65 in fit calculation
old = "float fit = Mathf.Max(0.05f, Mathf.Max(b.size.y * 0.8f, b.size.x * 0.8f / asp));"
assert old in s
s = s.replace(old, "float fit = Mathf.Max(0.05f, Mathf.Max(b.size.y * 0.65f, b.size.x * 0.65f / asp));", 1)

# 2) default zoom 1.3 so the subject fills more of the frame
old2 = "            _zoom = 1f;\n"
assert old2 in s
s = s.replace(old2, "            _zoom = 1.3f;\n", 1)

# 3) Z cycles 1.3/1.6/2/2.5/3
old3 = "            _zoom = _zoom >= 3f ? 1f : (_zoom >= 2f ? 3f : (_zoom >= 1.5f ? 2f : 1.5f));"
if old3 in s:
    s = s.replace(old3, "            _zoom = _zoom >= 3f ? 1.3f : (_zoom >= 2.5f ? 3f : (_zoom >= 2f ? 2.5f : (_zoom >= 1.6f ? 2f : 1.6f)));", 1)
else:
    print("WARN: zoom cycle anchor not found")

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("zoom tuning applied")
