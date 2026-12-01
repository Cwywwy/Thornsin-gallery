import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

# 字段
if "_calRatio" not in s:
    anchor = "        private float _uiScale = 1f;"
    assert anchor in s
    s = s.replace(anchor, anchor + "\n        private float _calRatio = 1f;\n        private bool _calDone;", 1)

# 校准：用鼠标在 GUI 空间与屏幕空间的坐标比，推算真实绘图空间
anchor2 = '            if (_guiW <= 0f)'
assert anchor2 in s, "guiW anchor"
cal = """            if (!_calDone)
            {
                try
                {
                    var mm = UnityEngine.InputSystem.Mouse.current;
                    var ev0 = UnityEngine.Event.current;
                    if (mm != null && ev0 != null)
                    {
                        var sp = mm.position.ReadValue();
                        if (sp.x > 8f && ev0.mousePosition.x > 8f)
                        {
                            float r0 = ev0.mousePosition.x / sp.x;
                            if (r0 > 0.35f && r0 < 1.05f)
                            {
                                _calRatio = r0;
                                _calDone = true;
                                _guiW = 0f;
                                Diag("cal.ratio", r0.ToString("0.000"));
                            }
                        }
                    }
                }
                catch { }
            }
"""
s = s.replace(anchor2, cal + anchor2, 1)

# 探测改用校准比例
old = "                _guiW = Screen.width;\n                _guiH = Screen.height;"
assert old in s, "detect anchor2"
new = "                _guiW = Screen.width * _calRatio;\n                _guiH = Screen.height * _calRatio;"
s = s.replace(old, new, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("calibration added")
