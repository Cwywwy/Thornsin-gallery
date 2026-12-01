import io

root = r"D:\111\game\ThornSin\ThornSinGallery"

# ---------- CHANGELOG ----------
cl_path = root + r"\CHANGELOG.md"
s = io.open(cl_path, encoding="utf-8").read()
entry = """## 2026-12-01（迭代 5）

- 战斗演示模式：`G` 开关，按 attack / skill / combo / dash / run / hurt / idle 关键字挑出最多 24 条动画循环演示（`F` 循环 0.5×/1×/1.5×/2×，`_refitAt` 每次切换自动重构相机并留 30% 余量），HUD 显示 `DEMO i/N 动画名 速度`；进入组会被自动退出。
- 桌面/网页分层皮肤：新增 `gallery_core/build_combo_skins.py`，把每组的 `default` + `_fullskin/_origin` + 各分类选中项合并成 `gallery.combo` 皮肤副本（`skeleton.combo.json` + `skins.json`），网页播放器按 `skin: "gallery.combo"` 渲染——修掉了网页/桌面端「default 皮肤没有腿」的问题；`check_combo.js` 校验 75/75 通过。
- 网页默认动画：`pickDefaultAnim()` 优先 `idle`/`idle_birth`/`normal_idle`/`mix_normal`/`run`，避免首帧是测试动画。
- 新增无头验证工具 `gallery_core/cd_shot.js`（CDP：打开页面、点击卡片、截图）与 `bepinex_gallery/tools/desktop_test.ps1`（启动桌面版、按 DPI 缩放截图）。

"""
marker = "## 2026-12-01（迭代 4）"
assert marker in s
s = s.replace(marker, entry + marker, 1)
io.open(cl_path, "w", encoding="utf-8", newline="\n").write(s)

# ---------- README ----------
rd_path = root + r"\README.md"
s = io.open(rd_path, encoding="utf-8").read()
old_row = "| `X` 停止动画；`Z` 重新取景；`←/→` 切分类；`PgUp/PgDn` 翻组页。"
if old_row not in s:
    # 兜底：在操作表后追加说明
    anchor = "### 操作"
    assert anchor in s
assert "### 战斗演示" not in s
demo_doc = """
### 战斗演示

按 `G` 进入演示：自动从当前组的动画里挑出攻击/技能/连招/冲刺/受击等片段循环播放（最多 24 条），`F` 循环切换 0.5×/1×/1.5×/2×，`G` 再次按下退出。每次切换动画都会自动重新取景（留 30% 余量），适合直接看动作演出。

### 网页/桌面版的分层皮肤

解包后运行 `python gallery_core\\build_combo_skins.py` 与 `python gallery_core\\patch_index_combo.py`，网页与桌面版会用合并后的 `gallery.combo` 皮肤渲染（`default` + 完整装扮 + 各分类选中项），不再出现「只有鞋没有腿」的情况。`node gallery_core\\check_combo.js` 可校验 75 组是否都能解析。

"""
s = s.replace("## 目录结构", demo_doc + "## 目录结构", 1)
io.open(rd_path, "w", encoding="utf-8", newline="\n").write(s)

# ---------- manual ----------
mn_path = root + r"\docs\gallery-manual.md"
s = io.open(mn_path, encoding="utf-8").read()
anchor = "## 2.1 声音与缩放"
section = """### 战斗演示（A 档）

- 按 `G`：自动从当前组挑出最多 24 条动作动画（attack / skill / combo / dash / run / hurt / idle 关键字）循环播放；`F` 切换 0.5×/1×/1.5×/2×；再按 `G` 退出。
- 每次切动画会自动重新取景（比手动 `Z` 更省事），HUD 第二行显示 `DEMO i/N 动画名 速度`。
- 演示只改动画与相机，不改游戏状态；切换组或关闭面板即退出。

### 网页/桌面版分层皮肤

1. 解包后执行：`python gallery_core\\build_combo_skins.py` → `python gallery_core\\patch_index_combo.py`；
2. 重新打开网页/桌面版即可看到完整造型（`gallery.combo` 皮肤 = `default` + `_fullskin/_origin` + 各类选中项）；
3. 校验：`node gallery_core\\check_combo.js`（应输出 `combo skins ok: 75 fail: 0`）。
4. 已知差异：网页/桌面版没有游戏的光照与后处理，个别发丝/布料在极端动作下会出现细条状拉伸（游戏内插件渲染正常），属表现层差异。

"""
assert anchor in s
s = s.replace(anchor, section + anchor, 1)
io.open(mn_path, "w", encoding="utf-8", newline="\n").write(s)

print("docs updated")
