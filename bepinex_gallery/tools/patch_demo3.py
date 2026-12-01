import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

s = s.replace("                if (_demoMode) { _refitAt = Time.frameCount + 2; }\n", "")

if "_demoSize" not in s:
    anchor = "        private bool _demoMode;"
    assert anchor in s, "demo fields anchor"
    s = s.replace(anchor, anchor + "\n        private float _demoSize, _demoCx, _demoCy;", 1)

old_toggle = "                _demoIdx = -1;\n                DemoNext();"
assert old_toggle in s, "toggle anchor"
new_toggle = (
    "                _demoIdx = -1;\n"
    "                var mr0 = _sa != null ? _sa.GetComponent<MeshRenderer>() : null;\n"
    "                if (mr0 != null) { var bb = mr0.bounds; _demoSize = Mathf.Max(0.1f, Mathf.Max(bb.size.x, bb.size.y)); _demoCx = bb.center.x; _demoCy = bb.center.y; }\n"
    "                DemoNext();"
)
s = s.replace(old_toggle, new_toggle, 1)

old_pc = "            float size = _baseSize * (_demoMode ? 2.2f : 1f) / Mathf.Max(1f, _zoom);"
assert old_pc in s, "place camera anchor"
new_pc = "            float size = (_demoMode && _demoSize > 0f) ? _demoSize * 2.0f : _baseSize / Mathf.Max(1f, _zoom);"
s = s.replace(old_pc, new_pc, 1)

old_pos = "            _cam.transform.position = new Vector3(b.center.x, b.center.y, b.center.z - 10f);"
assert old_pos in s, "position anchor"
new_pos = (
    "            if (_demoMode && _demoSize > 0f)\n"
    "                _cam.transform.position = new Vector3(_demoCx, _demoCy, b.center.z - 10f);\n"
    "            else\n"
    "                _cam.transform.position = new Vector3(b.center.x, b.center.y, b.center.z - 10f);"
)
s = s.replace(old_pos, new_pos, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("demo fixed framing")
