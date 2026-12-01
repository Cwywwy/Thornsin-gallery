import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

old = "        private void SetUiScale(float s)\n        {\n"
assert old in s, "SetUiScale anchor"
new = (
    "        private void SetUiScale(float s)\n"
    "        {\n"
    "            try\n"
    "            {\n"
    "                string p2 = System.IO.Path.Combine(System.IO.Path.GetDirectoryName(typeof(GalleryBehaviour).Assembly.Location), \"ui-scale.txt\");\n"
    "                System.IO.File.WriteAllText(p2, Mathf.Clamp(s, 0.6f, 4f).ToString(\"0.00\", System.Globalization.CultureInfo.InvariantCulture));\n"
    "            }\n"
    "            catch { }\n"
)
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("scale persistence added")
