import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

old = '                Diag("gui.size", _guiW.ToString("0") + "x" + _guiH.ToString("0") + " scale=" + _uiScale.ToString("0.00"));'
assert old in s, "diag anchor"
probe = (
    '                try\n'
    '                {\n'
    '                    var cam0 = UnityEngine.Camera.main;\n'
    '                    Diag("probe", "screen=" + Screen.width + "x" + Screen.height + " dpi=" + Screen.dpi + " cam=" + (cam0 != null ? cam0.pixelWidth + "x" + cam0.pixelHeight : "-") + " sys=" + UnityEngine.Display.main.systemWidth + "x" + UnityEngine.Display.main.systemHeight + " safe=" + Screen.safeArea.width + "x" + Screen.safeArea.height);\n'
    '                }\n'
    '                catch { }\n'
)
s = s.replace(old, old + "\n" + probe, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("probe added")
