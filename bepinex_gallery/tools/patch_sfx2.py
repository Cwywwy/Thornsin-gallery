import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

old = (
    "                _sa.AnimationState.SetAnimation(0, a, true);\n"
    "                _playing = a;"
)
assert old in s, "playanim anchor"
new = (
    "                _sa.AnimationState.SetAnimation(0, a, true);\n"
    "                _playing = a;\n"
    "                PlayHeuristicSfx(a);"
)
s = s.replace(old, new, 1)

anchor = "        private string PickDefaultAnim()"
assert anchor in s, "pick anchor"
method = """        private void PlayHeuristicSfx(string animName)
        {
            try
            {
                if (string.IsNullOrEmpty(animName) || GalleryAudio.Instance == null) return;
                string n = animName.ToLower();
                if (n.IndexOf("attack") >= 0) GalleryAudio.Instance.PlayNamed("attack", "sfx");
                else if (n.IndexOf("skill") >= 0) GalleryAudio.Instance.PlayNamed("skill", "sfx");
                else if (n.IndexOf("dash") >= 0) GalleryAudio.Instance.PlayNamed("dash", "sfx");
                else if (n.IndexOf("hit") >= 0 || n.IndexOf("hurt") >= 0) GalleryAudio.Instance.PlayNamed("hit", "sfx");
                else if (n.IndexOf("step") >= 0 || n.IndexOf("foot") >= 0) GalleryAudio.Instance.PlayNamed("footstep", "sfx");
            }
            catch { }
        }

"""
s = s.replace(anchor, method + anchor, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("heuristic sfx wired")
