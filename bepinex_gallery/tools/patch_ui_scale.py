# patch_ui_scale.py | dsh-agent | bepinex_gallery | real surface detection + UI scale + centering
import io, re

P = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
src = io.open(P, encoding="utf-8").read()

# 1) fields + win32 helpers
old = """        private float _guiW, _guiH;"""
new = """        private float _guiW, _guiH;
        private float _vw, _vh;
        private float _uiScale = 1f;

        [System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)]
        private struct WinRect { public int left, top, right, bottom; }

        [System.Runtime.InteropServices.DllImport("user32.dll", CharSet = System.Runtime.InteropServices.CharSet.Unicode)]
        private static extern System.IntPtr FindWindowW(string cls, string title);

        [System.Runtime.InteropServices.DllImport("user32.dll")]
        private static extern bool GetClientRect(System.IntPtr hWnd, out WinRect rect);"""
assert old in src, "fields"
src = src.replace(old, new, 1)

# 2) surface detection replaces dpi heuristic
old = """            if (_guiW <= 0f)
            {
                float f = Screen.dpi > 60f ? Screen.dpi / 96f : 1f;
                if (f < 1f) f = 1f;
                _guiW = Screen.width / f;
                _guiH = Screen.height / f;
                Diag("gui.size", _guiW.ToString("0") + "x" + _guiH.ToString("0") + " dpi=" + Screen.dpi);
            }"""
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
                _guiW = w; _guiH = hh;
                try
                {
                    string envs = System.Environment.GetEnvironmentVariable("GALLERY_UI_SCALE");
                    float sc;
                    if (!string.IsNullOrEmpty(envs) && float.TryParse(envs, out sc) && sc >= 0.6f && sc <= 2f) _uiScale = sc;
                }
                catch { }
                Diag("gui.size", _guiW.ToString("0") + "x" + _guiH.ToString("0") + " dpi=" + Screen.dpi + " scale=" + _uiScale.ToString("0.00"));
            }
            _vw = _guiW / _uiScale;
            _vh = _guiH / _uiScale;
            GUI.matrix = Matrix4x4.Scale(new Vector3(_uiScale, _uiScale, 1f));"""
assert old in src, "surface"
src = src.replace(old, new, 1)

# 3) scale keys in HandleKeys
old = """            if (kb.pageDownKey.wasPressedThisFrame) _groupPage++;
            if (kb.pageUpKey.wasPressedThisFrame) _groupPage--;"""
new = """            if (kb.pageDownKey.wasPressedThisFrame) _groupPage++;
            if (kb.pageUpKey.wasPressedThisFrame) _groupPage--;
            if (kb.minusKey.wasPressedThisFrame) _uiScale = Mathf.Max(0.6f, _uiScale - 0.1f);
            if (kb.equalsKey.wasPressedThisFrame) _uiScale = Mathf.Min(2f, _uiScale + 0.1f);"""
assert old in src, "scale keys"
src = src.replace(old, new, 1)

# 4) MoveSel rows uses _vh
old = """            int rows = Mathf.Max(3, (int)((_guiH - 130f) / ROW_H));"""
new = """            int rows = Mathf.Max(3, (int)((_vh > 0f ? _vh - 130f : _guiH - 130f) / ROW_H));"""
assert old in src, "movesel"
src = src.replace(old, new, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(src)
print("ui scale patched (layout swap next)")
