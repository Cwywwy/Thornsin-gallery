# -*- coding: utf-8 -*-
import io
p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = open(p, encoding="utf-8").read()

# 1) viewer border + screen diag in DrawGui
old = """            if (_rt != null && _sa != null)
            {
                float boxW = Screen.width - 2 * PANEL_W - 24f;
                float boxH = Screen.height - 60f;
                float side = Mathf.Max(64f, Mathf.Min(boxW, boxH));
                var img = new Rect(PANEL_W + (Screen.width - 2 * PANEL_W - side) / 2f, 30f, side, side);
                GUI.DrawTexture(img, _rt, ScaleMode.ScaleToFit);
            }"""
new = """            if (!_dbgScreen)
            {
                _dbgScreen = true;
                Diag("screen", Screen.width + "x" + Screen.height + " dpi=" + Screen.dpi);
            }
            if (_rt != null && _sa != null)
            {
                float boxW = Screen.width - 2 * PANEL_W - 24f;
                float boxH = Screen.height - 60f;
                float side = Mathf.Max(64f, Mathf.Min(boxW, boxH));
                var img = new Rect(PANEL_W + (Screen.width - 2 * PANEL_W - side) / 2f, 30f, side, side);
                GUI.DrawTexture(img, _rt, ScaleMode.ScaleToFit);
                // 测试期品红边框，标记 viewer 实际矩形
                var oldc = GUI.color;
                GUI.color = new Color(1f, 0f, 1f, 1f);
                GUI.DrawTexture(new Rect(img.x, img.y, img.width, 3f), _texWhite);
                GUI.DrawTexture(new Rect(img.x, img.yMax - 3f, img.width, 3f), _texWhite);
                GUI.DrawTexture(new Rect(img.x, img.y, 3f, img.height), _texWhite);
                GUI.DrawTexture(new Rect(img.xMax - 3f, img.y, 3f, img.height), _texWhite);
                GUI.color = oldc;
            }"""
assert old in s, "drawgui pattern"
s = s.replace(old, new)

# 2) fields
old = """        private RTPair _rtc;"""
if old not in s:
    old = None
assert old is None

old2 = """        private bool _hasPending;"""
new2 = """        private bool _hasPending;
        private bool _dbgScreen;
        private bool _rtProbed;"""
assert old2 in s, "field pattern"
s = s.replace(old2, new2)

# 3) probe RT in Update after load
old3 = """                HandleKeys();
                CheckLoad();
                if (TEST_AUTO_LOAD && !_autoDone && Time.realtimeSinceStartup > 6f && _groups[0].Count > 0)"""
new3 = """                HandleKeys();
                CheckLoad();
                if (_rt != null && _sa != null && !_rtProbed && Time.realtimeSinceStartup > 20f)
                {
                    _rtProbed = true;
                    ProbeRT();
                }
                if (TEST_AUTO_LOAD && !_autoDone && Time.realtimeSinceStartup > 6f && _groups[0].Count > 0)"""
assert old3 in s, "update pattern"
s = s.replace(old3, new3)

# 4) ProbeRT method before DrawGui
old4 = """        private void DrawGui()"""
new4 = """        private void ProbeRT()
        {
            try
            {
                var prev = RenderTexture.active;
                RenderTexture.active = _rt;
                var tex = new Texture2D(48, 48, TextureFormat.RGBA32, false);
                tex.ReadPixels(new Rect(_rt.width / 2 - 24, _rt.height / 2 - 24, 48, 48), 0, 0);
                tex.Apply();
                RenderTexture.active = prev;
                float maxb = 0f, avg = 0f;
                Color maxc = Color.black;
                for (int y = 0; y < 48; y += 6)
                {
                    for (int x = 0; x < 48; x += 6)
                    {
                        var c = tex.GetPixel(x, y);
                        float b = c.r + c.g + c.b;
                        avg += b;
                        if (b > maxb) { maxb = b; maxc = c; }
                    }
                }
                avg /= 64f;
                Diag("rtpix", "max=" + maxb.ToString("0.00") + " avg=" + avg.ToString("0.00") + " col=" + maxc.r.ToString("0.00") + "," + maxc.g.ToString("0.00") + "," + maxc.b.ToString("0.00"));
                Object.Destroy(tex);
            }
            catch (System.Exception e)
            {
                Diag("rtpix.ERR", Ex(e));
            }
        }

        private void DrawGui()"""
assert old4 in s, "probemet pattern"
s = s.replace(old4, new4, 1)

# 5) camera/renderer diagnostics after materials
old5 = """            Stage(76, "camera");"""
new5 = """            try
                {
                    var mr = _spineGo.GetComponent<MeshRenderer>();
                    var mf = _spineGo.GetComponent<MeshFilter>();
                    string mtex = "-";
                    if (mr != null && mr.sharedMaterial != null && mr.sharedMaterial.mainTexture != null) mtex = mr.sharedMaterial.mainTexture.name;
                    Diag("rend", "mat=" + mtex + " mesh=" + (mf != null && mf.mesh != null ? mf.mesh.vertexCount.ToString() : "0") + " bnd=" + (mr != null ? mr.bounds.size.ToString() : "-") + " camY=" + (_cam != null ? _cam.transform.position.y.ToString("0.0") : "-") + " size=" + _baseSize.ToString("0.0"));
                }
                catch (System.Exception e) { Diag("rend.ERR", Ex(e)); }
                Stage(76, "camera");"""
assert old5 in s, "stage76 pattern"
s = s.replace(old5, new5)

open(p, "w", encoding="utf-8").write(s)
print("patched diag additions")
