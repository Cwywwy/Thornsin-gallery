import sys
p = r'D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs'
src = open(p, encoding='utf-8').read()

# 1. rt size fields
old = '        private RenderTexture _rt;'
new = ('        private RenderTexture _rt;\n'
       '        private int _rtW = 1024, _rtH = 1024;\n'
       '        private float _rtAsp = 1f;')
assert old in src
src = src.replace(old, new, 1)

# 2. CreateRenderCamera: aspect-aware placeholder
old = '            var rt = new RenderTexture(1024, 1024, 24);\n            cam.targetTexture = rt;'
new = ('            _rtW = 1024; _rtH = 1024; _rtAsp = 1f;\n'
       '            var rt = new RenderTexture(_rtW, _rtH, 24);\n'
       '            cam.targetTexture = rt;')
assert old in src
src = src.replace(old, new, 1)

# 3. PlaceCamera: recreate RT by bounds aspect and fit both dimensions
old = ('                        pos = new Vector3(b.center.x, b.center.y, b.center.z - 10f);\n'
       '                        size = Mathf.Max(0.05f, Mathf.Max(b.size.x, b.size.y) * 0.6f);')
new = ('                        pos = new Vector3(b.center.x, b.center.y, b.center.z - 10f);\n'
       '                        float asp = Mathf.Clamp(b.size.x / b.size.y, 0.55f, 2.0f);\n'
       '                        if (_rt == null || Mathf.Abs(asp - _rtAsp) > 0.01f)\n'
       '                        {\n'
       '                            _rtAsp = asp;\n'
       '                            _rtH = 1024;\n'
       '                            _rtW = Mathf.Clamp(Mathf.RoundToInt(1024f * asp), 512, 2048);\n'
       '                            if (_rt != null) { try { _rt.Release(); } catch { } }\n'
       '                            _rt = new RenderTexture(_rtW, _rtH, 24);\n'
       '                            _cam.targetTexture = _rt;\n'
       '                        }\n'
       '                        size = Mathf.Max(0.05f, Mathf.Max(b.size.y * 0.55f, b.size.x * 0.55f / _rtAsp));')
assert old in src
src = src.replace(old, new, 1)

# 4. DrawGui viewer: aspect-correct rectangle
old = ('                float boxW = _guiW - 2 * PANEL_W - 24f;\n'
       '                float boxH = _guiH - 60f;\n'
       '                float side = Mathf.Max(64f, Mathf.Min(boxW, boxH));\n'
       '                var img = new Rect(PANEL_W + (_guiW - 2 * PANEL_W - side) / 2f, 30f, side, side);')
new = ('                float boxW = _guiW - 2 * PANEL_W - 24f;\n'
       '                float boxH = _guiH - 60f;\n'
       '                float vw = boxW, vh = boxW / _rtAsp;\n'
       '                if (vh > boxH) { vh = boxH; vw = boxH * _rtAsp; }\n'
       '                vw = Mathf.Max(64f, vw); vh = Mathf.Max(64f, vh);\n'
       '                var img = new Rect(PANEL_W + (boxW - vw) / 2f + 12f, 30f + (boxH - vh) / 2f, vw, vh);')
assert old in src
src = src.replace(old, new, 1)

# 5. refit after initial animation so bounds reflect the actual pose
old = '                if (_animNames.Count > 0) PlayAnim(PickDefaultAnim());'
new = '                if (_animNames.Count > 0) { PlayAnim(PickDefaultAnim()); _refitAt = Time.frameCount + 3; }'
assert old in src
src = src.replace(old, new, 1)

open(p, 'w', encoding='utf-8', newline='\n').write(src)
print('aspect patch ok')
