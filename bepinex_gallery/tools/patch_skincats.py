# patch_skincats.py | dsh-agent | bepinex_gallery | category-based layered skin selection
import io, sys

P = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
src = io.open(P, encoding="utf-8").read()
orig = src

# 1) fields
old = """        private List<string> _animNames;
        private List<string> _skinNames;"""
new = """        private List<string> _animNames;
        private List<string> _skinNames;
        private readonly List<string> _skinCatOrder = new List<string>();
        private readonly Dictionary<string, List<string>> _skinCats = new Dictionary<string, List<string>>();
        private readonly Dictionary<string, string> _skinPick = new Dictionary<string, string>();
        private string _skinFocus;"""
assert old in src, "fields"
src = src.replace(old, new, 1)

# 2) StepSkin -> category cycling
old = """        private void StepSkin(int d)
        {
            if (_skinNames == null || _skinNames.Count == 0 || _sa == null) return;
            int idx = 0;
            try
            {
                var sk = _sa.Skeleton;
                if (sk != null && sk.Skin != null) idx = Mathf.Max(0, _skinNames.IndexOf(sk.Skin.Name));
            }
            catch (System.Exception e)
            {
                Diag("skin.current.ERR", Ex(e));
            }
            idx = (idx + d + _skinNames.Count) % _skinNames.Count;
            SetSkin(_skinNames[idx]);
        }"""
new = """        private void StepSkin(int d)
        {
            if (_skinCatOrder.Count == 0 || _sa == null) return;
            string cat = _skinFocus;
            if (string.IsNullOrEmpty(cat) || !_skinCats.ContainsKey(cat)) cat = _skinCatOrder[0];
            StepSkinCat(cat, d);
        }

        private void StepSkinCat(string cat, int d)
        {
            if (_sa == null || !_skinCats.ContainsKey(cat)) return;
            var opts = _skinCats[cat];
            if (opts.Count == 0) return;
            string cur;
            _skinPick.TryGetValue(cat, out cur);
            int idx = cur == null ? 0 : Mathf.Max(0, opts.IndexOf(cur));
            idx = (idx + d + opts.Count) % opts.Count;
            _skinPick[cat] = opts[idx];
            _skinFocus = cat;
            ApplySkinSel();
        }"""
assert old in src, "stepskin"
src = src.replace(old, new, 1)

# 3) build categories after skin list collected
old = """                if (_skinNames.Count == 0 && sd.DefaultSkin != null && sd.DefaultSkin.Name != null)
                {
                    _skinNames.Add(sd.DefaultSkin.Name);
                }"""
new = """                if (_skinNames.Count == 0 && sd.DefaultSkin != null && sd.DefaultSkin.Name != null)
                {
                    _skinNames.Add(sd.DefaultSkin.Name);
                }
                BuildSkinCats();"""
assert old in src, "buildcats"
src = src.replace(old, new, 1)

# 4) initial apply
old = '                if (_skinNames.Contains("_fullskin/_origin")) SetSkin("_fullskin/_origin");'
new = "                if (_skinNames.Count > 0) ApplySkinSel();"
assert old in src, "init skin"
src = src.replace(old, new, 1)

# 5) category rows UI replacing flat list
old = """            float skinTop = apy + 34f;
            GUI.Label(new Rect(x + 8, skinTop, PANEL_W - 16, 22), "skins");
            skinTop += 24f;
            float skinH = _guiH - skinTop - 96f;
            int skinRows = Mathf.Max(2, (int)(skinH / ROW_H));
            int skinPages = Mathf.Max(1, (_skinNames.Count + skinRows - 1) / skinRows);
            _skinPage = Mathf.Clamp(_skinPage, 0, skinPages - 1);
            int sStart = _skinPage * skinRows;
            int sEnd = Mathf.Min(sStart + skinRows, _skinNames.Count);
            for (int i = sStart; i < sEnd; i++)
            {
                string s = _skinNames[i];
                var r = new Rect(x + 8, skinTop + (i - sStart) * ROW_H, PANEL_W - 16, ROW_H - 2);
                var old = GUI.color;
                if (_currentSkin != null && _currentSkin == s) GUI.color = new Color(1f, 1f, 0.45f, 1f);
                if (GUI.Button(r, s)) SetSkin(s);
                GUI.color = old;
            }
            float spy = skinTop + skinRows * ROW_H + 2f;
            if (GUI.Button(new Rect(x + 8, spy, 90, 24), "<")) { _skinPage--; }
            GUI.Label(new Rect(x + 104, spy + 2, 110, 24), (_skinPage + 1) + "/" + skinPages);
            if (GUI.Button(new Rect(x + PANEL_W - 98, spy, 90, 24), ">")) { _skinPage++; }"""
