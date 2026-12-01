// GalleryBehaviour.cs | dsh-agent | bepinex_gallery | in-game gallery UI + spine playback
// revision history:
// 2026-12-01: initial version - F9 panel, Addressables load, SkeletonGraphic viewer
// 2026-12-01: switch input to Input System keyboard, add exception logging, test-panel default on
// 2026-12-01: diagnostic build - granular stage logging to locate IMGUI/input failures
// 2026-12-01: rewrite UI to immediate-mode GUI (GUILayout stripped in game), keyboard navigation
// 2026-12-01: switch viewer to SkeletonAnimation + RenderTexture (SkeletonGraphic stripped/NRE)
using System.Collections.Generic;
using BepInEx.Logging;
using Il2CppInterop.Runtime.InteropTypes.Arrays;
using Spine;
using Spine.Unity;
using UnityEngine;
using UnityEngine.AddressableAssets;
using UnityEngine.InputSystem;
using UnityEngine.ResourceManagement.AsyncOperations;

namespace ThornSinGallery
{
    public class GalleryBehaviour : MonoBehaviour
    {
        private static readonly string[] CATS = { "CG", "Player", "Enemy", "Audio" };
        private const float ROW_H = 26f;
        private static readonly bool TEST_AUTO_LOAD = System.Environment.GetEnvironmentVariable("GALLERY_AUTO_LOAD") == "1";

        private ManualLogSource _log;
        private bool _show;
        private int _cat;
        private readonly int[] _sel = new int[3] { -1, -1, -1 };
        private int _audioKind;
        private int _audioPage;
        private int _groupPage;
        private int _animPage;

        private GameObject _spineGo;
        private SkeletonAnimation _sa;
        private Camera _cam;
        private RenderTexture _rt;
        private int _rtW = 1024, _rtH = 1024;
        private float _rtAsp = 1f;
        private SkeletonData _sd;
        private List<string> _animNames;
        private List<string> _skinNames;
        private readonly List<string> _skinCatOrder = new List<string>();
        private readonly Dictionary<string, List<string>> _skinCats = new Dictionary<string, List<string>>();
        private readonly Dictionary<string, string> _skinPick = new Dictionary<string, string>();
        private string _skinFocus;
        private string _playing;
        private float _zoom = 1f;
        private float _baseSize = 2f;
        private float _leftW = 320f, _rightW = 420f;

        private AsyncOperationHandle<SkeletonDataAsset> _pending;
        private AsyncOperationHandle<SkeletonDataAsset> _current;
        private bool _hasPending;
        private bool _dbgScreen;
        private Texture2D _texWhite;
        private float _guiW, _guiH;
        private float _vw, _vh;
        private float _uiScale = 1f;
        private float _calRatio = 1f;
        private bool _calDone;
        private bool _stylesReady;

        [System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)]
        private struct WinRect { public int left, top, right, bottom; }

        [System.Runtime.InteropServices.DllImport("user32.dll", CharSet = System.Runtime.InteropServices.CharSet.Unicode)]
        private static extern System.IntPtr FindWindowW(string cls, string title);

        [System.Runtime.InteropServices.DllImport("user32.dll")]
        private static extern bool GetClientRect(System.IntPtr hWnd, out WinRect rect);
        private bool _rtProbed;
        private bool _rtAspFixed;
        private int _baseGrowUntil;
        private float _camDbgNext;
        private bool _testMode;
        private int _testIdx;
        private int _testOk;
        private int _testFail;
        private float _testNext;
        private bool _testDone;
        private int _loadGidx = -1;
        private bool _hasCurrent;
        private bool _loading;

        private readonly List<int>[] _groups = new List<int>[3];
        private readonly Dictionary<string, int> _diag = new Dictionary<string, int>();
        private bool _autoDone;
        private int _stage;
        private int _onlyIdx = -1;
        private bool _onlyDone;
        private int _refitAt;

        private static string Ex(System.Exception e)
        {
            return e == null ? "" : e.GetType().Name + ": " + e.Message;
        }

        private void Diag(string key, string info)
        {
            int cnt;
            _diag.TryGetValue(key, out cnt);
            if (cnt >= 12) return;
            _diag[key] = cnt + 1;
            if (_log != null) _log.LogInfo("[DIAG] " + key + " #" + (cnt + 1) + (info != null ? " " + info : ""));
        }

        private void Stage(int n, string what)
        {
            _stage = n;
            if (_log != null) _log.LogInfo("[STAGE] " + n + " " + what);
        }

        private void Awake()
        {
            _log = BepInEx.Logging.Logger.CreateLogSource("ThornSinGallery.Gallery");
            try { GalleryAudio.LogInfo = delegate(string m) { Diag("audio", m); }; GalleryAudio.Init(gameObject); } catch (System.Exception e) { Diag("audio.init.ERR", Ex(e)); }
            try
            {
                string tab = System.Environment.GetEnvironmentVariable("GALLERY_TAB");
                int tv;
                if (!string.IsNullOrEmpty(tab) && int.TryParse(tab, out tv) && tv >= 0 && tv < 4)
                {
                    _cat = tv;
                    _show = true;
                }
            }
            catch { }
            try
            {
                string at = System.Environment.GetEnvironmentVariable("GALLERY_AUDIO_TEST");
                if (!string.IsNullOrEmpty(at))
                {
                    string[] parts = at.Split(':');
                    if (parts.Length == 2)
                    {
                        string[] fs2 = GalleryAudio.List(parts[0]);
                        int ix;
                        if (int.TryParse(parts[1], out ix) && ix >= 0 && ix < fs2.Length)
                        {
                            if (parts[0] == "mus") GalleryAudio.Instance.PlayMusic(fs2[ix]);
                            else GalleryAudio.Instance.PlayEffect(fs2[ix]);
                        }
                    }
                }
            }
            catch (System.Exception e) { Diag("audio.test.ERR", Ex(e)); }
            try { _testMode = System.Environment.GetEnvironmentVariable("GALLERY_TEST_ALL") == "1"; }
            catch { _testMode = false; }
            try
            {
                string only = System.Environment.GetEnvironmentVariable("GALLERY_ONLY");
                int oi;
                if (!string.IsNullOrEmpty(only) && int.TryParse(only, out oi) && oi >= 0 && oi < GalleryData.Count) _onlyIdx = oi;
            }
            catch { _onlyIdx = -1; }
            _show = _show || _onlyIdx >= 0 || _testMode;
            try { _texWhite = Texture2D.whiteTexture; } catch { _texWhite = null; }
            for (int i = 0; i < 3; i++) _groups[i] = new List<int>();
            for (int i = 0; i < GalleryData.Count; i++)
            {
                for (int k = 0; k < 3; k++)
                {
                    if (GalleryData.CATEGORIES[i] == CATS[k])
                    {
                        _groups[k].Add(i);
                        break;
                    }
                }
            }
            _log.LogInfo("gallery ready, " + GalleryData.Count + " groups");
        }

