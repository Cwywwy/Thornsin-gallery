import io
p = r"D:\111\game\ThornSin\ThornSinGallery\CHANGELOG.md"
s = io.open(p, encoding="utf-8").read()
entry = """## 2026-12-01（第 6 轮：布局修复 + 桌面端查看器面板）

- 游戏内：viewer 取景改按 mesh bounds（修复 `_baseSize` 被骨架像素宽度污染导致的 2785 倍缩放、画面极小）；RT 宽高比与皮肤切换解耦；缩放 `-`/`=` 可调并持久化到 `ui-scale.txt`；演示固定 16:9；cue 过短或含逗号时丢弃（修掉 `h -> attackSoundEnemy.wav` 误匹配）。
- 合成皮肤补 `skin-base`（眼/脸附件所在皮肤），修部分 CG 无五官。
- 网页/桌面端：查看器新增右侧面板（动画列表直接切换、皮肤分类下拉）；`/api/combo` 生成分类组合皮肤文件；默认动画按分类选择（CG/敌组取首段，玩家组取 idle）。
- 已知：桌面端分类下拉暂为只读（切换仍在修）。

"""
if "第 6 轮" not in s:
    s = s + "\n" + entry
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("changelog updated")
