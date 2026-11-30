import io, sys
p = r'D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs'
src = open(p, encoding='utf-8').read()
lines = src.split('\n')

# 1. strip debug-only lines
drop_needles = [
    'try { var ev = UnityEngine.Event.current;',
    'Diag("viewer.enter"',
    'Paint(new Rect(img.x, img.y, img.width, 2f)',
    'Paint(new Rect(img.x, img.yMax - 2f',
    'Paint(new Rect(img.x, img.y, 2f, img.height)',
    'Paint(new Rect(img.xMax - 2f',
]
kept = [l for l in lines if not any(n in l for n in drop_needles)]
src = '\n'.join(kept)

# 2. keyboard paging
old = '            if (kb.zKey.wasPressedThisFrame) FitView();'
new = ('            if (kb.zKey.wasPressedThisFrame) FitView();\n'
       '            if (kb.pageDownKey.wasPressedThisFrame) _groupPage++;\n'
       '            if (kb.pageUpKey.wasPressedThisFrame) _groupPage--;')
assert old in src
src = src.replace(old, new, 1)

# 3. fields for single-group mode
old = '        private int _stage;'
new = ('        private int _stage;\n'
       '        private int _onlyIdx = -1;\n'
       '        private bool _onlyDone;')
assert old in src
src = src.replace(old, new, 1)

# 4. env parse in Awake (after the TEST_ALL try/catch)
old = ('            try { _testMode = System.Environment.GetEnvironmentVariable("GALLERY_TEST_ALL") == "1"; }\n'
       '            catch { _testMode = false; }')
new = (old + '\n'
       '            try\n'
       '            {\n'
       '                string only = System.Environment.GetEnvironmentVariable("GALLERY_ONLY");\n'
       '                int oi;\n'
       '                if (!string.IsNullOrEmpty(only) && int.TryParse(only, out oi) && oi >= 0 && oi < GalleryData.Count) _onlyIdx = oi;\n'
       '            }\n'
       '            catch { _onlyIdx = -1; }')
assert old in src
src = src.replace(old, new, 1)

# 5. GALLERY_ONLY driver + suppress auto load in that mode
old = '                if (TEST_AUTO_LOAD && !_autoDone && Time.realtimeSinceStartup > 6f && _groups[0].Count > 0)'
new = ('                if (_onlyIdx >= 0 && !_onlyDone && Time.realtimeSinceStartup > 6f)\n'
       '                {\n'
       '                    _onlyDone = true;\n'
       '                    string oc = GalleryData.CATEGORIES[_onlyIdx];\n'
       '                    _cat = oc == "CG" ? 0 : (oc == "Player" ? 1 : 2);\n'
       '                    _sel[_cat] = _onlyIdx;\n'
       '                    _log.LogInfo("only load: " + GalleryData.NAMES[_onlyIdx]);\n'
       '                    LoadGroup(_onlyIdx);\n'
       '                }\n'
       '                if (TEST_AUTO_LOAD && !_testMode && _onlyIdx < 0 && !_autoDone && Time.realtimeSinceStartup > 6f && _groups[0].Count > 0)')
assert old in src
src = src.replace(old, new, 1)

# 6. skin switch log
old = '                _currentSkin = s;'
new = '                _currentSkin = s;\n                _log.LogInfo("skin -> " + s);'
assert old in src
src = src.replace(old, new, 1)

open(p, 'w', encoding='utf-8', newline='\n').write(src)
print('patched clean v2')