        private void Update()
        {
            try
            {
                try { if (GalleryAudio.Instance != null) GalleryAudio.Instance.Poll(); } catch (System.Exception e) { Diag("audio.poll.ERR", Ex(e)); }
            HandleKeys();
                CheckLoad();
                UpdateDemo();
                if (_refitAt > 0 && Time.frameCount >= _refitAt)
                {
                    _refitAt = 0;
                    FitView();
                }
                if (_rt != null && _sa != null && !_rtProbed && Time.realtimeSinceStartup > 20f)
                {
                    _rtProbed = true;
                    ProbeRT();
                }
                if (_cam != null && _sa != null && Time.realtimeSinceStartup > 6f && Time.realtimeSinceStartup > _camDbgNext)
                {
                    _camDbgNext = Time.realtimeSinceStartup + 3f;
                    try
                    {
                        var mr = _spineGo.GetComponent<MeshRenderer>();
                        string rtInfo = _rt != null ? ((_rt.IsCreated() ? "created" : "notcreated") + "/" + _rt.width + "x" + _rt.height) : "nort";
                        Diag("camdbg", "pos=" + _cam.transform.position.ToString() + " size=" + _cam.orthographicSize.ToString("0.00") + " tt=" + (_cam.targetTexture != null) + " rt=" + rtInfo + " go=" + (_spineGo != null ? ((_spineGo.activeInHierarchy ? "active" : "inactive") + "@" + _spineGo.transform.position.ToString() + " L" + _spineGo.layer) : "-") + " mr=" + (mr != null ? ((mr.enabled ? "en" : "dis") + "/" + (mr.isVisible ? "vis" : "novis")) : "-"));
                    }
                    catch (System.Exception e) { Diag("camdbg.ERR", Ex(e)); }
                }
                if (_testMode)
                {
                    if (!_hasPending && _testIdx < GalleryData.Count && Time.realtimeSinceStartup > _testNext)
                    {
                        _testNext = Time.realtimeSinceStartup + 2.5f;
                        int gi = _testIdx;
                        string catN = GalleryData.CATEGORIES[gi];
                    int cat2 = catN == "CG" ? 0 : (catN == "Player" ? 1 : 2);
                        _sel[cat2] = gi;
                        _cat = cat2;
                        _testIdx = gi + 1;
                        LoadGroup(gi);
                    }
                    else if (!_hasPending && _testIdx >= GalleryData.Count && !_testDone)
                    {
                        _testDone = true;
                        _log.LogInfo("[TEST] DONE ok=" + _testOk + " fail=" + _testFail + " total=" + GalleryData.Count);
                    }
                }
                if (_onlyIdx >= 0 && !_onlyDone && Time.realtimeSinceStartup > 6f)
                {
                    _onlyDone = true;
                    string oc = GalleryData.CATEGORIES[_onlyIdx];
                    _cat = oc == "CG" ? 0 : (oc == "Player" ? 1 : 2);
                    _sel[_cat] = _onlyIdx;
                    _log.LogInfo("only load: " + GalleryData.NAMES[_onlyIdx]);
                    LoadGroup(_onlyIdx);
                }
                if (TEST_AUTO_LOAD && !_testMode && _onlyIdx < 0 && !_autoDone && Time.realtimeSinceStartup > 6f && _groups[0].Count > 0)
                {
                    _autoDone = true;
                    _sel[0] = _groups[0][0];
                    _log.LogInfo("auto test load: " + GalleryData.NAMES[_sel[0]]);
                    LoadGroup(_sel[0]);
                }
            }
            catch (System.Exception e)
            {
                if (_log != null) _log.LogError("Update: " + e);
            }
        }

        private bool _soundProbeDone;
        private bool _demoMode;
        private float _demoSize, _demoCx, _demoCy;
        private readonly System.Collections.Generic.List<string> _demoSeq = new System.Collections.Generic.List<string>();
        private int _demoIdx = -1;
        private float _demoSpeed = 1f;
        private float _demoUntil;
        private string _demoLabel;

