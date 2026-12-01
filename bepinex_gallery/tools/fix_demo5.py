import io
import re

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

start = s.index("        private void ToggleDemo()")
end = s.index("        private void DemoNext()")
block = s[start:end]

new_block = """        private void ToggleDemo()
        {
            if (_sa == null || _animNames == null || _animNames.Count == 0) return;
            _demoMode = !_demoMode;
            if (_demoMode)
            {
                BuildDemoSeq();
                _demoIdx = -1;
                var mr0 = _sa != null ? _sa.GetComponent<MeshRenderer>() : null;
                if (mr0 != null)
                {
                    var bb = mr0.bounds;
                    _demoSize = Mathf.Max(0.1f, Mathf.Max(bb.size.x, bb.size.y));
                    _demoCx = bb.center.x;
                    _demoCy = bb.center.y;
                }
                FitView();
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

"""

s = s[:start] + new_block + s[end:]
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ToggleDemo rewritten")
