import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = io.open(p, encoding="utf-8").read()

old = (
    "                string audio = data.AudioPath;\n"
    "                if (string.IsNullOrEmpty(audio)) return;\n"
    "                string cue = audio.Replace(\".wav\", \"\").Replace(\".WAV\", \"\").Trim();"
)
assert old in s, "audio path anchor"
new = (
    "                string audio = data.AudioPath;\n"
    "                if (string.IsNullOrEmpty(audio))\n"
    "                {\n"
    "                    // PlaySe 之类的事件没有音频路径，但会带字符串参数（可能是音效名），尝试按名字播放\n"
    "                    string cueName = ev.String;\n"
    "                    if (!string.IsNullOrEmpty(cueName) && GalleryAudio.Instance != null)\n"
    "                    {\n"
    "                        try\n"
    "                        {\n"
    "                            string hit = GalleryAudio.Instance.PlayNamed(cueName, \"sfx\");\n"
    "                            if (hit == null) hit = GalleryAudio.Instance.PlayNamed(cueName, \"voc\");\n"
    "                            Diag(\"sound.cue\", cueName + \" -> \" + (hit ?? \"miss\"));\n"
    "                        }\n"
    "                        catch { }\n"
    "                    }\n"
    "                    return;\n"
    "                }\n"
    "                string cue = audio.Replace(\".wav\", \"\").Replace(\".WAV\", \"\").Trim();"
)
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("cue-string audio attempt added")
