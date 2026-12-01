# 新手入门：从零搭起这套画廊（Windows）

> 本仓库**不含任何游戏素材**（美术、模型、动画、音频、代码反编译结果都不含）。你需要的素材，必须在自己的电脑上、用自己合法持有的游戏本体提取，并且**不要上传或分享提取结果**。这份文档只讲"怎么做"，不讲"给你什么"。

这套东西有三种用法，彼此独立，按需选择：

| 形态 | 用途 | 需要的东西 |
| --- | --- | --- |
| 游戏内插件（F9） | 玩着游戏随时看 CG/动作 | BepInEx + 游戏本体 |
| 网页画廊 | 浏览器里翻 CG | Node.js + 提取出的图 |
| 桌面 exe | 双击即用，不启动游戏 | .NET 6 SDK（仅构建时需要） |

---

## 0. 准备清单

- Windows 10/11（64 位），显卡驱动正常
- ThornSin 正版游戏，**v0.7.5 / Unity 2020.3.27f1c1**（其它版本也能跑，但键表要重新生成，见第 7 步）
- 磁盘空间：游戏本身 + 约 4 GB（解包产物与缓存）
- 网络：只在装工具时需要；工具装好后完全离线可用

本章用到的目录约定（你可以换成自己的）：

```
游戏目录 D:\111\game\ThornSin\
仓库目录 D:\111\game\ThornSin\ThornSinGallery\
```

---

## 1. 获取仓库

```powershell
cd D:\111\game\ThornSin
git clone https://github.com/Cwywwy/Thornsin-gallery.git ThornSinGallery
```

没有 git 就点 GitHub 页面的 **Code → Download ZIP** 解压到 `ThornSinGallery`。

---

## 2. 安装工具（三选一，按需装）

### 2.1 Python 3.10+（做素材提取与数据生成时需要）

```powershell
winget install -e --id Python.Python.3.12
```

装完**关掉再重开 PowerShell**，验证：

```powershell
python --version
pip --version
```

### 2.2 Node.js 18+（只用网页画廊时需要）

```powershell
winget install -e --id OpenJS.NodeJS.LTS
node -v
```

### 2.3 .NET 6 SDK（构建插件 / 桌面版时需要）

不要装到系统目录，装到仓库里即可：

```powershell
cd D:\111\game\ThornSin\ThornSinGallery
.\tools\dotnet-install.ps1 -Channel 6.0 -InstallDir "$PWD\tools\dotnet-sdk" -NoPath
.\tools\dotnet-sdk\dotnet.exe --version
```

看到 `6.0.428` 或相近版本号即可。

---

## 3. 准备 BepInEx 底座

游戏内插件依赖 BepInEx 6（IL2CPP 版）。任选一种来源：

**方式 A：用社区工具箱里的现成套件（最省事）**
下载 `ThornSin-Trainer-Toolbox` 的发布包，把它 `payload` 目录下的
`BepInEx\`、`dotnet\`、`winhttp.dll`、`doorstop_config.ini`、`changelog.txt`、`.doorstop_version`
复制进游戏目录（`ThornSin.exe` 同级）。

**方式 B：自己装 BepInEx 6 IL2CPP**
到 BepInEx 官方 releases 下载 `BepInEx-Unity.IL2CPP-win-x64`（6.0.0-be 系列），解压到游戏目录，然后**启动一次游戏**让它生成 `BepInEx\interop\`。

验证（启动一次游戏后）：

```powershell
Select-String -Path D:\111\game\ThornSin\BepInEx\LogOutput.log -Pattern "Chainloader startup complete"
```

有输出就算成功。没有的话看日志末尾的报错，常见是杀软拦了 `winhttp.dll`。

---

## 4. 提取素材（生成自己的数据）

```powershell
cd D:\111\game\ThornSin\ThornSinGallery
pip install UnityPy pillow

