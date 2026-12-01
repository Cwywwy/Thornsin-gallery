import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryAudio.cs"
s = io.open(p, encoding="utf-8").read()

if "public void PlayNamed" not in s:
    anchor = "        public void PlayEffect(string path)"
    assert anchor in s, "PlayEffect anchor"
    method = """        public void PlayNamed(string mustContain, string kind)
        {
            try
            {
                if (string.IsNullOrEmpty(mustContain)) return;
                string[] files = List(string.IsNullOrEmpty(kind) ? "sfx" : kind);
                if (files == null || files.Length == 0) return;
                string hit = null;
                string needle = mustContain.ToLower();
                for (int i = 0; i < files.Length; i++)
                {
                    string f = files[i];
                    if (f == null) continue;
                    string low = f.ToLower();
                    if (low.IndexOf(needle) >= 0) { hit = f; break; }
                }
                if (hit == null) return;
                PlayEffect(hit);
                Note("sfx.play " + hit);
            }
            catch { }
        }

"""
    s = s.replace(anchor, method + anchor, 1)
    io.open(p, "w", encoding="utf-8", newline="\n").write(s)
    print("PlayNamed added")
else:
    print("PlayNamed already present")
