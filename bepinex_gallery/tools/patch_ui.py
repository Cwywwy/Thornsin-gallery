import sys
p = r'D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs'
src = open(p, encoding='utf-8').read()

# 1. widen aspect clamp (tall scenes)
src = src.replace('float asp = Mathf.Clamp(b.size.x / b.size.y, 0.55f, 2.0f);',
                  'float asp = Mathf.Clamp(b.size.x / b.size.y, 0.33f, 2.4f);', 1)

# 2. hidden-state clickable hint + hide button
old = '            if (!_show) return;'
new = ('            if (!_show)\n'
       '            {\n'
       '                if (GUI.Button(new Rect(8f, 8f, 150f, 26f), "Gallery (F9)")) _show = true;\n'
       '                return;\n'
       '            }')
assert old in src
src = src.replace(old, new, 1)

old = '            GUI.Label(new Rect(8, 6, PANEL_W - 16, 22), "ThornSin Gallery");'
new = ('            GUI.Label(new Rect(8, 6, PANEL_W - 40, 22), "ThornSin Gallery");\n'
       '            if (GUI.Button(new Rect(PANEL_W - 30, 6, 22, 22), "x")) { _show = false; return; }')
assert old in src
src = src.replace(old, new, 1)

# 3. drop per-load camera diag noise
old = '                        Diag("cam.bounds", "c=" + b.center.x.ToString("0.0") + "," + b.center.y.ToString("0.0") + " s=" + b.size.x.ToString("0.0") + "x" + b.size.y.ToString("0.0") + " size=" + size.ToString("0.00"));\n'
assert old in src
src = src.replace(old, '', 1)

# 4. start hidden unless automated mode
old = '        private bool _show = true;'
new = '        private bool _show;'
assert old in src
src = src.replace(old, new, 1)

old = '            _texWhite = new Texture2D(1, 1, TextureFormat.RGBA32, false);'
new = ('            _show = _onlyIdx >= 0 || _testMode;\n'
       '            _texWhite = new Texture2D(1, 1, TextureFormat.RGBA32, false);')
assert old in src
src = src.replace(old, new, 1)

open(p, 'w', encoding='utf-8', newline='\n').write(src)
print('ui polish patch ok')
