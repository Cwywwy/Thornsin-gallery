import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

old = (
    "                var baseSkin = _sd.FindSkin(\"default\");\n"
    "                if (baseSkin != null) combo.AddSkin(baseSkin);\n"
    "                var full = _sd.FindSkin(\"_fullskin/_origin\");"
)
assert old in s, "combo base anchor"
new = (
    "                var baseSkin = _sd.FindSkin(\"default\");\n"
    "                if (baseSkin != null) combo.AddSkin(baseSkin);\n"
    "                // 部分骨架（如 HCG01）把眼睛/表情放在 skin-base 里，必须补上否则没有脸\n"
    "                var skinBase = _sd.FindSkin(\"skin-base\");\n"
    "                if (skinBase != null) combo.AddSkin(skinBase);\n"
    "                var full = _sd.FindSkin(\"_fullskin/_origin\");"
)
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("skin-base added to combo")
