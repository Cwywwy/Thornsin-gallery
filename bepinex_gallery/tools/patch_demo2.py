import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

# 1) demo framing margin
old = "            float size = _baseSize / Mathf.Max(1f, _zoom);"
assert old in s
s = s.replace(old, "            float size = _baseSize * (_demoMode ? 1.3f : 1f) / Mathf.Max(1f, _zoom);", 1)

# 2) refit per demo animation
old2 = "                _demoUntil = Time.time + dur / Mathf.Max(0.1f, _demoSpeed);"
assert old2 in s
s = s.replace(old2, old2 + "\n                _refitAt = Time.frameCount + 2;", 1)

# 3) shorter HUD text
old3 = (
    '                    GUI.Label(new Rect(img.x + 10f, img.y + 28f, img.width - 20f, 22f), '
    '"DEMO " + (_demoIdx + 1) + "/" + _demoSeq.Count + "  " + (_demoLabel ?? "-") + "  " + _demoSpeed.ToString("0.0") + "x   [G] 退出  [F] 速度");'
)
new3 = (
    '                    GUI.Label(new Rect(img.x + 10f, img.y + 28f, img.width - 20f, 22f), '
    '"DEMO " + (_demoIdx + 1) + "/" + _demoSeq.Count + "  " + (_demoLabel ?? "-") + "  " + _demoSpeed.ToString("0.0") + "x   | G:exit  F:speed");'
)
assert old3 in s
s = s.replace(old3, new3, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("demo tweaks applied")
