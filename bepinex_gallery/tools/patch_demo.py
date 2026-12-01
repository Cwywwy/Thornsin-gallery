import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

# 1) fields
anchor = "private bool _soundProbeDone;"
assert anchor in s
fields = (
    "private bool _soundProbeDone;\n"
    "        private bool _demoMode;\n"
    "        private readonly System.Collections.Generic.List<string> _demoSeq = new System.Collections.Generic.List<string>();\n"
    "        private int _demoIdx = -1;\n"
    "        private float _demoSpeed = 1f;\n"
    "        private float _demoUntil;\n"
    "        private string _demoLabel;"
)
s = s.replace(anchor, fields, 1)

# 2) call UpdateDemo in Update
old = "                CheckLoad();"
assert old in s
s = s.replace(old, "                CheckLoad();\n                UpdateDemo();", 1)

# 3) keys: G 演示、F 速度
oldk = "            if (kb.zKey.wasPressedThisFrame)"
assert oldk in s
addk = (
    "            if (kb.gKey.wasPressedThisFrame) ToggleDemo();\n"
    "            if (kb.fKey.wasPressedThisFrame && _demoMode) CycleDemoSpeed();\n"
)
s = s.replace(oldk, addk + oldk, 1)

# 4) demo methods before PlayAnim
oldp = "        private void PlayAnim(string a)"
assert oldp in s
methods = '''        private void ToggleDemo()
        {
            if (_sa == null || _animNames == null || _animNames.Count == 0) return;
            _demoMode = !_demoMode;
            if (_demoMode)
            {
                BuildDemoSeq();
                _demoIdx = -1;
                DemoNext();
                _log.LogInfo("demo on, seq=" + _demoSeq.Count);
            }
            else
            {
                if (_sa != null) _sa.timeScale = 1f;
                PlayAnim(PickDefaultAnim());
                _log.LogInfo("demo off");
            }
        }

        private void BuildDemoSeq()
        {
            _demoSeq.Clear();
            string[] keys = { "attack", "skill", "combo", "dash", "run", "hit", "hurt", "idle" };
            for (int k = 0; k < keys.Length; k++)
            {
                for (int i = 0; i < _animNames.Count && _demoSeq.Count < 24; i++)
                {
                    string n = _animNames[i];
                    if (n == null || n.StartsWith("test")) continue;
                    if (n.ToLowerInvariant().Contains(keys[k]) && !_demoSeq.Contains(n)) _demoSeq.Add(n);
                }
            }
            if (_demoSeq.Count == 0)
            {
                for (int i = 0; i < _animNames.Count && _demoSeq.Count < 12; i++) _demoSeq.Add(_animNames[i]);
            }
        }

        private void DemoNext()
        {
            if (_sa == null || _demoSeq.Count == 0) return;
            _demoIdx = (_demoIdx + 1) % _demoSeq.Count;
            string a = _demoSeq[_demoIdx];
            try
            {
                _sa.timeScale = _demoSpeed;
                _sa.AnimationState.ClearTracks();
                _sa.AnimationState.SetAnimation(0, a, false);
                _playing = a;
                _demoLabel = a;
                float dur = 0.6f;
                Spine.Animation anim = _sd != null ? _sd.FindAnimation(a) : null;
                if (anim != null && anim.Duration > 0.05f) dur = anim.Duration;
                _demoUntil = Time.time + dur / Mathf.Max(0.1f, _demoSpeed);
            }
            catch (System.Exception e) { Diag("demo.ERR", Ex(e)); }
        }

        private void UpdateDemo()
        {
            if (!_demoMode || _sa == null) return;
            if (Time.time >= _demoUntil) DemoNext();
        }

        private void CycleDemoSpeed()
        {
            _demoSpeed = _demoSpeed >= 2f ? 0.5f : (_demoSpeed >= 1.5f ? 2f : (_demoSpeed >= 1f ? 1.5f : 1f));
            if (_sa != null) _sa.timeScale = _demoSpeed;
            Diag("demo.speed", _demoSpeed.ToString("0.0"));
        }

'''
s = s.replace(oldp, methods + oldp, 1)

# 5) HUD overlay after viewer title label
oldl = '                GUI.Label(new Rect(img.x + 10f, img.y + 6f, img.width - 20f, 22f), _currentTitle + (_playing != null ? "  |  " + _playing : ""));'
assert oldl in s
newl = oldl + '''
                if (_demoMode)
                {
                    var oldd = GUI.color;
                    GUI.color = new Color(0.9f, 1f, 0.6f, 1f);
                    GUI.Label(new Rect(img.x + 10f, img.y + 28f, img.width - 20f, 22f), "DEMO " + (_demoIdx + 1) + "/" + _demoSeq.Count + "  " + (_demoLabel ?? "-") + "  " + _demoSpeed.ToString("0.0") + "x   [G] 退出  [F] 速度");
                    GUI.color = oldd;
                }'''
s = s.replace(oldl, newl, 1)

# 6) LoadGroup: 进入新组时退出 demo
oldc = "        private void CheckLoad()"
assert oldc in s
s = s.replace(oldc, "        private void CheckLoad()", 1)
oldg = "        private void LoadGroup(int gi)"
assert oldg in s
s = s.replace(oldg, "        private void LoadGroup(int gi)\n        {\n            _demoMode = false;", 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("demo mode patched")
