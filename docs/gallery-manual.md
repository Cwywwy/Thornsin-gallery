# 使用手册：安装、操作与回滚

面向本机（`D:\111\game\ThornSin\`，游戏版本 v0.7.5 / Unity 2020.3.27f1c1 / IL2CPP）。全部改动可逆，原始游戏文件未修改。

## 1. 已安装内容

| 文件 / 目录 | 作用 | 来源 |
| --- | --- | --- |
| `winhttp.dll` | Doorstop 注入器 | ThornSin-Trainer-Toolbox v1.0（BepInEx 6.0.0-be.697 套件） |
| `doorstop_config.ini` | 注入配置（.NET 6 运行时、BepInEx core） | 同上 |
| `dotnet\` | 内置 .NET 6.0.7 运行时 | 同上 |
| `BepInEx\` | BepInEx 6 IL2CPP 核心 + 预生成 interop 程序集 | 同上 |
| `BepInEx\plugins\ThornSinTrainer\` | 原工具箱 F5 面板（保留） | 同上 |
| `BepInEx\plugins\ThornSinGallery\` | 本项目的游戏内画廊（F9） | 本项目构建 |
| `changelog.txt`、`.doorstop_version` | 套件元数据 | 工具箱 |

游戏原生文件（`ThornSin.exe`、`ThornSin_Data\`、`GameAssembly.dll` 等）未改动。

## 2. 游戏内画廊操作

- 启动游戏 → 左上角 `Gallery (F9)` 按钮；按 `F9` 或点按钮打开面板。
- 面板三栏：左＝分类页签与组列表；中＝渲染窗口（标题显示 `组名 | 当前动画`）；右＝动画列表与皮肤分类（支持翻页 `<` `>`）。
- 选组：点击组名，或 `↑/↓` 选中后 `Enter`。
- 切换动画：点击动画名，或 `N`（下一个）/ `P`（上一个）。
- 切换皮肤：右栏下方按类别列出（饰品/服装/鞋/袜/武器等），**点击某行 = 该类别切到下一个选项**；`[` `]` 切换当前聚焦类别，`1`–`9` 直接跳到第 N 个类别。游戏默认只显示一种组合，本插件改为按类别叠加，因此可自由混搭（如 `shoes: black high heel` + `stockings: black knee socks` + `clothes: origin`）。
- 界面尺寸：默认按屏幕宽度自适应（设计宽度 1600、默认缩放约为屏宽/1600）；`-` 缩小 / `=` 放大（0.6–4 倍）；也可在启动前设置环境变量 `GALLERY_UI_SCALE`（如 `1.5`）固定缩放。面板与渲染窗口始终居中。
- `X` 停止动画；`Z` 重新取景；`←/→` 切分类；`PgUp/PgDn` 翻组页。
- 关闭：再按 `F9`，或点面板标题右侧 `x`（会自动停止正在播放的背景音乐）。
- 界面大小：`-` / `=` 实时缩放（0.6–4 倍），或用环境变量 `GALLERY_UI_SCALE` 固定；默认按屏幕宽度自适应。

### 声音（Audio 页）

- 顶部页签 `Audio`：`Music`（12 首）、`Voice`（205 段语音）、`SFX`（604 个音效），点击列表项即播放；`<` `>` 翻页。
- `M` 静音 / 取消静音；`K` 停止全部声音；右下 `now:` 显示当前曲名。
- 加载任意组时，会按组名自动选背景音乐（shop→商店、Boss_04→Boss、Remember→回忆、CG→CG、Player→Home、其余→Stage02），关闭面板即停。
- 音频需要先把 FMOD bank 解成 WAV（见 README「声音（可选）」），默认目录 `tools\audio_out\{mus,sfx,voc}`，可用 `GALLERY_AUDIO_DIR` 覆盖。
- 说明：面板隐藏时左上角保留 `Gallery (F9)` 按钮；`F9` 同时走 Input System 与 IMGUI 两个通道，保证在各种输入状态下都能呼出。

### 战斗演示（A 档）

- 按 `G`：自动从当前组挑出最多 24 条动作动画（attack / skill / combo / dash / run / hurt / idle 关键字）循环播放；`F` 切换 0.5×/1×/1.5×/2×；再按 `G` 退出。
- 每次切动画会自动重新取景（比手动 `Z` 更省事），HUD 第二行显示 `DEMO i/N 动画名 速度`。
- 演示只改动画与相机，不改游戏状态；切换组或关闭面板即退出。

### 网页/桌面版分层皮肤

1. 解包后执行：`python gallery_core\build_combo_skins.py` → `python gallery_core\patch_index_combo.py`；
2. 重新打开网页/桌面版即可看到完整造型（`gallery.combo` 皮肤 = `default` + `_fullskin/_origin` + 各类选中项）；
3. 校验：`node gallery_core\check_combo.js`（应输出 `combo skins ok: 75 fail: 0`）。
4. 已知差异：网页/桌面版没有游戏的光照与后处理，个别发丝/布料在极端动作下会出现细条状拉伸（游戏内插件渲染正常），属表现层差异。

## 2.1 声音与缩放

- 动画播放时，骨骼自带的语音/音效事件会自动播放（游戏内 FMOD 事件表精确匹配，日志 `sound.play <cue>`）。
- 静音/停止背景音乐：`M` 静音、`K` 停止（`Audio` 页签里也可试听音乐/语音/音效）。
- 画面缩放：`Z` 循环 1×/1.5×/2×/3×；界面整体缩放：`-` / `=` 或环境变量 `GALLERY_UI_SCALE`。
- 调试：`GALLERY_ONLY=<索引>` 单组加载、`GALLERY_ANIM=<动画名>` 指定动画、`GALLERY_TAB=3` 直接打开音频页。

## 3. 独立网页画廊

```powershell
cd D:\111\game\ThornSin\ThornSinGallery
node .\web_gallery\server.js
```

浏览器访问 <http://127.0.0.1:8080>。退出：`Ctrl+C`。

## 3b. 桌面独立版（不启动游戏也能看）

`dist\ThornSinGallery\ThornSinGallery.exe`（自包含单文件，无需安装 .NET）：

- 双击 → 画廊页；想直接看声音库就用 `ThornSinGallery.exe audio`；
- 声音库列表来自 `tools\audio_out`；没有音频时页面会提示先提取；
- 首次启动会在 `%LOCALAPPDATA%\ThornSinGallery` 生成 WebView2 数据目录，删除即可重置。

音频提取（一次性，vgmstream）：

```powershell
$vg = 'D:\111\game\ThornSin\ThornSinGallery\tools\downloads\toolbox_v1.0\ThornSin修改器工具箱_v1.0\tools\vgmstream\vgmstream-cli.exe'
$ss = 'D:\111\game\ThornSin\ThornSin_Data\StreamingAssets'
$out = 'D:\111\game\ThornSin\ThornSinGallery\tools\audio_out'
& $vg -S 0 -o "$out\mus\?n.wav" "$ss\MUS.bank"
& $vg -S 0 -o "$out\voc\?n.wav" "$ss\VOC.bank"
& $vg -S 0 -o "$out\sfx\?n.wav" "$ss\SFX.bank"
```

## 4. 卸载与回滚

### 只卸载画廊插件

```powershell
Remove-Item D:\111\game\ThornSin\BepInEx\plugins\ThornSinGallery -Recurse -Force
```

游戏照常运行（已实测），存档不变。

### 完全回滚到原版游戏

1. 删除以下新增物：`BepInEx\`、`dotnet\`、`winhttp.dll`、`doorstop_config.ini`、`changelog.txt`、`.doorstop_version`；
2. 游戏目录中已无被覆盖的原文件（安装前这些文件均不存在），故无需恢复备份；
3. 存档目录 `%USERPROFILE%\AppData\LocalLow\ScarletPaper\ThornSin` 未被本工具写入，可自行核对哈希。

## 5. 游戏更新后如何重建

1. 用新游戏版本启动一次（生成 `BepInEx\interop` 与日志）；
2. 重跑解包：`extract_tool\extract_bundle.py`（UnityPy）；
3. 重跑键表：`bepinex_gallery\tools\parse_catalog_full.py` → `remap_keys.py` → 生成新 `GalleryData.cs`；
4. 重建 DLL 并复制到插件目录（见 README）。

## 6. 故障排查

| 现象 | 处理 |
| --- | --- |
| 启动无插件、左上无按钮 | 查 `BepInEx\LogOutput.log` 是否有 `ThornSin Gallery 0.1.0` 加载行 |
| 加载组后黑屏 | 该组首动画可能是测试动画，点选 `idle` / 其他动画；或按 `Z` 重取景 |
| 界面太小 / 太大 | 按 `=` / `-` 调整；或在启动前设 `GALLERY_UI_SCALE=1.2`（数值即缩放倍数） |
| 点击不灵 | 用键盘操作（方向键 + Enter；N/P 切动画；数字键切皮肤类别） |
| Audio 页显示 udio not ready | 	ools\audio_out 不存在或为空：按 README 用 vgmstream 提取，或设 GALLERY_AUDIO_DIR |
| 音乐/语音没声音 | 确认系统未静音、游戏音量未关；M 切换静音；日志应有 [GalleryAudio] play ok ... |
| 皮肤缺件（如只有鞋没有腿） | 点对应类别行叠加：例如 `clothes`、`stockings` 选 `origin`，或直接选 `_fullskin: _origin` |
| 杀软拦截 `winhttp.dll` | 将 `D:\111\game\ThornSin` 加入白名单（用户已接受） |