        private void OnTrackEvent(Spine.TrackEntry entry, Spine.Event ev)
        {
            try
            {
                if (ev == null) return;
                var data = ev.Data;
                if (data == null) return;
                string audio = data.AudioPath;
                if (string.IsNullOrEmpty(audio))
                {
                    // PlaySe 之类的事件没有音频路径，但会带字符串参数（可能是音效名），尝试按名字播放
                    string cueName = ev.String;
                    if (!string.IsNullOrEmpty(cueName) && (cueName.Length < 3 || cueName.IndexOf(',') >= 0)) cueName = null;
                    if (!string.IsNullOrEmpty(cueName) && GalleryAudio.Instance != null)
                    {
                        try
                        {
                            string hit = GalleryAudio.Instance.PlayNamed(cueName, "sfx");
                            if (hit == null) hit = GalleryAudio.Instance.PlayNamed(cueName, "voc");
                            Diag("sound.cue", cueName + " -> " + (hit ?? "miss"));
                        }
                        catch { }
                    }
                    return;
                }
                string cue = audio.Replace(".wav", "").Replace(".WAV", "").Trim();
                string name = NormalizeCue(cue);
                if (!GallerySoundData.TryGetGuid(name, out int d1, out int d2, out int d3, out int d4))
                {
                    Diag("sound.miss", name);
                    return;
                }
                var guid = new FMOD.GUID { Data1 = d1, Data2 = d2, Data3 = d3, Data4 = d4 };
                if (!_soundProbeDone)
                {
                    _soundProbeDone = true;
                    try
                    {
                        var inst = FMODUnity.RuntimeManager.CreateInstance(guid);
                        bool valid = inst.isValid();
                        FMOD.RESULT rs = inst.start();
                        FMOD.Studio.PLAYBACK_STATE st;
                        FMOD.RESULT rp = inst.getPlaybackState(out st);
                        inst.release();
                        Diag("sound.probe", "valid=" + valid + " start=" + rs + " state=" + st + " (" + rp + ")");
                    }
                    catch (System.Exception pex) { Diag("sound.probe.ERR", pex.GetType().Name + ":" + pex.Message); }
                }
                FMODUnity.RuntimeManager.PlayOneShot(guid, UnityEngine.Vector3.zero);
                Diag("sound.play", name);
            }
            catch (System.Exception ex) { Diag("sound.ERR", ex.GetType().Name + ":" + ex.Message); }
        }

        private static string NormalizeCue(string s)
        {
            if (s == null || s.Length < 3) return s ?? string.Empty;
            char c0 = char.ToLowerInvariant(s[0]);
            if (c0 != 'v' || !char.IsDigit(s[1]) || !char.IsDigit(s[2])) return s;
            int i = 1;
            while (i < s.Length && char.IsDigit(s[i])) i++;
            string num = s.Substring(1, i - 1).TrimStart('0');
            if (num.Length == 0) num = "0";
            return "v" + num + s.Substring(i);
        }

        private void SetUiScale(float s)
        {
            try
            {
                string p2 = System.IO.Path.Combine(System.IO.Path.GetDirectoryName(typeof(GalleryBehaviour).Assembly.Location), "ui-scale.txt");
                System.IO.File.WriteAllText(p2, Mathf.Clamp(s, 0.6f, 4f).ToString("0.00", System.Globalization.CultureInfo.InvariantCulture));
            }
            catch { }
            _uiScale = Mathf.Clamp(s, 0.6f, 4f);
            Diag("ui.scale", _uiScale.ToString("0.00"));
        }


