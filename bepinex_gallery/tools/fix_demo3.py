import io

p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\tools\patch_demo3.py"
s = io.open(p, encoding="utf-8").read()

s = s.replace(
    'old_toggle = "            _demoIdx = -1;\\n            DemoNext();"',
    'old_toggle = "                _demoIdx = -1;\\n                DemoNext();"',
)
s = s.replace(
    '    "            _demoIdx = -1;\\n"',
    '    "                _demoIdx = -1;\\n"',
)
s = s.replace('    "            var mr0', '    "                var mr0')
s = s.replace('    "            if (mr0 != null)', '    "                if (mr0 != null)')
s = s.replace('    "            DemoNext();"', '    "                DemoNext();"')

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("script fixed")
