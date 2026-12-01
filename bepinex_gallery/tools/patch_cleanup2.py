# patch_cleanup2.py | dsh-agent | bepinex_gallery | remove debug scaffolding (markers, img2, mouse diag, unused field)
import io

P = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(P, encoding="utf-8").read()

# marker mode block
i = s.find('            string mk = System.Environment.GetEnvironmentVariable("GALLERY_MARKERS");')
if i >= 0:
    j = s.find('            if (mk == "1")', i)
    # find end of the if-block: the closing brace before the red marker Paint call
    k = s.find('Paint(new Rect(0f, 0f, 40f, 40f), new Color(1f, 0f, 0f, 1f));', i)
    assert j > i and k > j
    s = s[:i] + s[k:]

# plain marker paints (debug)
for line in ('            Paint(new Rect(0f, 0f, 40f, 40f), new Color(1f, 0f, 0f, 1f));\n',
             '            Paint(new Rect(_vw - 40f, 0f, 40f, 40f), new Color(0f, 1f, 0f, 1f));\n',
             '            Paint(new Rect(0f, _vh - 40f, 40f, 40f), new Color(0f, 0.5f, 1f, 1f));\n',
             '            Paint(new Rect(_vw - 40f, _vh - 40f, 40f, 40f), new Color(1f, 1f, 0f, 1f));\n'):
    s = s.replace(line, '')

# img2 diag
i = s.find('                Diag("img2"')
if i >= 0:
    j = s.find('\n', i)
    s = s[:i] + s[j + 1:]

# mouse diag
i = s.find('            if (gev != null && (gev.type == UnityEngine.EventType.MouseDown')
if i >= 0:
    j = s.find('            if (_rt != null && _sa != null)', i)
    assert j > i
    s = s[:i] + s[j:]

# unused field
s = s.replace('        private int _skinPage;\n', '')
if 'private int _skinPage;' in s:
    s = s.replace('private int _skinPage;', '')

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("cleanup done")