        private void HandleKeys()
        {
            var kb = Keyboard.current;
            if (kb == null) return;
            if (kb.f9Key.wasPressedThisFrame)
            {
                _show = !_show;
                if (!_show && GalleryAudio.Instance != null) GalleryAudio.Instance.Stop();
            }
            if (kb.minusKey.wasPressedThisFrame) SetUiScale(_uiScale - 0.25f);
            if (kb.equalsKey.wasPressedThisFrame) SetUiScale(_uiScale + 0.25f);
            if (!_show) return;
            if (kb.downArrowKey.wasPressedThisFrame) MoveSel(1);
            if (kb.upArrowKey.wasPressedThisFrame) MoveSel(-1);
            if (kb.rightArrowKey.wasPressedThisFrame) SetCat((_cat + 1) % 3);
            if (kb.leftArrowKey.wasPressedThisFrame) SetCat((_cat + 2) % 3);
            if (kb.enterKey.wasPressedThisFrame && _sel[_cat] >= 0) LoadGroup(_sel[_cat]);
            if (_animNames != null)
            {
                if (kb.nKey.wasPressedThisFrame) StepAnim(1);
                if (kb.pKey.wasPressedThisFrame) StepAnim(-1);
                if (kb.leftBracketKey.wasPressedThisFrame) StepSkin(-1);
                if (kb.rightBracketKey.wasPressedThisFrame) StepSkin(1);
                if (kb.digit1Key.wasPressedThisFrame) CycleSkinCat(1);
                if (kb.digit2Key.wasPressedThisFrame) CycleSkinCat(2);
                if (kb.digit3Key.wasPressedThisFrame) CycleSkinCat(3);
                if (kb.digit4Key.wasPressedThisFrame) CycleSkinCat(4);
                if (kb.digit5Key.wasPressedThisFrame) CycleSkinCat(5);
                if (kb.digit6Key.wasPressedThisFrame) CycleSkinCat(6);
                if (kb.digit7Key.wasPressedThisFrame) CycleSkinCat(7);
                if (kb.digit8Key.wasPressedThisFrame) CycleSkinCat(8);
                if (kb.digit9Key.wasPressedThisFrame) CycleSkinCat(9);
                if (kb.xKey.wasPressedThisFrame) StopAnim();
            if (kb.gKey.wasPressedThisFrame) ToggleDemo();
            if (kb.fKey.wasPressedThisFrame && _demoMode) CycleDemoSpeed();
            if (kb.zKey.wasPressedThisFrame)
            {
                _zoom = _zoom >= 3f ? 1f : (_zoom >= 2f ? 3f : (_zoom >= 1.5f ? 2f : (_zoom >= 1f ? 1.5f : 1f)));
                FitView();
            }
            }
            if (kb.zKey.wasPressedThisFrame) FitView();
            if (kb.pageDownKey.wasPressedThisFrame) _groupPage++;
            if (kb.pageUpKey.wasPressedThisFrame) _groupPage--;
            if (kb.minusKey.wasPressedThisFrame) _uiScale = Mathf.Max(0.6f, _uiScale - 0.1f);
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
            }
        }

        private void SetCat(int c)
        {
            _cat = Mathf.Clamp(c, 0, CATS.Length - 1);
            _groupPage = 0;
            _audioPage = 0;
        }

        private void MoveSel(int d)
        {
            if (_cat >= 3) return;
            var items = _groups[_cat];
            if (items.Count == 0) return;
            int cur = _sel[_cat];
            int idx = cur < 0 ? 0 : items.IndexOf(cur);
            idx = (idx + d + items.Count) % items.Count;
            _sel[_cat] = items[idx];
            int rows = Mathf.Max(3, (int)((_vh > 0f ? _vh - 130f : _guiH - 130f) / ROW_H));
            _groupPage = Mathf.Max(0, idx / rows);
        }

        private void StepAnim(int d)
        {
            if (_animNames == null || _animNames.Count == 0) return;
            int idx = _playing == null ? 0 : _animNames.IndexOf(_playing);
            idx = (idx + d + _animNames.Count) % _animNames.Count;
            PlayAnim(_animNames[idx]);
        }

        private void StepSkin(int d)
        {
            if (_skinCatOrder.Count == 0 || _sa == null) return;
            string cat = _skinFocus;
            if (string.IsNullOrEmpty(cat) || !_skinCats.ContainsKey(cat)) cat = _skinCatOrder[0];
            StepSkinCat(cat, d);
        }

        private void CycleSkinCat(int n)
        {
            int idx = n - 1;
            if (idx >= 0 && idx < _skinCatOrder.Count) StepSkinCat(_skinCatOrder[idx], 1);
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
        }

        private void CheckLoad()
        {
            if (!_hasPending) return;
            try
            {
                if (_pending.IsDone)
                {
                    _hasPending = false;
                    HandleLoaded();
                }
            }
            catch (System.Exception e)
            {
                Diag("IsDone.ERR", Ex(e));
            }
        }

        private void OnGUI()
        {
            try
            {
                DrawGui();
            }
            catch (System.Exception e)
            {
                if (_log != null) _log.LogError("OnGUI: " + e);
            }
        }

        private void ProbeRT()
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

        private void Paint(Rect r, Color c)
        {
            var old = GUI.color;
            GUI.color = c;
            GUI.DrawTexture(r, _texWhite);
            GUI.color = old;
        }

        private void DrawGui()
        {
            var gev = UnityEngine.Event.current;
            if (gev != null && gev.type == UnityEngine.EventType.KeyDown && gev.keyCode == UnityEngine.KeyCode.F9) _show = !_show;
            if (gev != null && gev.type == UnityEngine.EventType.KeyDown && gev.keyCode == UnityEngine.KeyCode.G && _show) ToggleDemo();
            if (gev != null && gev.type == UnityEngine.EventType.KeyDown && gev.keyCode == UnityEngine.KeyCode.F && _show && _demoMode) CycleDemoSpeed();
            if (!_show)
            {
                if (GUI.Button(new Rect(8f, 8f, 150f, 26f), "Gallery (F9)")) _show = true;
                return;
            }
            if (!_calDone)
            {
                try
                {
                    var mm = UnityEngine.InputSystem.Mouse.current;
                    var ev0 = UnityEngine.Event.current;
                    if (mm != null && ev0 != null)
                    {
                        var sp = mm.position.ReadValue();
                        if (sp.x > 8f && ev0.mousePosition.x > 8f)
                        {
                            float r0 = ev0.mousePosition.x / sp.x;
                            if (r0 > 0.35f && r0 < 1.05f)
                            {
                                _calRatio = r0;
                                _calDone = true;
                                _guiW = 0f;
                                Diag("cal.ratio", r0.ToString("0.000"));
                            }
                        }
                    }
                }
                catch { }
            }
            if (_guiW <= 0f)
            {
                _guiW = Screen.width;
                _guiH = Screen.height;
                float dpiF = Screen.dpi > 60f ? Screen.dpi / 96f : 1f;
                _uiScale = 0f;
                try
                {
                    string savedPath = System.IO.Path.Combine(System.IO.Path.GetDirectoryName(typeof(GalleryBehaviour).Assembly.Location), "ui-scale.txt");
                    if (System.IO.File.Exists(savedPath))
                    {
                        float sv;
                        if (float.TryParse(System.IO.File.ReadAllText(savedPath).Trim(), out sv) && sv >= 0.6f && sv <= 4f) _uiScale = sv;
                    }
                }
                catch { }
                try
                {
                    string envs = System.Environment.GetEnvironmentVariable("GALLERY_UI_SCALE");
                    float sc;
                    if (!string.IsNullOrEmpty(envs) && float.TryParse(envs, out sc) && sc >= 0.6f && sc <= 4f) _uiScale = sc;
                }
                catch { }
                if (_uiScale <= 0f)
                {
                    if (dpiF > 1.5f) _uiScale = Mathf.Max(1f, _guiW / dpiF / 1600f);
                    else _uiScale = Mathf.Max(1f, _guiW / 1600f);
                }
                Diag("gui.size", _guiW.ToString("0") + "x" + _guiH.ToString("0") + " scale=" + _uiScale.ToString("0.00"));
            }
            _vw = _guiW / _uiScale;
            _vh = _guiH / _uiScale;
            float side = Mathf.Clamp(_vw * 0.14f, 220f, 360f);
            _leftW = side;
            _rightW = side;
            GUI.matrix = Matrix4x4.Scale(new Vector3(_uiScale, _uiScale, 1f));
            if (!_stylesReady)
            {
                _stylesReady = true;
                GUI.skin.label.fontSize = 15;
                GUI.skin.button.fontSize = 14;
                GUI.skin.box.fontSize = 14;
            }
            if (!_dbgScreen)
            {
                _dbgScreen = true;
                Diag("screen", _vw + "x" + _vh + " dpi=" + Screen.dpi);
            }
            if (_rt != null && _sa != null)
            {
                float x0 = _leftW, x1 = _vw - _rightW;
                float boxW = Mathf.Max(120f, x1 - x0 - 20f);
                float boxH = Mathf.Max(120f, _vh - 28f);
                float vw = boxW, vh = boxW / _rtAsp;
                if (vh > boxH) { vh = boxH; vw = boxH * _rtAsp; }
                vw = Mathf.Max(64f, vw); vh = Mathf.Max(64f, vh);
                var img = new Rect(x0 + 10f + (boxW - vw) / 2f, 14f + (boxH - vh) / 2f, vw, vh);
                Paint(img, new Color(0.02f, 0.02f, 0.03f, 1f));
                GUI.DrawTexture(img, _rt, ScaleMode.ScaleToFit);
                GUI.Label(new Rect(img.x + 10f, img.y + 6f, img.width - 20f, 22f), _currentTitle + (_playing != null ? "  |  " + _playing : ""));
                if (_demoMode)
                {
                    var oldd = GUI.color;
                    GUI.color = new Color(0.9f, 1f, 0.6f, 1f);
                    GUI.Label(new Rect(img.x + 10f, img.y + 28f, img.width - 20f, 22f), "DEMO " + (_demoIdx + 1) + "/" + _demoSeq.Count + "  " + (_demoLabel ?? "-") + "  " + _demoSpeed.ToString("0.0") + "x   | G:exit  F:speed");
                    GUI.color = oldd;
                }
            }

            Paint(new Rect(0, 0, _leftW, _vh), new Color(0.05f, 0.06f, 0.09f, 0.98f));
            GUI.Label(new Rect(8, 6, _leftW - 40, 22), "ThornSin Gallery");
            if (GUI.Button(new Rect(_leftW - 30, 6, 22, 22), "x")) { _show = false; return; }

            for (int k = 0; k < CATS.Length; k++)
            {
                var r = new Rect(8 + k * 78, 30, 74, 24);
                var old = GUI.color;
                if (_cat == k) GUI.color = new Color(1f, 1f, 0.45f, 1f);
                if (GUI.Button(r, CATS[k])) SetCat(k);
                GUI.color = old;
            }

            if (_cat < 3) DrawGroupList(); else DrawAudioPanel();
            if (_animNames != null) DrawAnimPanel();
            if (_loading)
            {
                var old2 = GUI.color;
                GUI.color = new Color(1f, 0.8f, 0.3f, 1f);
                GUI.Label(new Rect(_vw / 2f - 100f, _vh - 40f, 200f, 24f), "loading...");
                GUI.color = old2;
            }
        }

        private void DrawAudioPanel()
        {
            if (GalleryAudio.Instance == null)
            {
                GUI.Label(new Rect(8, 90, _leftW - 16, 22), "audio not ready");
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
                string label = ShortAudioName(files[i]);
                var r = new Rect(8, 92 + (i - start) * ROW_H, _leftW - 16, ROW_H - 2);
                if (GUI.Button(r, label))
                {
                    if (_audioKind == 0) GalleryAudio.Instance.PlayMusic(files[i]);
                    else GalleryAudio.Instance.PlayEffect(files[i]);
                }
            }
            float py = _vh - 34f;
            if (GUI.Button(new Rect(8, py, 90, 24), "Prev")) _audioPage--;
            GUI.Label(new Rect(104, py + 2, 110, 24), (_audioPage + 1) + "/" + pages);
            if (GUI.Button(new Rect(_leftW - 98, py, 90, 24), "Next")) _audioPage++;
            string now = GalleryAudio.Instance.CurrentMusic;
            GUI.Label(new Rect(8, py - 26, _leftW - 16, 22), "now: " + (now == "" ? "-" : ShortAudioName(now)));
        }

        private static string ShortAudioName(string path)
        {
            string n = System.IO.Path.GetFileNameWithoutExtension(path);
            if (n.StartsWith("MUS_")) n = n.Substring(4);
            else if (n.StartsWith("SFX_")) n = n.Substring(4);
            else if (n.StartsWith("VOC_")) n = n.Substring(4);
            int cut = n.IndexOf("_MAS_", System.StringComparison.Ordinal);
            if (cut > 0) n = n.Substring(0, cut);
            cut = n.IndexOf("_BPM", System.StringComparison.Ordinal);
            if (cut > 0) n = n.Substring(0, cut);
            cut = n.IndexOf("-00", System.StringComparison.Ordinal);
            if (cut > 0) n = n.Substring(0, cut);
            if (n.Length > 30) n = n.Substring(0, 30);
            return n;
        }

        private void DrawGroupList()
        {
            var items = _groups[_cat];
            float contentH = _vh - 130f;
            int rows = Mathf.Max(3, (int)(contentH / ROW_H));
            int pages = Mathf.Max(1, (items.Count + rows - 1) / rows);
            _groupPage = Mathf.Clamp(_groupPage, 0, pages - 1);
            int start = _groupPage * rows;
            int end = Mathf.Min(start + rows, items.Count);
            for (int i = start; i < end; i++)
            {
                int gi = items[i];
                string full = GalleryData.NAMES[gi];
                int slash = full.IndexOf('/');
                string name = slash >= 0 ? full.Substring(slash + 1) : full;
                var r = new Rect(8, 60 + (i - start) * ROW_H, _leftW - 16, ROW_H - 2);
                var old = GUI.color;
                if (_sel[_cat] == gi) GUI.color = new Color(1f, 1f, 0.45f, 1f);
                if (GUI.Button(r, name))
                {
                    _sel[_cat] = gi;
                    LoadGroup(gi);
                }
                GUI.color = old;
            }
            float py = _vh - 34f;
            if (GUI.Button(new Rect(8, py, 90, 24), "Prev")) { _groupPage--; }
            GUI.Label(new Rect(104, py + 2, 110, 24), (_groupPage + 1) + "/" + pages);
            if (GUI.Button(new Rect(_leftW - 98, py, 90, 24), "Next")) { _groupPage++; }
            _groupPage = Mathf.Clamp(_groupPage, 0, pages - 1);
        }

        private void DrawAnimPanel()
        {
            float x = _vw - _rightW;
            Paint(new Rect(x, 0, _rightW, _vh), new Color(0.05f, 0.06f, 0.09f, 0.98f));
            GUI.Label(new Rect(x + 8, 6, _rightW - 16, 22), "zoom " + _zoom.ToString("0.00"));
            float animTop = 32f;
            float animH = _vh * 0.48f - 40f;
            int animRows = Mathf.Max(3, (int)(animH / ROW_H));
            int animPages = Mathf.Max(1, (_animNames.Count + animRows - 1) / animRows);
            _animPage = Mathf.Clamp(_animPage, 0, animPages - 1);
            int aStart = _animPage * animRows;
            int aEnd = Mathf.Min(aStart + animRows, _animNames.Count);
            for (int i = aStart; i < aEnd; i++)
            {
                string a = _animNames[i];
                var r = new Rect(x + 8, animTop + (i - aStart) * ROW_H, _rightW - 16, ROW_H - 2);
                var old = GUI.color;
                if (_playing == a) GUI.color = new Color(1f, 1f, 0.45f, 1f);
                if (GUI.Button(r, a)) PlayAnim(a);
                GUI.color = old;
            }
            float apy = animTop + animRows * ROW_H + 2f;
            if (GUI.Button(new Rect(x + 8, apy, 90, 24), "<")) { _animPage--; }
            GUI.Label(new Rect(x + 104, apy + 2, 110, 24), (_animPage + 1) + "/" + animPages);
            if (GUI.Button(new Rect(x + _rightW - 98, apy, 90, 24), ">")) { _animPage++; }

            float skinTop = apy + 34f;
            GUI.Label(new Rect(x + 8, skinTop, _rightW - 16, 22), "skins (click = next)");
            skinTop += 24f;
            int catRows = Mathf.Max(2, (int)((_vh - skinTop - 96f) / ROW_H));
            int cCount = Mathf.Min(_skinCatOrder.Count, catRows);
            for (int i = 0; i < cCount; i++)
            {
                string cat = _skinCatOrder[i];
                string pick;
                _skinPick.TryGetValue(cat, out pick);
                var r = new Rect(x + 8, skinTop + i * ROW_H, _rightW - 16, ROW_H - 2);
                var old = GUI.color;
                if (_skinFocus == cat) GUI.color = new Color(1f, 1f, 0.45f, 1f);
                if (GUI.Button(r, cat + ": " + (pick == null ? "-" : pick))) StepSkinCat(cat, 1);
                GUI.color = old;
            }
            if (GUI.Button(new Rect(x + 8, _vh - 34f, 150, 24), "stop")) StopAnim();
            if (GUI.Button(new Rect(x + _rightW - 158, _vh - 34f, 150, 24), "fit")) FitView();
        }

        private string _currentSkin;
        private string _currentTitle = "";

        private void LoadGroup(int gi)
        {
            _demoMode = false;
            if (_hasPending) return;
            ReleaseCurrent();
            _loading = true;
            try
            {
                _loadGidx = gi;
                _pending = Addressables.LoadAssetAsync<SkeletonDataAsset>(GalleryData.KEYS[gi]);
                _hasPending = true;
                Diag("load.started", GalleryData.KEYS[gi]);
            }
            catch (System.Exception e)
            {
                _loading = false;
                _log.LogError("LoadAssetAsync threw: " + e);
            }
        }

        private void HandleLoaded()
        {
            AsyncOperationHandle<SkeletonDataAsset> h = _pending;
            _pending = default;
            _loading = false;
            SkeletonDataAsset sda = null;
            SkeletonData sd = null;
            try
            {
                Stage(1, "status");
                if (h.Status != AsyncOperationStatus.Succeeded)
                {
                    var ex0 = h.OperationException;
                    _log.LogError("load failed: status=" + h.Status + " type=" + (ex0 == null ? "null" : ex0.GetType().FullName) + " msg=" + (ex0 == null ? "" : ex0.Message));
                    MarkTestFail("status=" + h.Status);
                    return;
                }
                Stage(2, "result");
                sda = h.Result;
                if (sda == null) { _log.LogError("load result null"); MarkTestFail("result-null"); return; }
                Stage(3, "release-old");
                ReleaseCurrent();
                _current = h;
                _hasCurrent = true;
                Stage(4, "GetSkeletonData");
                sd = sda.GetSkeletonData(false);
                if (sd == null) { _log.LogError("GetSkeletonData returned null"); MarkTestFail("data-null"); return; }
                _sd = sd;
                Stage(5, "anims");
                _animNames = new List<string>();
                var anims = sd.Animations;
                if (anims != null)
                {
                    for (int i = 0; i < anims.Count; i++)
                    {
                        var an = anims.Items[i];
                        if (an != null && an.Name != null) _animNames.Add(an.Name);
                    }
                }
                Stage(6, "skins");
                _skinNames = new List<string>();
                var skins = sd.Skins;
                if (skins != null)
                {
                    for (int i = 0; i < skins.Count; i++)
                    {
                        var sk = skins.Items[i];
                        if (sk != null && sk.Name != null) _skinNames.Add(sk.Name);
                    }
                }
                if (_skinNames.Count == 0 && sd.DefaultSkin != null && sd.DefaultSkin.Name != null)
                {
                    _skinNames.Add(sd.DefaultSkin.Name);
                }
                BuildSkinCats();
                Stage(7, "spine-create");
                CreateViewer(sda, sd);
                Stage(8, "anim-start");
                _playing = null;
                int tgi = (_loadGidx >= 0 && _loadGidx < GalleryData.Count) ? _loadGidx : 0;
                _currentTitle = GalleryData.NAMES[tgi];
                _animPage = 0;
                try
                {
                    _sa.AnimationState.Event = Il2CppInterop.Runtime.DelegateSupport.ConvertDelegate<Spine.AnimationState.TrackEntryEventDelegate>(new System.Action<Spine.TrackEntry, Spine.Event>(OnTrackEvent));
                    Diag("sound.hook", "ok");
                }
                catch (System.Exception exHook) { Diag("sound.hook.ERR", exHook.GetType().Name + ":" + exHook.Message); }

                if (_animNames.Count > 0)
                {
                    string pickAnim = _skinNames.Contains("_fullskin/_origin") ? PickDefaultAnim() : _animNames[0];
                    try
                    {
                        string want = System.Environment.GetEnvironmentVariable("GALLERY_ANIM");
                        if (!string.IsNullOrEmpty(want))
                        {
                            for (int wi = 0; wi < _animNames.Count; wi++)
                            {
                                if (_animNames[wi] == want) { pickAnim = want; break; }
                            }
                        }
                    }
                    catch { }
                    PlayAnim(pickAnim);
                    _refitAt = Time.frameCount + 3;
                }
                bool hasFullSkin = _skinNames.Contains("_fullskin/_origin") || _skinNames.Contains("_fullskin/_nude");
                if (hasFullSkin) ApplySkinSel();
                _baseGrowUntil = Time.frameCount + 120;
                _log.LogInfo("loaded ok, anims=" + _animNames.Count + " skins=" + _skinNames.Count);
                try
                {
                    if (GalleryAudio.Instance != null)
                    {
                        string mpath = GalleryAudio.MusicFor(_currentTitle);
                        if (!string.IsNullOrEmpty(mpath)) GalleryAudio.Instance.PlayMusic(mpath);
                    }
                }
                catch (System.Exception e) { Diag("audio.music.ERR", Ex(e)); }
                if (_testMode)
                {
                    _testOk++;
                    string tn = (_loadGidx >= 0 && _loadGidx < GalleryData.Count) ? GalleryData.NAMES[_loadGidx] : "?";
                    _log.LogInfo("[TEST] ok i=" + _loadGidx + " name=" + tn + " anims=" + _animNames.Count + " skins=" + _skinNames.Count);
                }
            }
            catch (System.Exception e)
            {
                _log.LogError("HandleLoaded stage=" + _stage + ": " + e);
                MarkTestFail("stage=" + _stage);
            }
        }

        private void MarkTestFail(string why)
        {
            if (!_testMode) return;
            _testFail++;
            string tn = (_loadGidx >= 0 && _loadGidx < GalleryData.Count) ? GalleryData.NAMES[_loadGidx] : "?";
            _log.LogError("[TEST] FAIL i=" + _loadGidx + " name=" + tn + " why=" + why);
        }

        private void CreateViewer(SkeletonDataAsset sda, SkeletonData sd)
        {
            Stage(71, "go");
            _spineGo = new GameObject("__gallery_spine");
            Object.DontDestroyOnLoad(_spineGo);
            _spineGo.transform.position = new Vector3(0f, 3000f, 0f);
            Stage(72, "add-component");
            _sa = _spineGo.AddComponent<SkeletonAnimation>();
            Stage(73, "set-asset");
            _sa.skeletonDataAsset = sda;
            Stage(74, "initialize");
            _sa.Initialize(false);
            Stage(75, "materials");
            FixMaterials(sda);
            try
                {
                    var mr = _spineGo.GetComponent<MeshRenderer>();
                    var mf = _spineGo.GetComponent<MeshFilter>();
                    string mtex = "-";
                    if (mr != null && mr.sharedMaterial != null && mr.sharedMaterial.mainTexture != null) mtex = mr.sharedMaterial.mainTexture.name;
                    Diag("rend", "mat=" + mtex + " mesh=" + (mf != null && mf.mesh != null ? mf.mesh.vertexCount.ToString() : "0") + " bnd=" + (mr != null ? mr.bounds.size.ToString() : "-") + " camY=" + (_cam != null ? _cam.transform.position.y.ToString("0.0") : "-") + " size=" + _baseSize.ToString("0.0"));
                }
                catch (System.Exception e) { Diag("rend.ERR", Ex(e)); }
                Stage(76, "camera");
            CreateRenderCamera(sd);
            Stage(77, "fit");
            FitView();
        }

        private void FixMaterials(SkeletonDataAsset sda)
        {
            try
            {
                var mr = _spineGo.GetComponent<MeshRenderer>();
                if (mr == null)
                {
                    Diag("materials.norenderer", "");
                    return;
                }
                var atlasAssets = sda.atlasAssets;
                if (atlasAssets == null || atlasAssets.Length == 0) return;
                List<Material> mats = new List<Material>();
                for (int i = 0; i < atlasAssets.Length; i++)
                {
                    var aa = atlasAssets[i];
                    if (aa == null) continue;
                    var sa = aa as Spine.Unity.SpineAtlasAsset;
                    if (sa != null && sa.materials != null)
                    {
                        for (int k = 0; k < sa.materials.Length; k++)
                        {
                            var m = sa.materials[k];
                            if (m != null) mats.Add(m);
                        }
                        continue;
                    }
                    var pm = aa.PrimaryMaterial;
                    if (pm != null) mats.Add(pm);
                }
                if (mats.Count > 0)
                {
                    mr.sharedMaterials = new Il2CppReferenceArray<Material>(mats.ToArray());
                    Diag("materials.set", mats.Count.ToString());
                }
            }
            catch (System.Exception e)
            {
                Diag("materials.ERR", Ex(e));
            }
        }

        private void CreateRenderCamera(SkeletonData sd)
        {
            var camGo = new GameObject("__gallery_cam");
            Object.DontDestroyOnLoad(camGo);
            var cam = camGo.AddComponent<Camera>();
            cam.orthographic = true;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.04f, 0.05f, 0.07f, 1f);
            cam.cullingMask = 1;
            cam.nearClipPlane = 0.1f;
            cam.farClipPlane = 100f;
            _rtW = 1024; _rtH = 1024; _rtAsp = 1f;
            var rt = new RenderTexture(_rtW, _rtH, 24);
            cam.targetTexture = rt;
            _cam = cam;
            _rt = rt;
            _baseSize = 0f;
            _rtAspFixed = false;
            PlaceCamera(sd);
        }

        private void PlaceCamera(SkeletonData sd)
        {
            if (_cam == null || _sa == null) return;
            var pos = new Vector3(0f, 3000f, -10f);
            float size = (_baseSize > 0.001f ? _baseSize : 1f) / Mathf.Max(1f, _zoom);
            try
            {
                var mr = _spineGo != null ? _spineGo.GetComponent<MeshRenderer>() : null;
                if (mr != null)
                {
                    var b = mr.bounds;
                    if (b.size.x > 0.001f && b.size.y > 0.001f)
                    {
                        pos = new Vector3(b.center.x, b.center.y, b.center.z - 10f);
                        float asp = _rtAspFixed ? _rtAsp : Mathf.Clamp(b.size.x / b.size.y, 0.33f, 2.4f);
                        if (_rt == null || !_rtAspFixed)
                        {
                            _rtAsp = asp;
                            _rtAspFixed = true;
                            _rtH = 1024;
                            _rtW = Mathf.Clamp(Mathf.RoundToInt(1024f * asp), 512, 2048);
                            if (_rt != null) { try { _rt.Release(); } catch { } }
                            _rt = new RenderTexture(_rtW, _rtH, 24);
                            _cam.targetTexture = _rt;
                        }
                        float fit = Mathf.Max(0.05f, Mathf.Max(b.size.y * 0.65f, b.size.x * 0.65f / asp));
                        if (Time.frameCount < _baseGrowUntil)
                        {
                            if (fit > _baseSize) _baseSize = fit;
                        }
                        else if (_baseSize <= 0.001f)
                        {
                            _baseSize = fit;
                        }
                        if (!_demoMode)
                        {
                            size = _baseSize / Mathf.Max(1f, _zoom);
                        }
                    }
                }
            }
            catch (System.Exception e) { Diag("cam.bounds.ERR", Ex(e)); }
            if (_demoMode && _demoSize > 0f)
            {
                size = _demoSize * 0.7f / Mathf.Max(1f, _zoom);
                pos = new Vector3(_demoCx, _demoCy, pos.z);
                float dasp = 1.6f;
                if (_rt == null || Mathf.Abs(dasp - _rtAsp) > 0.01f)
                {
                    _rtAsp = dasp;
                    _rtH = 720;
                    _rtW = Mathf.RoundToInt(720f * dasp);
                    if (_rt != null) { try { _rt.Release(); } catch { } }
                    _rt = new RenderTexture(_rtW, _rtH, 24);
                    _cam.targetTexture = _rt;
                }
            }
            _cam.transform.position = pos;
            _cam.orthographicSize = size;
        }

        private void ReleaseCurrent()
        {
            if (_sa != null)
            {
                try { _sa.AnimationState.ClearTracks(); } catch { }
            }
            if (_spineGo != null) { Object.Destroy(_spineGo); _spineGo = null; }
            _sa = null;
            if (_cam != null) { _cam.targetTexture = null; Object.Destroy(_cam.gameObject); _cam = null; }
            if (_rt != null) { Object.Destroy(_rt); _rt = null; }
            _baseSize = 0f;
            _rtAsp = 0f;
            if (_hasCurrent)
            {
                Addressables.Release(_current);
                _current = default;
                _hasCurrent = false;
            }
            _sd = null;
            _animNames = null;
            _skinNames = null;
            _skinCatOrder.Clear();
            _skinCats.Clear();
            _skinPick.Clear();
            _skinFocus = null;
            _playing = null;
            _currentSkin = null;
        }

        private void ToggleDemo()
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

        private void BuildDemoSeq()
        {
            _demoSeq.Clear();
            if (_animNames == null || _animNames.Count == 0) return;
            string[] keys = { "loop", "cum", "start", "idle", "end", "full", "run" };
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

        private void PlayAnim(string a)
        {
            if (_sa == null) return;
            try
            {
                _sa.AnimationState.SetAnimation(0, a, true);
                _playing = a;
                PlayHeuristicSfx(a);
            }
            catch (System.Exception e)
            {
                Diag("PlayAnim.ERR", Ex(e));
            }
        }

        private void PlayHeuristicSfx(string animName)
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

        private string PickDefaultAnim()
        {
            string[] prefs = { "idle", "mix_normal", "normal_idle", "idle_birth", "run" };
            for (int pIdx = 0; pIdx < prefs.Length; pIdx++)
            {
                for (int i = 0; i < _animNames.Count; i++)
                {
                    if (string.Equals(_animNames[i], prefs[pIdx], System.StringComparison.OrdinalIgnoreCase)) return _animNames[i];
                }
            }
            for (int i = 0; i < _animNames.Count; i++)
            {
                string n = _animNames[i];
                if (n.Length > 1 && !char.IsDigit(n[0]) && !n.StartsWith("test")) return n;
            }
            return _animNames[0];
        }

        private void StopAnim()
        {
            if (_sa == null) return;
            try
            {
                _sa.AnimationState.ClearTracks();
            }
            catch (System.Exception e)
            {
                Diag("StopAnim.ERR", Ex(e));
            }
            _playing = null;
        }

        private void SetSkin(string s)
        {
            if (_sa == null) return;
            try
            {
                _sa.Skeleton.SetSkin(s);
                _sa.Skeleton.SetSlotsToSetupPose();
                _currentSkin = s;
                _log.LogInfo("skin -> " + s);
                _refitAt = Time.frameCount + 2;
            }
            catch (System.Exception e)
            {
                Diag("SetSkin.ERR", Ex(e));
            }
        }

        private void BuildSkinCats()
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
                // 部分骨架（如 HCG01）把眼睛/表情放在 skin-base 里，必须补上否则没有脸
                var skinBase = _sd.FindSkin("skin-base");
                if (skinBase != null) combo.AddSkin(skinBase);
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

        private void FitView()
        {
            _zoom = 1.3f;
            if (_cam != null && _sd != null) PlaceCamera(_sd);
        }
    }
}