new = """            float skinTop = apy + 34f;
            GUI.Label(new Rect(x + 8, skinTop, PANEL_W - 16, 22), "skins (click = next)");
            skinTop += 24f;
            int catRows = Mathf.Max(2, (int)((_guiH - skinTop - 96f) / ROW_H));
            int cCount = Mathf.Min(_skinCatOrder.Count, catRows);
            for (int i = 0; i < cCount; i++)
            {
                string cat = _skinCatOrder[i];
                string pick;
                _skinPick.TryGetValue(cat, out pick);
                var r = new Rect(x + 8, skinTop + i * ROW_H, PANEL_W - 16, ROW_H - 2);
                var old = GUI.color;
                if (_skinFocus == cat) GUI.color = new Color(1f, 1f, 0.45f, 1f);
                if (GUI.Button(r, cat + ": " + (pick == null ? "-" : pick))) StepSkinCat(cat, 1);
                GUI.color = old;
            }"""
assert old in src, "skin ui"
src = src.replace(old, new, 1)

# 6) add BuildSkinCats + ApplySkinSel helpers before FitView
old = """        private void FitView()"""
new = """        private void BuildSkinCats()
        {
            _skinCatOrder.Clear();
            _skinCats.Clear();
            _skinPick.Clear();
            _skinFocus = null;
            if (_skinNames == null) return;
            for (int i = 0; i < _skinNames.Count; i++)
            {
                string s = _skinNames[i];
                int slash = s.IndexOf('/');
                if (slash <= 0) continue;
                string cat = s.Substring(0, slash);
                string opt = s.Substring(slash + 1);
                List<string> opts;
                if (!_skinCats.TryGetValue(cat, out opts))
                {
                    opts = new List<string>();
                    _skinCats[cat] = opts;
                    _skinCatOrder.Add(cat);
                }
                opts.Add(opt);
            }
            for (int c = 0; c < _skinCatOrder.Count; c++)
            {
                var opts = _skinCats[_skinCatOrder[c]];
                string pick = null;
                for (int i = 0; i < opts.Count; i++) { if (opts[i] == "origin") { pick = "origin"; break; } }
                if (pick == null) for (int i = 0; i < opts.Count; i++) { if (opts[i] == "nude") { pick = "nude"; break; } }
                if (pick == null) pick = opts[0];
                _skinPick[_skinCatOrder[c]] = pick;
            }
        }

        private void ApplySkinSel()
        {
            if (_sa == null || _sd == null) return;
            try
            {
                var sk = _sa.Skeleton;
                var combo = new Skin("gallery.combo");
                var baseSkin = _sd.FindSkin("default");
                if (baseSkin != null) combo.AddSkin(baseSkin);
                var full = _sd.FindSkin("_fullskin/_origin");
                if (full != null) combo.AddSkin(full);
                int n = 0;
                for (int c = 0; c < _skinCatOrder.Count; c++)
                {
                    string cat = _skinCatOrder[c];
                    string pick;
                    if (!_skinPick.TryGetValue(cat, out pick) || string.IsNullOrEmpty(pick)) continue;
                    var part = _sd.FindSkin(cat + "/" + pick);
                    if (part != null) { combo.AddSkin(part); n++; }
                }
                sk.SetSkin(combo);
                sk.SetSlotsToSetupPose();
                _currentSkin = "combo";
                _refitAt = Time.frameCount + 2;
                _log.LogInfo("skins -> " + n + " categories + base");
            }
            catch (System.Exception e)
            {
                Diag("ApplySkinSel.ERR", Ex(e));
            }
        }

        private void FitView()"""
assert old in src, "helpers anchor"
src = src.replace(old, new, 1)

# 7) clear category state on release
old = """            _sd = null;
            _animNames = null;
            _skinNames = null;"""
new = """            _sd = null;
            _animNames = null;
            _skinNames = null;
            _skinCatOrder.Clear();
            _skinCats.Clear();
            _skinPick.Clear();
            _skinFocus = null;"""
assert old in src, "release"
src = src.replace(old, new, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(src)
print("patched, delta bytes:", len(src) - len(orig))
