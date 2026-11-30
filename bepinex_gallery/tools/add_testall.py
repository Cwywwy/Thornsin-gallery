import io
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
p = r'D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs'
src = open(p, encoding='utf-8').read()


def rep(old, new, count=1):
    global src
    if old not in src:
        raise SystemExit('MISSING: ' + old[:80])
    src = src.replace(old, new, count)


# 1) fields for TEST_ALL
rep("        private bool _rtProbed;\n",
    "        private bool _rtProbed;\n"
    "        private bool _testMode;\n"
    "        private int _testIdx;\n"
    "        private int _testOk;\n"
    "        private int _testFail;\n"
    "        private float _testNext;\n"
    "        private bool _testDone;\n"
    "        private int _loadGidx = -1;\n")

# 2) env read in Awake
rep("            _texWhite = new Texture2D(1, 1, TextureFormat.RGBA32, false);",
    "            try { _testMode = System.Environment.GetEnvironmentVariable(\"GALLERY_TEST_ALL\") == \"1\"; }\n"
    "            catch { _testMode = false; }\n"
    "            _texWhite = new Texture2D(1, 1, TextureFormat.RGBA32, false);")

# 3) LoadGroup remembers gidx
rep("                _pending = Addressables.LoadAssetAsync<SkeletonDataAsset>(GalleryData.KEYS[gi]);",
    "                _loadGidx = gi;\n"
    "                _pending = Addressables.LoadAssetAsync<SkeletonDataAsset>(GalleryData.KEYS[gi]);")

# 4) failure counting + success logging in HandleLoaded
rep("""                if (h.Status != AsyncOperationStatus.Succeeded)
                {
                    var ex0 = h.OperationException;
                    _log.LogError("load failed: status=" + h.Status + " type=" + (ex0 == null ? "null" : ex0.GetType().FullName) + " msg=" + (ex0 == null ? "" : ex0.Message));
                    return;
                }""",
    """                if (h.Status != AsyncOperationStatus.Succeeded)
                {
                    var ex0 = h.OperationException;
                    _log.LogError("load failed: status=" + h.Status + " type=" + (ex0 == null ? "null" : ex0.GetType().FullName) + " msg=" + (ex0 == null ? "" : ex0.Message));
                    MarkTestFail("status=" + h.Status);
                    return;
                }""")
rep("                if (sda == null) { _log.LogError(\"load result null\"); return; }",
    "                if (sda == null) { _log.LogError(\"load result null\"); MarkTestFail(\"result-null\"); return; }")
rep("                if (sd == null) { _log.LogError(\"GetSkeletonData returned null\"); return; }",
    "                if (sd == null) { _log.LogError(\"GetSkeletonData returned null\"); MarkTestFail(\"data-null\"); return; }")
rep("                _log.LogInfo(\"loaded ok, anims=\" + _animNames.Count + \" skins=\" + _skinNames.Count);",
    "                _log.LogInfo(\"loaded ok, anims=\" + _animNames.Count + \" skins=\" + _skinNames.Count);\n"
    "                if (_testMode)\n"
    "                {\n"
    "                    _testOk++;\n"
    "                    string tn = (_loadGidx >= 0 && _loadGidx < GalleryData.Count) ? GalleryData.NAMES[_loadGidx] : \"?\";\n"
    "                    _log.LogInfo(\"[TEST] ok i=\" + _loadGidx + \" name=\" + tn + \" anims=\" + _animNames.Count + \" skins=\" + _skinNames.Count);\n"
    "                }")
rep("            catch (System.Exception e)\n            {\n                _log.LogError(\"HandleLoaded stage=\" + _stage + \": \" + e);\n            }",
    "            catch (System.Exception e)\n            {\n                _log.LogError(\"HandleLoaded stage=\" + _stage + \": \" + e);\n                MarkTestFail(\"stage=\" + _stage);\n            }")

# 5) MarkTestFail helper
rep("        private void CreateViewer(SkeletonDataAsset sda, SkeletonData sd)",
    "        private void MarkTestFail(string why)\n"
    "        {\n"
    "            if (!_testMode) return;\n"
    "            _testFail++;\n"
    "            string tn = (_loadGidx >= 0 && _loadGidx < GalleryData.Count) ? GalleryData.NAMES[_loadGidx] : \"?\";\n"
    "            _log.LogError(\"[TEST] FAIL i=\" + _loadGidx + \" name=\" + tn + \" why=\" + why);\n"
    "        }\n\n"
    "        private void CreateViewer(SkeletonDataAsset sda, SkeletonData sd)")

# 6) test driver in Update
rep("""                if (TEST_AUTO_LOAD && !_autoDone && Time.realtimeSinceStartup > 6f && _groups[0].Count > 0)""",
    """                if (_testMode)
                {
                    if (!_hasPending && _testIdx < GalleryData.Count && Time.realtimeSinceStartup > _testNext)
                    {
                        _testNext = Time.realtimeSinceStartup + 2.5f;
                        int gi = _testIdx;
                        int cat2 = GalleryData.CATEGORIES[gi] == 0 ? 0 : (GalleryData.CATEGORIES[gi] == 1 ? 1 : 2);
                        _sel[cat2] = gi;
                        _cat = cat2;
                        _testIdx = gi + 1;
                        LoadGroup(gi);
                    }
                    else if (!_hasPending && _testIdx >= GalleryData.Count && !_testDone)
                    {
                        _testDone = true;
                        _log.LogInfo(\"[TEST] DONE ok=\" + _testOk + \" fail=\" + _testFail + \" total=\" + GalleryData.Count);
                    }
                }
                if (TEST_AUTO_LOAD && !_autoDone && Time.realtimeSinceStartup > 6f && _groups[0].Count > 0)""")

open(p, 'w', encoding='utf-8', newline='\n').write(src)
print('TEST_ALL patches applied')
