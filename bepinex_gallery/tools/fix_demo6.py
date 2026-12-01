import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

assert "private void BuildDemoSeq()" not in s
anchor = "        private void DemoNext()"
assert anchor in s
method = """        private void BuildDemoSeq()
        {
            _demoSeq.Clear();
            if (_animNames == null || _animNames.Count == 0) return;
            string[] keys = { "attack", "skill", "combo", "dash", "run", "hurt", "hit", "idle" };
            foreach (var k in keys)
            {
                for (int i = 0; i < _animNames.Count; i++)
                {
                    string n = _animNames[i];
                    if (string.IsNullOrEmpty(n)) continue;
                    if (n.ToLower().IndexOf(k) < 0) continue;
                    if (_demoSeq.Contains(n)) continue;
                    _demoSeq.Add(n);
                    if (_demoSeq.Count >= 24) return;
                }
            }
            if (_demoSeq.Count == 0) _demoSeq.Add(_animNames[0]);
        }

"""
s = s.replace(anchor, method + anchor, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("BuildDemoSeq restored")
