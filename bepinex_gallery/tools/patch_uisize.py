# patch_uisize.py | dsh-agent | bepinex_gallery | GUI space = Screen, design width 1920, bigger fonts, runtime scale keys
import io

P = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
src = io.open(P, encoding="utf-8").read()

# 1) fields for styles
old = "        private float _uiScale = 1f;"
new = ("        private float _uiScale = 1f;\n"
       "        private bool _stylesReady;\n"
       "        private GUIStyle _titleStyle;")
assert old in src, "fields"
src = src.replace(old, new, 1)

# 2) surface detection: GUI space == Screen; default scale keeps a 1920-wide design space
start = src.index("            if (_guiW <= 0f)")
end = src.index("            _vw = _guiW / _uiScale;")
block = '''            if (_guiW <= 0f)
            {
                _guiW = Screen.width;
                _guiH = Screen.height;
                _uiScale = Mathf.Max(1f, _guiW / 1920f);
                try
                {
                    string envs = System.Environment.GetEnvironmentVariable("GALLERY_UI_SCALE");
                    float sc;
                    if (!string.IsNullOrEmpty(envs) && float.TryParse(envs, out sc) && sc >= 0.6f && sc <= 4f) _uiScale = sc;
                }
                catch { }
                Diag("gui.size", _guiW.ToString("0") + "x" + _guiH.ToString("0") + " scale=" + _uiScale.ToString("0.00"));
            }
'''
src = src[:start] + block + src[end:]

# 3) styles ready block right after the matrix line
old = "            GUI.matrix = Matrix4x4.Scale(new Vector3(_uiScale, _uiScale, 1f));"
new = ("            GUI.matrix = Matrix4x4.Scale(new Vector3(_uiScale, _uiScale, 1f));\n"
       "            if (!_stylesReady)\n"
       "            {\n"
       "                _stylesReady = true;\n"
       "                GUI.skin.label.fontSize = 15;\n"
       "                GUI.skin.button.fontSize = 14;\n"
       "                GUI.skin.box.fontSize = 14;\n"
       "                _titleStyle = new GUIStyle(GUI.skin.label);\n"
       "                _titleStyle.fontSize = 19;\n"
       "                _titleStyle.fontStyle = FontStyle.Bold;\n"
       "                GUI.skin.label.fontStyle = FontStyle.Normal;\n"
       "            }")
assert old in src, "matrix"
src = src.replace(old, new, 1)

# 4) runtime scale keys in HandleKeys
old = "            if (kb.f9Key.wasPressedThisFrame) _show = !_show;"
new = ("            if (kb.f9Key.wasPressedThisFrame) _show = !_show;\n"
       "            if (kb.minusKey.wasPressedThisFrame) SetUiScale(_uiScale - 0.25f);\n"
       "            if (kb.equalsKey.wasPressedThisFrame) SetUiScale(_uiScale + 0.25f);")
assert old in src, "keys"
src = src.replace(old, new, 1)

# 5) SetUiScale helper before HandleKeys
old = "        private void HandleKeys()"
new = ("        private void SetUiScale(float s)\n"
       "        {\n"
       "            _uiScale = Mathf.Clamp(s, 0.6f, 4f);\n"
       "            Diag(\"ui.scale\", _uiScale.ToString(\"0.00\"));\n"
       "        }\n\n"
       "        private void HandleKeys()")
assert old in src
src = src.replace(old, new, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(src)
print("ui size/font patch applied")
