import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

old = (
    "                _guiW = Screen.width;\n"
    "                _guiH = Screen.height;\n"
    "                float dpiF = Screen.dpi > 60f ? Screen.dpi / 96f : 1f;\n"
    "                _uiScale = Mathf.Max(1f, _guiW / 1600f);"
)
assert old in s, "detect block"
new = (
    "                _guiW = Screen.width;\n"
    "                _guiH = Screen.height;\n"
    "                float dpiF = Screen.dpi > 60f ? Screen.dpi / 96f : 1f;\n"
    "                // 缩放优先级：本地保存值 > 环境变量 > 推断（高分屏按 DPI 折算，普通屏按宽度）\n"
    "                _uiScale = 0f;\n"
    "                try\n"
    "                {\n"
    "                    string savedPath = System.IO.Path.Combine(System.IO.Path.GetDirectoryName(typeof(GalleryBehaviour).Assembly.Location), \"ui-scale.txt\");\n"
    "                    if (System.IO.File.Exists(savedPath))\n"
    "                    {\n"
    "                        float sv;\n"
    "                        if (float.TryParse(System.IO.File.ReadAllText(savedPath).Trim(), out sv) && sv >= 0.6f && sv <= 4f) _uiScale = sv;\n"
    "                    }\n"
    "                }\n"
    "                catch { }\n"
    "                if (_uiScale <= 0f)\n"
    "                {\n"
    "                    if (dpiF > 1.5f) _uiScale = Mathf.Max(1f, _guiW / dpiF / 1600f);\n"
    "                    else _uiScale = Mathf.Max(1f, _guiW / 1600f);\n"
    "                }"
)
s = s.replace(old, new, 1)

# persist on manual change
old2 = "        private void SetUiScale(float s)\n        {\n"
assert old2 in s
new2 = (
    "        private void SetUiScale(float s)\n"
    "        {\n"
    "            try\n"
    "            {\n"
    "                string p2 = System.IO.Path.Combine(System.IO.Path.GetDirectoryName(typeof(GalleryBehaviour).Assembly.Location), \"ui-scale.txt\");\n"
    "                System.IO.File.WriteAllText(p2, Mathf.Clamp(s, 0.6f, 4f).ToString(\"0.00\", System.Globalization.CultureInfo.InvariantCulture));\n"
    "            }\n"
    "            catch { }\n"
)
s = s.replace(old2, new2, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ui scale persistence + heuristic")
