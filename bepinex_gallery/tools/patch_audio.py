# patch_audio.py | dsh-agent | bepinex_gallery | add 4th Audio tab wired to GalleryAudio
import io

P = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(P, encoding="utf-8").read()

def rep(old, new, n=1):
    global s
    assert old in s, "missing anchor: " + old[:60]
    s = s.replace(old, new, n)

# 0) drop stray debug marker line
rep("Paint(new Rect(0f, 0f, 40f, 40f), new Color(1f, 0f, 0f, 1f));\n", "")

# 1) cats + sel + audio fields
rep('        private static readonly string[] CATS = { "CG", "Player", "Enemy" };',
    '        private static readonly string[] CATS = { "CG", "Player", "Enemy", "Audio" };')
rep("        private readonly int[] _sel = new int[3] { -1, -1, -1 };",
    "        private readonly int[] _sel = new int[3] { -1, -1, -1 };\n        private int _audioKind;\n        private int _audioPage;")

# 2) audio init in Awake
rep("            _log = BepInEx.Logging.Logger.CreateLogSource(\"ThornSinGallery.Gallery\");",
    "            _log = BepInEx.Logging.Logger.CreateLogSource(\"ThornSinGallery.Gallery\");\n            try { GalleryAudio.Init(); } catch (System.Exception e) { Diag(\"audio.init.ERR\", Ex(e)); }")

# 3) tab row: 4 tabs
rep("""            for (int k = 0; k < 3; k++)
            {
                var r = new Rect(8 + k * 100, 30, 96, 24);
                var old = GUI.color;
                if (_cat == k) GUI.color = new Color(1f, 1f, 0.45f, 1f);
                if (GUI.Button(r, CATS[k])) SetCat(k);
                GUI.color = old;
            }""",
"""            for (int k = 0; k < CATS.Length; k++)
            {
                var r = new Rect(8 + k * 78, 30, 74, 24);
                var old = GUI.color;
                if (_cat == k) GUI.color = new Color(1f, 1f, 0.45f, 1f);
                if (GUI.Button(r, CATS[k])) SetCat(k);
                GUI.color = old;
            }""")

# 4) list switch
rep("            DrawGroupList();", "            if (_cat < 3) DrawGroupList(); else DrawAudioPanel();")

# 5) SetCat guard
rep("""        private void SetCat(int c)
        {
            _cat = c;
            _groupPage = 0;
        }""",
"""        private void SetCat(int c)
        {
            _cat = Mathf.Clamp(c, 0, CATS.Length - 1);
            _groupPage = 0;
            _audioPage = 0;
        }""")

# 6) guard MoveSel for audio tab
rep("""            var items = _groups[_cat];
            if (items.Count == 0) return;""",
"""            if (_cat >= 3) return;
            var items = _groups[_cat];
            if (items.Count == 0) return;""")

# 7) keys: mute/stop, audio paging
rep("""            if (kb.minusKey.wasPressedThisFrame) _uiScale = Mathf.Max(0.6f, _uiScale - 0.1f);
            if (kb.equalsKey.wasPressedThisFrame) _uiScale = Mathf.Min(2f, _uiScale + 0.1f);""",
"""            if (kb.minusKey.wasPressedThisFrame) _uiScale = Mathf.Max(0.6f, _uiScale - 0.1f);
            if (kb.equalsKey.wasPressedThisFrame) _uiScale = Mathf.Min(2f, _uiScale + 0.1f);
            if (kb.mKey.wasPressedThisFrame)
            {
                var ga = GalleryAudio.Instance;
                if (ga != null)
                {
                    ga.Muted = !ga.Muted;
                    if (ga.Muted) ga.Stop();
                    _log.LogInfo("audio muted=" + ga.Muted);
                }
            }
            if (kb.kKey.wasPressedThisFrame && GalleryAudio.Instance != null) GalleryAudio.Instance.Stop();
            if (_cat >= 3)
            {
                if (kb.pageDownKey.wasPressedThisFrame) _audioPage++;
                if (kb.pageUpKey.wasPressedThisFrame) _audioPage--;
            }""")

# 8) autoplay music after a group loads
rep('                _log.LogInfo("loaded ok, anims=" + _animNames.Count + " skins=" + _skinNames.Count);',
    '                _log.LogInfo("loaded ok, anims=" + _animNames.Count + " skins=" + _skinNames.Count);\n                try\n                {\n                    if (GalleryAudio.Instance != null)\n                    {\n                        string mpath = GalleryAudio.MusicFor(GalleryData.NAMES[_loadGidx]);\n                        if (!string.IsNullOrEmpty(mpath)) GalleryAudio.Instance.PlayMusic(mpath);\n                    }\n                }\n                catch (System.Exception e) { Diag("audio.music.ERR", Ex(e)); }')

# 9) audio panel renderer before DrawGroupList
rep("        private void DrawGroupList()",
"""        private void DrawAudioPanel()
        {
            if (GalleryAudio.Instance == null)
            {
                GUI.Label(new Rect(8, 90, PANEL_W - 16, 22), "audio not ready");
                return;
            }
            string[] kinds = { "Music", "Voice", "SFX" };
            for (int k = 0; k < kinds.Length; k++)
            {
                var r = new Rect(8 + k * 100, 62, 96, 22);
                var oldk = GUI.color;
                if (_audioKind == k) GUI.color = new Color(1f, 1f, 0.45f, 1f);
                if (GUI.Button(r, kinds[k])) { _audioKind = k; _audioPage = 0; }
                GUI.color = oldk;
            }
            string kind = _audioKind == 0 ? "mus" : (_audioKind == 1 ? "voc" : "sfx");
            string[] files = GalleryAudio.List(kind);
            float contentH = _vh - 160f;
            int rows = Mathf.Max(3, (int)(contentH / ROW_H));
            int pages = Mathf.Max(1, (files.Length + rows - 1) / rows);
            _audioPage = Mathf.Clamp(_audioPage, 0, pages - 1);
            int start = _audioPage * rows;
            int end = Mathf.Min(start + rows, files.Length);
            for (int i = start; i < end; i++)
            {
                string label = System.IO.Path.GetFileNameWithoutExtension(files[i]);
                var r = new Rect(8, 92 + (i - start) * ROW_H, PANEL_W - 16, ROW_H - 2);
                if (GUI.Button(r, label))
                {
                    if (_audioKind == 0) GalleryAudio.Instance.PlayMusic(files[i]);
                    else GalleryAudio.Instance.PlayEffect(files[i]);
                }
            }
            float py = _vh - 34f;
            if (GUI.Button(new Rect(8, py, 90, 24), "Prev")) _audioPage--;
            GUI.Label(new Rect(104, py + 2, 110, 24), (_audioPage + 1) + "/" + pages);
            if (GUI.Button(new Rect(PANEL_W - 98, py, 90, 24), "Next")) _audioPage++;
            GUI.Label(new Rect(8, py - 26, PANEL_W - 16, 22), "now: " + (GalleryAudio.Instance.CurrentMusic == "" ? "-" : GalleryAudio.Instance.CurrentMusic));
        }

        private void DrawGroupList()""")

io.open(P, "w", encoding="utf-8", newline="\n").write(s)
print("audio patch applied")
