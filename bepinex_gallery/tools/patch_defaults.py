import io, sys
p = r'D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs'
src = open(p, encoding='utf-8').read()
lines = src.split('\n')

# remove leftover _evtN field
kept = [l for l in lines if l.strip() != 'private int _evtN;']
src = '\n'.join(kept)

# default animation + skin selection
old = '                if (_animNames.Count > 0) PlayAnim(_animNames[0]);'
new = ('                if (_animNames.Count > 0) PlayAnim(PickDefaultAnim());\n'
       '                if (_skinNames.Contains("skin/base")) SetSkin("skin/base");')
assert old in src, 'anim-start anchor missing'
src = src.replace(old, new, 1)

# add PickDefaultAnim helper before StopAnim
old = '        private void StopAnim()'
new = ('        private string PickDefaultAnim()\n'
       '        {\n'
       '            string[] prefs = { "idle", "mix_normal", "normal_idle", "idle_birth", "run" };\n'
       '            for (int pIdx = 0; pIdx < prefs.Length; pIdx++)\n'
       '            {\n'
       '                for (int i = 0; i < _animNames.Count; i++)\n'
       '                {\n'
       '                    if (string.Equals(_animNames[i], prefs[pIdx], System.StringComparison.OrdinalIgnoreCase)) return _animNames[i];\n'
       '                }\n'
       '            }\n'
       '            for (int i = 0; i < _animNames.Count; i++)\n'
       '            {\n'
       '                string n = _animNames[i];\n'
       '                if (n.Length > 1 && !char.IsDigit(n[0]) && !n.StartsWith("test")) return n;\n'
       '            }\n'
       '            return _animNames[0];\n'
       '        }\n'
       '\n'
       '        private void StopAnim()')
assert old in src, 'StopAnim anchor missing'
src = src.replace(old, new, 1)

open(p, 'w', encoding='utf-8', newline='\n').write(src)
print('patched defaults v3')