$ss = 'D:\111\game\ThornSin\ThornSin_Data\StreamingAssets\aa\StandaloneWindows64'
$py = 'python'
& $py .\extract_tool\extract_bundle.py "$ss\cg_assets_all.bundle"          .\extract_tool\output\cg_assets_all
& $py .\extract_tool\extract_bundle.py "$ss\characterres_assets_player.bundle"  .\extract_tool\output\characterres_assets_player
& $py .\extract_tool\extract_bundle.py "$ss\characterres_assets_enemy.bundle"   .\extract_tool\output\characterres_assets_enemy
```

每个 bundle 会花几十秒到两分钟，成功后 `extract_tool\output\<名字>\manifest.json` 里能看到对象数。

> 这三个目录已被 `.gitignore` 忽略——它们属于游戏素材，**不要提交**。

---

## 5. 生成 Addressables 键表（插件找资源用）

游戏里的资源必须用"运行时键"才能加载，键在 `catalog.json` 的二进制表里：

```powershell
cd D:\111\game\ThornSin\ThornSinGallery
python .\bepinex_gallery\tools\parse_catalog_full.py
python .\bepinex_gallery\tools\remap_keys.py
```

第一条生成 `bepinex_gallery\tools\catalog_keys.json`，第二条把 `GalleryData.cs` 里的键换成能真正加载的键。
第二条会打印 `MULTI`/`mapped` 之类的信息，正常结束即可。

---

## 6. 构建并安装游戏内插件

```powershell
cd D:\111\game\ThornSin\ThornSinGallery
.\tools\dotnet-sdk\dotnet.exe build .\bepinex_gallery\GalleryPlugin.csproj -c Release
New-Item -ItemType Directory -Force D:\111\game\ThornSin\BepInEx\plugins\ThornSinGallery | Out-Null
Copy-Item .\bepinex_gallery\bin\ThornSinGallery.dll,D:\111\game\ThornSin\BepInEx\plugins\ThornSinGallery\ -Force
```

启动游戏，左上角出现 `Gallery (F9)` 就成功了。按 `F9` 打开面板。

> 构建需要 `BepInEx\core`、`BepInEx\interop` 两个目录（第 3 步生成），csproj 里是相对路径引用，所以不要把仓库挪出游戏目录。

---

## 7. 网页画廊（可选）

```powershell
cd D:\111\game\ThornSin\ThornSinGallery
python .\gallery_core\build_index.py
node .\web_gallery\server.js
```

浏览器打开 <http://127.0.0.1:8080>。声音页在 `/audio.html`（需要第 8 步提取音频）。

`build_index.py` 会生成缩略图到 `web_gallery\data\`，这个目录同样被忽略，不要提交。

---

## 8. 提取音频（可选）

```powershell
$vg  = 'D:\111\game\ThornSin\ThornSinGallery\tools\downloads\toolbox_v1.0\ThornSin修改器工具箱_v1.0\tools\vgmstream\vgmstream-cli.exe'
$ss  = 'D:\111\game\ThornSin\ThornSin_Data\StreamingAssets'
$out = 'D:\111\game\ThornSin\ThornSinGallery\tools\audio_out'
& $vg -S 0 -o "$out\mus\?n.wav" "$ss\MUS.bank"
& $vg -S 0 -o "$out\voc\?n.wav" "$ss\VOC.bank"
& $vg -S 0 -o "$out\sfx\?n.wav" "$ss\SFX.bank"
```

没有 toolbox 的话，从 vgmstream 官方 releases 下载 `vgmstream-cli` 效果一样。
提取结果（约 800 个 wav）同样**不要提交**。

---

## 9. 构建桌面独立版（可选）

```powershell
cd D:\111\game\ThornSin\ThornSinGallery
.\tools\dotnet-sdk\dotnet.exe publish .\desktop_host\ThornSinGallery.Desktop.csproj -c Release -r win-x64 `
  --self-contained true -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true `
  -o .\dist\ThornSinGallery
Copy-Item .\web_gallery -Destination .\dist\ThornSinGallery\web_gallery -Recurse -Force
```

双击 `dist\ThornSinGallery\ThornSinGallery.exe` 即可；`ThornSinGallery.exe audio` 直达声音库。
桌面版需要系统有 WebView2 运行时（Win10/11 一般自带；没装的话微软官网有独立安装包）。

---

## 10. 常见问题

| 现象 | 原因 / 处理 |
| --- | --- |
| 构建报 `找不到 BepInEx\core\...` | 仓库没放在游戏目录下，或第 3 步没做 |
| 游戏左上没有 `Gallery (F9)` | 看 `BepInEx\LogOutput.log` 有没有 `ThornSin Gallery`；杀软可能拦了 `winhttp.dll` |
| 打开面板但列表是空的 | 没跑第 5 步，或 `GalleryData.cs` 没重新生成 |
| 加载组后黑屏 | 该组首个动画可能是测试动画；按 `N`/点动画名换一个，或按 `Z` 重新取景 |
| 鼠标点击不灵 | 本作使用新 Input System，界面以键盘为主：方向键选、`Enter` 加载、`N/P` 换动画、`[ ]` 换皮肤、`PgUp/PgDn` 翻页 |
| 面板太大/太小 | `-` / `=` 实时缩放；或设 `GALLERY_UI_SCALE=1.2` |
| 网页画廊白屏 | 先跑 `build_index.py`；控制台看是否有报错 |
| 声音页没声音 | 没提取音频，或路径不是 `tools\audio_out\{mus,voc,sfx}` |
| 桌面 exe 弹“需要 .NET” | 用了 framework-dependent 发布；按第 9 步加 `--self-contained true` |
| 桌面窗口截图只有一半 | 截图工具没做 DPI 感知；用仓库里的 `tools\shot-window.ps1` |

---

## 11. 游戏更新后要重做哪些

游戏大版本更新后，资源键与 interop 都可能变，按顺序重跑：

1. 启动新版本游戏一次（刷新 `BepInEx\interop`）
2. 第 4 步（重新解包）
3. 第 5 步（重新生成键表）
4. 第 6 步（重新构建插件）
5. 第 7 步（重新生成网页数据）

插件如果加载失败，先看 `BepInEx\LogOutput.log` 里的 `MissingMethod`/`NullReference` 行。

---

## 12. 版权与分发红线

- **不要**把 `extract_tool\output\`、`web_gallery\data\`、`tools\audio_out\` 里的任何文件提交或分享给他人；也不要上传游戏本体、模型、贴图、音频。
- 仓库里只允许技术代码、脚本、文档与少量路径级元数据（如 `catalog_keys.json` 这类资源路径表）。
- 截图里若含游戏画面，仅限本地留档，不要提交到公开仓库。
- 本工具仅供个人使用；游戏素材版权归 ScarletPaper 所有。
