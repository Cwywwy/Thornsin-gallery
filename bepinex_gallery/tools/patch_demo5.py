import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

old = (
    "            if (_demoMode && _demoSize > 0f)\n"
    "            {\n"
    "                size = _demoSize * 2.0f / Mathf.Max(1f, _zoom);\n"
    "                pos = new Vector3(_demoCx, _demoCy, pos.z);\n"
    "            }"
)
assert old in s, "demo branch anchor"
new = (
    "            if (_demoMode && _demoSize > 0f)\n"
    "            {\n"
    "                size = _demoSize * 1.8f / Mathf.Max(1f, _zoom);\n"
    "                pos = new Vector3(_demoCx, _demoCy, pos.z);\n"
    "                float dasp = 1.6f;\n"
    "                if (_rt == null || Mathf.Abs(dasp - _rtAsp) > 0.01f)\n"
    "                {\n"
    "                    _rtAsp = dasp;\n"
    "                    _rtH = 720;\n"
    "                    _rtW = Mathf.RoundToInt(720f * dasp);\n"
    "                    if (_rt != null) { try { _rt.Release(); } catch { } }\n"
    "                    _rt = new RenderTexture(_rtW, _rtH, 24);\n"
    "                    _cam.targetTexture = _rt;\n"
    "                }\n"
    "            }"
)
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("demo wide framing")
