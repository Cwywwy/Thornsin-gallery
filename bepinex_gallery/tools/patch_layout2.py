import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

# 1) narrower side panels -> bigger viewer
old = "            float side = Mathf.Clamp(_vw * 0.185f, 240f, 460f);"
assert old in s
s = s.replace(old, "            float side = Mathf.Clamp(_vw * 0.14f, 220f, 360f);", 1)

# 2) one-time RT aspect correction once real bounds exist
old2 = (
    "                        if (_rt == null)\n"
    "                        {\n"
    "                            _rtAsp = asp;\n"
    "                            _rtH = 1024;\n"
    "                            _rtW = Mathf.Clamp(Mathf.RoundToInt(1024f * asp), 512, 2048);\n"
    "                            if (_rt != null) { try { _rt.Release(); } catch { } }\n"
    "                            _rt = new RenderTexture(_rtW, _rtH, 24);\n"
    "                            _cam.targetTexture = _rt;\n"
    "                        }"
)
assert old2 in s, "rt create"
new2 = (
    "                        if (_rt == null || !_rtAspFixed)\n"
    "                        {\n"
    "                            _rtAsp = asp;\n"
    "                            _rtAspFixed = true;\n"
    "                            _rtH = 1024;\n"
    "                            _rtW = Mathf.Clamp(Mathf.RoundToInt(1024f * asp), 512, 2048);\n"
    "                            if (_rt != null) { try { _rt.Release(); } catch { } }\n"
    "                            _rt = new RenderTexture(_rtW, _rtH, 24);\n"
    "                            _cam.targetTexture = _rt;\n"
    "                        }"
)
s = s.replace(old2, new2, 1)

# 3) field
anchor = "        private bool _rtProbed;"
assert anchor in s
s = s.replace(anchor, "        private bool _rtProbed;\n        private bool _rtAspFixed;", 1)

# 4) reset on release
old3 = "            _baseSize = 0f;\n"
assert old3 in s
s = s.replace(old3, "            _baseSize = 0f;\n            _rtAspFixed = false;\n", 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("layout + rt aspect fix")
