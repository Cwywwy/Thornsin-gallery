# patch_markers.py | dsh-agent | bepinex_gallery | temporary marker mode for GUI space calibration
import io

P = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(P, encoding="utf-8").read()

anchor = "            Paint(new Rect(0f, 0f, 40f, 40f), new Color(1f, 0f, 0f, 1f));"
block = '''            string mk = System.Environment.GetEnvironmentVariable("GALLERY_MARKERS");
            if (mk == "1")
            {
                Paint(new Rect(0f, 0f, 60f, 60f), new Color(1f, 0f, 0f, 1f));
                Paint(new Rect(_vw - 60f, 0f, 60f, 60f), new Color(0f, 1f, 0f, 1f));
                Paint(new Rect(0f, _vh - 60f, 60f, 60f), new Color(0f, 0.5f, 1f, 1f));
                Paint(new Rect(_vw - 60f, _vh - 60f, 60f, 60f), new Color(1f, 1f, 0f, 1f));
                GUI.Label(new Rect(70f, 10f, 500f, 40f), "A vw=" + _vw.ToString("0") + " vh=" + _vh.ToString("0") + " ui=" + _uiScale.ToString("0.00") + " scr=" + Screen.width + "x" + Screen.height);
                return;
            }
'''
if "GALLERY_MARKERS" not in s:
    assert anchor in s
    s = s.replace(anchor, block + anchor, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("marker mode ready")
