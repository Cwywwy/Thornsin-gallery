import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

old = "                if (_skinNames.Count > 0) ApplySkinSel();"
if old in s:
    new = (
        "                bool hasFullSkin = _skinNames.Contains(\"_fullskin/_origin\") || _skinNames.Contains(\"_fullskin/_nude\");\n"
        "                if (hasFullSkin) ApplySkinSel();"
    )
    s = s.replace(old, new, 1)
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("patched: combo only for player-like groups")
else:
    print("already patched or anchor missing")
