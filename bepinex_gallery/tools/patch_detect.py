import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
lines = io.open(p, encoding="utf-8").read().split("\n")

start = None
for i, ln in enumerate(lines):
    if "_guiW <= 0f" in ln:
        start = i
        break
assert start is not None

# find the closing brace of that if-block
end = None
depth = 0
for i in range(start, len(lines)):
    depth += lines[i].count("{") - lines[i].count("}")
    if i > start and depth == 0:
        end = i
        break
assert end is not None, "block end not found"

block = [
    "            if (_guiW <= 0f)",
    "            {",
    "                _guiW = Screen.width;",
    "                _guiH = Screen.height;",
    "                float dpiF = Screen.dpi > 60f ? Screen.dpi / 96f : 1f;",
    "                _uiScale = 0f;",
    "                try",
    "                {",
    "                    string savedPath = System.IO.Path.Combine(System.IO.Path.GetDirectoryName(typeof(GalleryBehaviour).Assembly.Location), \"ui-scale.txt\");",
    "                    if (System.IO.File.Exists(savedPath))",
    "                    {",
    "                        float sv;",
    "                        if (float.TryParse(System.IO.File.ReadAllText(savedPath).Trim(), out sv) && sv >= 0.6f && sv <= 4f) _uiScale = sv;",
    "                    }",
    "                }",
    "                catch { }",
    "                try",
    "                {",
    "                    string envs = System.Environment.GetEnvironmentVariable(\"GALLERY_UI_SCALE\");",
    "                    float sc;",
    "                    if (!string.IsNullOrEmpty(envs) && float.TryParse(envs, out sc) && sc >= 0.6f && sc <= 4f) _uiScale = sc;",
    "                }",
    "                catch { }",
    "                if (_uiScale <= 0f)",
    "                {",
    "                    if (dpiF > 1.5f) _uiScale = Mathf.Max(1f, _guiW / dpiF / 1600f);",
    "                    else _uiScale = Mathf.Max(1f, _guiW / 1600f);",
    "                }",
    "                Diag(\"gui.size\", _guiW.ToString(\"0\") + \"x\" + _guiH.ToString(\"0\") + \" scale=\" + _uiScale.ToString(\"0.00\"));",
    "            }",
]
lines[start:end + 1] = block
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("detect block rewritten")
