# patch_ui_scale2.py | dsh-agent | bepinex_gallery | swap layout vars to virtual space in draw methods
import io

P = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
src = io.open(P, encoding="utf-8").read()

def swap(block):
    return block.replace("_guiW", "_vw").replace("_guiH", "_vh")

for header in ("        private void DrawGui()", "        private void DrawGroupList()", "        private void DrawAnimPanel()"):
    start = src.index(header)
    nxt = src.find("\n        private ", start + len(header))
    assert nxt > 0, header
    block = src[start:nxt]
    src = src[:start] + swap(block) + src[nxt:]

# restore the real-surface detection block inside DrawGui
old = """            if (_vw <= 0f)
            {
                float w = 0f, hh = 0f;
                try
                {
                    var hwnd = FindWindowW(null, "ThornSin");
                    if (hwnd != System.IntPtr.Zero)
                    {
                        WinRect wr;
                        if (GetClientRect(hwnd, out wr))
                        {
                            w = wr.right - wr.left;
                            hh = wr.bottom - wr.top;
                        }
                    }
                }
                catch (System.Exception e) { Diag("win32.ERR", Ex(e)); }
                if (w < 200f || hh < 200f)
                {
                    float f = Screen.dpi > 60f ? Screen.dpi / 96f : 1f;
                    if (f < 1f) f = 1f;
                    w = Screen.width / f;
                    hh = Screen.height / f;
                }
                _vw = w; _vh = hh;"""
new = """            if (_guiW <= 0f)
            {
                float w = 0f, hh = 0f;
                try
                {
                    var hwnd = FindWindowW(null, "ThornSin");
                    if (hwnd != System.IntPtr.Zero)
                    {
                        WinRect wr;
                        if (GetClientRect(hwnd, out wr))
                        {
                            w = wr.right - wr.left;
                            hh = wr.bottom - wr.top;
                        }
                    }
                }
                catch (System.Exception e) { Diag("win32.ERR", Ex(e)); }
                if (w < 200f || hh < 200f)
                {
                    float f = Screen.dpi > 60f ? Screen.dpi / 96f : 1f;
                    if (f < 1f) f = 1f;
                    w = Screen.width / f;
                    hh = Screen.height / f;
                }
                _guiW = w; _guiH = hh;"""
assert old in src, "detect block"
src = src.replace(old, new, 1)

old = """                Diag("gui.size", _vw.ToString("0") + "x" + _vh.ToString("0") + " dpi=" + Screen.dpi + " scale=" + _uiScale.ToString("0.00"));
            }
            _vw = _vw / _uiScale;
            _vh = _vh / _uiScale;"""
new = """                Diag("gui.size", _guiW.ToString("0") + "x" + _guiH.ToString("0") + " dpi=" + Screen.dpi + " scale=" + _uiScale.ToString("0.00"));
            }
            _vw = _guiW / _uiScale;
            _vh = _guiH / _uiScale;"""
assert old in src, "virtual space"
src = src.replace(old, new, 1)

# hidden-state hint button also lives in DrawGui and now uses _vw/_vh; fine.

io.open(P, "w", encoding="utf-8", newline="\n").write(src)
print("layout vars swapped")
