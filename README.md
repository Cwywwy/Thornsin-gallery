# ThornSin 画廊工具（ThornSinGallery）

为 Unity IL2CPP 游戏 **ThornSin（棘罪修女）v0.7.5** 制作的双端画廊：

1. **游戏内插件**：随时按 `F9` 呼出，浏览全部 76 组 Spine 角色（CG 演出 17 组 / 玩家 5 组 / 敌人 54 组），可切换动画与皮肤，并带背景音乐与音效试听（可选）；
2. **独立网页画廊**：解包后生成的本地静态站点，分类浏览 130 项素材（含静态 CG 帧、Spine 动画播放）。

> 仅个人使用，仓库不包含任何游戏提取资源；游戏本体文件不改、不删。


### 战斗演示

按 `G` 进入演示：自动从当前组的动画里挑出攻击/技能/连招/冲刺/受击等片段循环播放（最多 24 条），`F` 循环切换 0.5×/1×/1.5×/2×，`G` 再次按下退出。每次切换动画都会自动重新取景（留 30% 余量），适合直接看动作演出。

### 网页/桌面版的分层皮肤

解包后运行 `python gallery_core\build_combo_skins.py` 与 `python gallery_core\patch_index_combo.py`，网页与桌面版会用合并后的 `gallery.combo` 皮肤渲染（`default` + 完整装扮 + 各分类选中项），不再出现「只有鞋没有腿」的情况。`node gallery_core\check_combo.js` 可校验 75 组是否都能解析。

## 目录结构

| 目录 | 说明 |
| --- | --- |
| `bepinex_gallery/` | 游戏内插件源码（C# net6.0，BepInEx 6 IL2CPP）与数据清单 `GalleryData.cs` |
| `web_gallery/` | 网页画廊（Node 静态服务器 + spine-player 4.2.120 渲染） |
| `extract_tool/` | UnityPy 解包脚本（bundle → PNG / Spine JSON / typetree） |
| `gallery_core/` | 索引构建与校验脚本（生成 `web_gallery/data/index.json`） |
| `tools/` | 本地 .NET SDK、第三方下载物、测试辅助脚本（不入库） |
| `docs/` | 使用手册、逆向参考资料 |
| `tests/reports/` | 测试报告与验收截图 |

## 游戏内插件

### 安装

