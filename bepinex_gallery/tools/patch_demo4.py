import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

# 1) 去掉连续 refit
s = s.replace("                if (_demoMode) { _refitAt = Time.frameCount + 2; }\n", "")

# 2) 字段
if "_demoSize" not in s:
    anchor = "        private bool _demoMode;"
    assert anchor in s, "demo fields anchor"
    s = s.replace(anchor, anchor + "\n        private float _demoSize, _demoCx, _demoCy;", 1)

# 3) ToggleDemo 进入时记录基准（按实际缩进匹配）
old_toggle = "                _demoIdx = -1;\n                DemoNext();"
assert old_toggle in s, "toggle anchor"
new_toggle = (
    "                _demoIdx = -1;\n"
    "                var mr0 = _sa != null ? _sa.GetComponent<MeshRenderer>() : null;\n"
    "                if (mr0 != null) { var bb = mr0.bounds; _demoSize = Mathf.Max(0.1f, Mathf.Max(bb.size.x, bb.size.y)); _demoCx = bb.center.x; _demoCy = bb.center.y; }\n"
    "                DemoNext();"
)
s = s.replace(old_toggle, new_toggle, 1)

# 4) PlaceCamera：演示模式固定取景
old_size = "            float size = _baseSize * (_demoMode ? 2.2f : 1f) / Mathf.Max(1f, _zoom);"
assert old_size in s, "size anchor"
s = s.replace(old_size, "            float size = _baseSize / Mathf.Max(1f, _zoom);", 1)

old_end = "            _baseSize = size;\n            _cam.transform.position = pos;"
assert old_end in s, "end anchor"
new_end = (
    "            if (_demoMode && _demoSize > 0f)\n"
    "            {\n"
    "                size = _demoSize * 2.0f / Mathf.Max(1f, _zoom);\n"
    "                pos = new Vector3(_demoCx, _demoCy, pos.z);\n"
    "            }\n"
    "            _baseSize = size;\n"
    "            _cam.transform.position = pos;"
)
s = s.replace(old_end, new_end, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("demo fixed framing v2")
