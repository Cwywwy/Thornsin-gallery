import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

old = "            _baseSize = Mathf.Max(1f, Mathf.Max(sd.Width, sd.Height) * 0.6f);"
assert old in s, "baseSize seed"
s = s.replace(old, "            _baseSize = 0f;", 1)

old2 = (
    "                        if (_baseSize <= 0.001f)\n"
    "                        {\n"
    "                            _baseSize = Mathf.Max(0.05f, Mathf.Max(b.size.y * 0.55f, b.size.x * 0.55f / _rtAsp));\n"
    "                            size = _baseSize / Mathf.Max(1f, _zoom);\n"
    "                        }"
)
assert old2 in s, "bounds baseSize"
new2 = (
    "                        if (_baseSize <= 0.001f)\n"
    "                        {\n"
    "                            _baseSize = Mathf.Max(0.05f, Mathf.Max(b.size.y * 0.55f, b.size.x * 0.55f / asp));\n"
    "                        }\n"
    "                        if (!_demoMode)\n"
    "                        {\n"
    "                            size = _baseSize / Mathf.Max(1f, _zoom);\n"
    "                        }"
)
s = s.replace(old2, new2, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("baseSize fixed")
