# -*- coding: utf-8 -*-
# patch_fix2.py - 修复相机取景（按 MeshRenderer.bounds）/ RT 全图探针 / 面板不透明 / 品红边框 / viewer 执行日志
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

p = r'D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs'
s = open(p, encoding='utf-8').read()

def replace_range(start_marker, end_marker, new_text):
    global s
    i = s.index(start_marker)
    j = s.index(end_marker)
    s = s[:i] + new_text + s[j:]

# 1) ProbeRT → 全图 blit 探针
replace_range('private void ProbeRT()', 'private void DrawGui()', '''private void ProbeRT()
        {
            try
            {
                if (_rt == null) { Diag("rtpix", "no-rt"); return; }
                var tmp = new RenderTexture(64, 64, 0);
                Graphics.Blit(_rt, tmp);
                var prev = RenderTexture.active;
                RenderTexture.active = tmp;
                var tex = new Texture2D(64, 64, TextureFormat.RGBA32, false);
                tex.ReadPixels(new Rect(0, 0, 64, 64), 0, 0);
                tex.Apply();
                RenderTexture.active = prev;
                var cols = tex.GetPixels();
                float maxb = 0f, sum = 0f;
                Color maxc = Color.black;
                for (int i = 0; i < cols.Length; i++)
                {
                    var c = cols[i];
                    float b = c.r + c.g + c.b;
                    sum += b;
                    if (b > maxb) { maxb = b; maxc = c; }
                }
                Diag("rtpix", "max=" + maxb.ToString("0.00") + " avg=" + (sum / cols.Length).ToString("0.00") + " col=" + maxc.r.ToString("0.00") + "," + maxc.g.ToString("0.00") + "," + maxc.b.ToString("0.00"));
                Object.Destroy(tex);
                Object.Destroy(tmp);
            }
            catch (System.Exception e) { Diag("rtpix.ERR", Ex(e)); }
        }

        ''')
print('1 ProbeRT patched')

# 2) DrawGui viewer 分支：日志 + 不透明底 + 6px 品红边框（去掉 VIEWER? 盒）
replace_range('Diag("viewer", "rt=" + (_rt != null) + " sa=" + (_sa != null));',
              'GUI.Box(new Rect(0, 0, PANEL_W, Screen.height), "");',
              '''if (_rt != null && _sa != null)
            {
                Diag("viewer.enter", "draw");
                float boxW = Screen.width - 2 * PANEL_W - 24f;
                float boxH = Screen.height - 60f;
                float side = Mathf.Max(64f, Mathf.Min(boxW, boxH));
                var img = new Rect(PANEL_W + (Screen.width - 2 * PANEL_W - side) / 2f, 30f, side, side);
                Paint(img, new Color(0.02f, 0.02f, 0.03f, 1f));
                GUI.DrawTexture(img, _rt, ScaleMode.ScaleToFit);
                Paint(new Rect(img.x, img.y, img.width, 6f), new Color(1f, 0f, 1f, 1f));
                Paint(new Rect(img.x, img.yMax - 6f, img.width, 6f), new Color(1f, 0f, 1f, 1f));
                Paint(new Rect(img.x, img.y, 6f, img.height), new Color(1f, 0f, 1f, 1f));
                Paint(new Rect(img.xMax - 6f, img.y, 6f, img.height), new Color(1f, 0f, 1f, 1f));
            }

            ''')
s = s.replace('GUI.Box(new Rect(0, 0, PANEL_W, Screen.height), "");',
              'Paint(new Rect(0, 0, PANEL_W, Screen.height), new Color(0.05f, 0.06f, 0.09f, 0.98f));', 1)
print('2 viewer block patched')

# 3) 动画/皮肤面板背景不透明
s = s.replace('GUI.Box(new Rect(x, 0, PANEL_W, Screen.height), "");',
              'Paint(new Rect(x, 0, PANEL_W, Screen.height), new Color(0.05f, 0.06f, 0.09f, 0.98f));', 1)

# 4) Paint 辅助方法
s = s.replace('        private void DrawGui()', '''        private void Paint(Rect r, Color c)
        {
            var old = GUI.color;
            GUI.color = c;
            GUI.DrawTexture(r, _texWhite);
            GUI.color = old;
        }

        private void DrawGui()''', 1)
print('3/4 panel+paint patched')

# 5) PlaceCamera 改按 bounds 取景
replace_range('private void PlaceCamera(SkeletonData sd)', 'private void ReleaseCurrent()', '''private void PlaceCamera(SkeletonData sd)
        {
            if (_cam == null || _sa == null) return;
            var pos = new Vector3(0f, 3000f, -10f);
            float size = _baseSize;
            try
            {
                var mr = _spineGo != null ? _spineGo.GetComponent<MeshRenderer>() : null;
                if (mr != null)
                {
                    var b = mr.bounds;
                    if (b.size.x > 0.001f && b.size.y > 0.001f)
                    {
                        pos = new Vector3(b.center.x, b.center.y, b.center.z - 10f);
                        size = Mathf.Max(0.05f, Mathf.Max(b.size.x, b.size.y) * 0.6f);
                        Diag("cam.bounds", "c=" + b.center.x.ToString("0.0") + "," + b.center.y.ToString("0.0") + " s=" + b.size.x.ToString("0.0") + "x" + b.size.y.ToString("0.0") + " size=" + size.ToString("0.00"));
                    }
                }
            }
            catch (System.Exception e) { Diag("cam.bounds.ERR", Ex(e)); }
            _baseSize = size;
            _cam.transform.position = pos;
            _cam.orthographicSize = size;
        }

        ''')
print('5 PlaceCamera patched')

open(p, 'w', encoding='utf-8').write(s)
print('written, length', len(s))
