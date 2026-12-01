import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

# ---------- 1) 布局：GUI 空间 = Screen（不再除 DPI） ----------
old_detect = (
    "                float dpif = Screen.dpi > 60f ? Screen.dpi / 96f : 1f;\n"
    "                if (dpif < 1f) dpif = 1f;\n"
    "                _guiW = Screen.width / dpif;\n"
    "                _guiH = Screen.height / dpif;\n"
    "                _uiScale = Mathf.Max(1f, _guiW / 1600f);"
)
assert old_detect in s, "detect anchor"
new_detect = (
    "                _guiW = Screen.width;\n"
    "                _guiH = Screen.height;\n"
    "                _uiScale = Mathf.Max(1f, _guiW / 1600f);"
)
s = s.replace(old_detect, new_detect, 1)

# ---------- 2) 取景锁定：宽高比与尺寸只在首帧确定，之后皮肤/动画不再改变比例 ----------
old_size = "            float size = _baseSize / Mathf.Max(1f, _zoom);"
assert old_size in s, "size anchor"
new_size = (
    "            float size = (_baseSize > 0.001f ? _baseSize : 1f) / Mathf.Max(1f, _zoom);"
)
s = s.replace(old_size, new_size, 1)

old_asp = (
    "                        pos = new Vector3(b.center.x, b.center.y, b.center.z - 10f);\n"
    "                        float asp = Mathf.Clamp(b.size.x / b.size.y, 0.33f, 2.4f);\n"
    "                        if (_rt == null || Mathf.Abs(asp - _rtAsp) > 0.01f)\n"
    "                        {"
)
assert old_asp in s, "aspect anchor"
new_asp = (
    "                        pos = new Vector3(b.center.x, b.center.y, b.center.z - 10f);\n"
    "                        float asp = _rtAsp > 0.01f ? _rtAsp : Mathf.Clamp(b.size.x / b.size.y, 0.33f, 2.4f);\n"
    "                        if (_rt == null)\n"
    "                        {"
)
s = s.replace(old_asp, new_asp, 1)

old_tail = (
    "                        size = Mathf.Max(0.05f, Mathf.Max(b.size.y * 0.55f, b.size.x * 0.55f / _rtAsp));\n"
    "                    }\n"
    "                }\n"
    "            }\n"
    "            catch (System.Exception e) { Diag(\"cam.bounds.ERR\", Ex(e)); }\n"
    "            if (_demoMode && _demoSize > 0f)\n"
)
assert old_tail in s, "tail anchor"
new_tail = (
    "                        if (_baseSize <= 0.001f)\n"
    "                        {\n"
    "                            _baseSize = Mathf.Max(0.05f, Mathf.Max(b.size.y * 0.55f, b.size.x * 0.55f / _rtAsp));\n"
    "                            size = _baseSize / Mathf.Max(1f, _zoom);\n"
    "                        }\n"
    "                    }\n"
    "                }\n"
    "            }\n"
    "            catch (System.Exception e) { Diag(\"cam.bounds.ERR\", Ex(e)); }\n"
    "            if (_demoMode && _demoSize > 0f)\n"
)
s = s.replace(old_tail, new_tail, 1)

# 结尾不再覆盖 _baseSize（改为只在首帧写入）
old_end = "            _baseSize = size;\n            _cam.transform.position = pos;"
assert old_end in s, "end anchor"
s = s.replace(old_end, "            _cam.transform.position = pos;", 1)

# ReleaseCurrent 清空基准
old_rel = "            if (_rt != null) { Object.Destroy(_rt); _rt = null; }"
assert old_rel in s, "release anchor"
s = s.replace(old_rel, old_rel + "\n            _baseSize = 0f;\n            _rtAsp = 0f;", 1)

# ---------- 3) 演示序列改为“画廊动作”：不用 attack/skill/combo ----------
old_keys = '            string[] keys = { "attack", "skill", "combo", "dash", "run", "hurt", "hit", "idle" };'
assert old_keys in s, "demo keys anchor"
new_keys = '            string[] keys = { "loop", "cum", "start", "idle", "end", "full", "run" };'
s = s.replace(old_keys, new_keys, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("layout + framing + demo keys patched")