前置：游戏目录 `D:\111\game\ThornSin\` 已装入 BepInEx 6 IL2CPP（本项目 Phase 0 完成，见 `docs/gallery-manual.md`）。

```powershell
Copy-Item .\bepinex_gallery\bin\ThornSinGallery.dll,D:\111\game\ThornSin\BepInEx\plugins\ThornSinGallery\ -Force
```

启动游戏，左上角出现 `Gallery (F9)` 按钮即安装成功。

### 操作

| 按键 / 操作 | 功能 |
| --- | --- |
| `F9` / 左上 `Gallery (F9)` 按钮 | 打开 / 关闭画廊 |
| 点击左侧分类页签 `CG` / `Player` / `Enemy` | 切换分类 |
| 点击组名 或 `↑` `↓` 选中后 `Enter` | 加载该组骨骼 |
| 点击动画名 或 `N` / `P` | 下一个 / 上一个动画 |
| 点击皮肤分类行 | 该分类切换到下一个选项（服装/鞋/袜/饰品可分别叠加） |
| `[` `]` | 切换当前聚焦的皮肤分类 |
| `1` – `9` | 直接切换第 N 个皮肤分类 |
| `-` / `=` | 界面整体缩小 / 放大（0.6–4 倍，默认按屏幕宽度自适应） |
| `X` | 停止动画 |
| `Z` | 重新适配窗口取景 |
| `←` `→` | 切换分类；`PgUp` `PgDn` 翻组页 |
| `Audio` 页签 | 音乐 / 语音 / 音效列表，点击试听；`M` 静音、`K` 停止 |

### 声音（可选）

插件不内置音频，需要先从游戏 FMOD bank 提取 WAV（vgmstream 在工具箱里，`tools\downloads\toolbox_v1.0\ThornSin修改器工具箱_v1.0\tools\vgmstream\vgmstream-cli.exe`）：

```powershell
$bank = "D:\111\game\ThornSin\ThornSin_Data\StreamingAssets"
$vg = ".\tools\downloads\toolbox_v1.0\ThornSin修改器工具箱_v1.0\tools\vgmstream\vgmstream-cli.exe"
& $vg -S 0 -o ".\tools\audio_out\mus\?n.wav" "$bank\MUS.bank"
& $vg -S 0 -o ".\tools\audio_out\sfx\?n.wav" "$bank\SFX.bank"
& $vg -S 0 -o ".\tools\audio_out\voc\?n.wav" "$bank\VOC.bank"
```

默认读取 `tools\audio_out\{mus,sfx,voc}`，可用环境变量 `GALLERY_AUDIO_DIR` 指向别处。加载组时按名字自动选背景音（商店/回忆/Boss/CG/玩家…），关闭面板即停。

### 卸载

删除 `D:\111\game\ThornSin\BepInEx\plugins\ThornSinGallery\` 即可，游戏与存档不受影响。

### 从源码构建

```powershell
.\tools\dotnet-sdk\dotnet.exe build .\bepinex_gallery\GalleryPlugin.csproj -c Release
```

依赖：`bepinex_gallery/GalleryPlugin.csproj` 直接引用 `..\..\BepInEx\core\*.dll` 与 `..\..\BepInEx\interop\*.dll`（BepInEx 带预生成 interop，无需 nuget）。

## 网页画廊

```powershell
node .\web_gallery\server.js
```

打开 <http://127.0.0.1:8080>（`NO_OPEN=1` 可禁止自动开浏览器，`GALLERY_PORT` 改端口）。

数据由 `gallery_core/build_index.py` 生成（需 UnityPy 与 Pillow，使用 DSH 捆绑 Python 3.12）：

```powershell
& $py .\gallery_core\build_index.py
```

## 桌面独立版（推荐用于不启动游戏时浏览）

dist\ThornSinGallery\ThornSinGallery.exe 是自包含的 Windows 桌面应用（.NET 6 + WebView2 内嵌浏览器，无需安装运行时）：

- 双击启动 → 画廊页（分类/搜索/CG 播放）；
- 也可用参数直接打开声音库：ThornSinGallery.exe audio；
- 首次运行创建用户数据目录（WebView2 配置），断网也能用（页面与数据都来自本地目录）。

构建与打包：

`powershell
# 1) 重建 web 数据（可选，数据已随仓库生成脚本）
node .\web_gallery\server.js   # 仅本地调试用；桌面版自带静态服务
# 2) 发布自包含单文件
.\tools\dotnet-sdk\dotnet.exe publish .\desktop_host\ThornSinGallery.Desktop.csproj -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true -o dist\ThornSinGallery
# 3) 把 web_gallery 与 tools\audio_out 拷到 dist\ThornSinGallery 下（发布脚本已带）
`

声音页需要 	ools\audio_out\{mus,voc,sfx}（vgmstream 提取，见下节）；没有音频时列表会给出提示。

## 版权与仓库边界

本仓库**只包含技术代码**：插件源码、解包/索引脚本、网页与桌面宿主、文档。
不包含游戏本体、美术、模型、动画、音频，也不包含反编译产物（docs/references/、extract_tool/output/、web_gallery/data/、	ools/audio_out/、dist/ 全部被忽略）。
使用者需凭合法持有的游戏自行提取素材，且**不得再分发**。详见 [LICENSE](LICENSE) 与 docs/getting-started.md 末尾的「版权与分发红线」。

## 新手入门

第一次接触这个项目，从 [docs/getting-started.md](docs/getting-started.md) 开始：
安装 Python / Node / .NET 6 SDK → 准备 BepInEx → 解包提取 → 生成键表 → 构建插件 → （可选）网页与桌面版。

## 已知限制

- 游戏使用新 Input System，IMGUI 鼠标点击在部分界面偶发不灵 → 以键盘操作为主；
- 皮肤按类别叠加（饰品/服装/鞋/袜等各自单选），类别由游戏数据里的 `/` 命名自动推导，个别组的分类可能不如原生 UI 精细；
- 部分组的首动画是测试动画（可能画面稀疏），玩家模型默认选 `idle` + `_fullskin/_origin`，其它组需要手动点选合适动画；
- Spine 版本 4.2.20，播放器锁定 spine-player 4.2.120；升级游戏版本后需重跑 `extract_tool` 与 `remap_keys.py` 更新键表；
- 游戏更新可能改变 Addressables 键，届时插件需要重建 `GalleryData.cs`（流程见 `docs/gallery-manual.md`）。

## 许可与致谢

- BepInEx 6（LGPL-2.1）、spine-player（Spine 运行时许可）、UnityPy（MIT）、ThornSin-Trainer-Toolbox（MIT，提供 BepInEx 底座与逆向参考）。
- 游戏素材版权归 ScarletPaper 所有，本工具仅供个人使用。
