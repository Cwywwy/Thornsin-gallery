import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
lines = io.open(p, encoding="utf-8").read().split("\n")

if any("_camDbgNext" in ln for ln in lines):
    print("camdbg already present")
    raise SystemExit(0)

for i, ln in enumerate(lines):
    if "private bool _rtProbed;" in ln:
        lines.insert(i + 1, "        private float _camDbgNext;")
        break

probe_idx = None
for i, ln in enumerate(lines):
    if "ProbeRT();" in ln:
        probe_idx = i
        break
assert probe_idx is not None, "probe call not found"

j = probe_idx
while j < len(lines) and lines[j].strip() != "}":
    j += 1

block = [
    "                if (_cam != null && _sa != null && Time.realtimeSinceStartup > 6f && Time.realtimeSinceStartup > _camDbgNext)",
    "                {",
    "                    _camDbgNext = Time.realtimeSinceStartup + 3f;",
    "                    try",
    "                    {",
    "                        var mr = _spineGo.GetComponent<MeshRenderer>();",
    "                        string rtInfo = _rt != null ? ((_rt.IsCreated() ? \"created\" : \"notcreated\") + \"/\" + _rt.width + \"x\" + _rt.height) : \"nort\";",
    "                        Diag(\"camdbg\", \"pos=\" + _cam.transform.position.ToString() + \" size=\" + _cam.orthographicSize.ToString(\"0.00\") + \" tt=\" + (_cam.targetTexture != null) + \" rt=\" + rtInfo + \" go=\" + (_spineGo != null ? ((_spineGo.activeInHierarchy ? \"active\" : \"inactive\") + \"@\" + _spineGo.transform.position.ToString() + \" L\" + _spineGo.layer) : \"-\") + \" mr=\" + (mr != null ? ((mr.enabled ? \"en\" : \"dis\") + \"/\" + (mr.isVisible ? \"vis\" : \"novis\")) : \"-\"));",
    "                    }",
    "                    catch (System.Exception e) { Diag(\"camdbg.ERR\", Ex(e)); }",
    "                }",
]
lines[j + 1:j + 1] = block
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("camdbg inserted")
