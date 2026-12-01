import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

# 1) field for grow window
anchor = "        private bool _rtAspFixed;"
assert anchor in s
s = s.replace(anchor, anchor + "\n        private int _baseGrowUntil;", 1)

# 2) grow-only baseSize during a window after load
old = (
    "                        if (_baseSize <= 0.001f)\n"
    "                        {\n"
    "                            _baseSize = Mathf.Max(0.05f, Mathf.Max(b.size.y * 0.8f, b.size.x * 0.8f / asp));\n"
    "                        }"
)
assert old in s, "baseSize block"
new = (
    "                        float fit = Mathf.Max(0.05f, Mathf.Max(b.size.y * 0.8f, b.size.x * 0.8f / asp));\n"
    "                        if (Time.frameCount < _baseGrowUntil)\n"
    "                        {\n"
    "                            if (fit > _baseSize) _baseSize = fit;\n"
    "                        }\n"
    "                        else if (_baseSize <= 0.001f)\n"
    "                        {\n"
    "                            _baseSize = fit;\n"
    "                        }"
)
s = s.replace(old, new, 1)

# 3) start grow window when a group finishes loading (after ApplySkinSel call site)
old3 = "                _log.LogInfo(\"loaded ok, anims=\" + _animNames.Count + \" skins=\" + _skinNames.Count);"
assert old3 in s
s = s.replace(old3, "                _baseGrowUntil = Time.frameCount + 120;\n" + old3, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("grow window added")
