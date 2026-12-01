import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

# 1) field for camera debug
anchor = "        private bool _rtProbed;"
assert anchor in s
s = s.replace(anchor, anchor + "\n        private float _camDbgNext;", 1)

# 2) debug logging in Update (after _rtProbed probe call block)
old = (
    "            if (_rt != null && _sa != null && !_rtProbed && Time.realtimeSinceStartup > 20f)\n"
    "            {\n"
    "                _rtProbed = true;\n"
    "                ProbeRT();\n"
    "            }"
)
assert old in s, "probe block anchor"
new = old + (
    "\n            if (_cam != null && _sa != null && Time.realtimeSinceStartup > 6f && Time.realtimeSinceStartup > _camDbgNext)\n"
    "            {\n"
    "                _camDbgNext = Time.realtimeSinceStartup + 3f;\n"
    "                try\n"
    "                {\n"
    "                    var mr = _spineGo.GetComponent<MeshRenderer>();\n"
    "                    var rtInfo = _rt != null ? (_rt.IsCreated() ? \"created\" : \"notcreated\") + \"/\" + _rt.width + \"x\" + _rt.height : \"nort\";\n"
    "                    Diag(\"camdbg\", \"pos=\" + _cam.transform.position.ToString() + \" size=\" + _cam.orthographicSize.ToString(\"0.00\") + \" en=\" + _cam.enabled + \" tt=\" + (_cam.targetTexture != null) + \" rt=\" + rtInfo + \" go=\" + (_spineGo != null ? (_spineGo.activeInHierarchy ? \"active\" : \"inactive\") + \"@\" + _spineGo.transform.position.ToString() + \" layer=\" + _spineGo.layer : \"-\") + \" mr=\" + (mr != null ? (mr.enabled ? \"en\" : \"dis\") + \"/\" + mr.isVisible : \"-\"));\n"
    "                }\n"
    "                catch (System.Exception e) { Diag(\"camdbg.ERR\", Ex(e)); }\n"
    "            }"
)
s = s.replace(old, new, 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("camdbg added")
