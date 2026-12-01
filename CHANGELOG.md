# 变更日志

## 2026-12-01（迭代 5）

- 战斗演示模式：`G` 开关，按 attack / skill / combo / dash / run / hurt / idle 关键字挑出最多 24 条动画循环演示（`F` 循环 0.5×/1×/1.5×/2×，演示固定 16:9 取景），HUD 显示 `DEMO i/N 动画名 速度`；进入组会被自动退出。
- 桌面/网页分层皮肤：新增 `gallery_core/build_combo_skins.py`，把每组的 `default` + `_fullskin/_origin` + 各分类选中项合并成 `gallery.combo` 皮肤副本（`skeleton.combo.json` + `skins.json`），网页播放器按 `skin: "gallery.combo"` 渲染——修掉了网页/桌面端「default 皮肤没有腿」的问题；`check_combo.js` 校验 75/75 通过。
- 网页默认动画：`pickDefaultAnim()` 优先 `idle`/`idle_birth`/`normal_idle`/`mix_normal`/`run`，避免首帧是测试动画。
- 新增无头验证工具 `gallery_core/cd_shot.js`（CDP：打开页面、点击卡片、截图）与 `bepinex_gallery/tools/desktop_test.ps1`（启动桌面版、按 DPI 缩放截图）。

## 2026-12-01（迭代 4）

- 声音精确匹配：从 `data_assets_all.bundle` 的四个 `Fmod*Data` 资产提取「事件名 → FMOD 事件 GUID」表（373 条），插件订阅 `AnimationState.Event`，按骨骼事件自带的 `audio` 字段（如 `v074.wav`）归一化后调用 `RuntimeManager.PlayOneShot(GUID)`，语音/音效随动画自动播放，日志可查 `sound.play`。
- 界面布局重做：左右侧栏等宽（屏宽 18.5%），渲染窗口在剩余区域按真实宽高比居中；`Z` 循环缩放取景（1/1.5/2/3 倍）。
- 新增 `GallerySound.cs`（生成物，勿手改）与 `tools/extract_fmoddata.py`；`GALLERY_ANIM` 环境变量可按名指定动画，便于测试。

## 2026-12-01（迭代 3）

- 仓库合规调整（版权）：只同步技术代码——新增 LICENSE（MIT + 素材声明）与 docs/getting-started.md（新手完整流程）；游戏截图、反编译导出（dll_surface.txt）移出版本控制并重写历史（main 已 force-push），新增 .gitignore 规则避免再次误提交。
- 新增游戏内声音：winmm `waveOut` 直读 WAV（Unity `AudioClip.Create` 在该 IL2CPP 构建里是空壳，`DownloadHandlerAudioClip` 也无该构造，故绕开 Unity 音频栈）。
- 新增 `Audio` 页签（音乐 12 / 语音 205 / 音效 604，可分页试听），`M` 静音、`K` 停止；加载组时按名字启发式自动放背景乐，关闭面板停止。
- 音频资产不入库：需用 vgmstream 从 FMOD bank 提取到 `tools/audio_out`（README 有命令），或用 `GALLERY_AUDIO_DIR` 指定目录。
- 曲名显示缩短（去前缀与 BPM 后缀）；`GALLERY_AUTO_LOAD` 改为需显式开启（默认不自动加载首组）。

## 2026-12-01（迭代 2）

- 皮肤改为按类别叠加：从 `skins` 名字自动推导类别（饰品/服装/鞋/袜/武器等），每类单选并可自由混搭；修复了原实现只能整套皮肤、导致 default/鞋子组缺腿的问题。
- 界面尺寸与居中修复：实测 IMGUI 绘制空间为 `Screen / DPI 因子`，改为「设计宽度 1600 + `GUI.matrix` 等比缩放」，面板与渲染窗口居中、不再只占左上角；字号提升（label 15 / button 14 / box 14）。
- 尺寸可调：`-` / `=` 实时缩放（0.6–4 倍），或用环境变量 `GALLERY_UI_SCALE` 固定。
- `F9` 增加 IMGUI 键盘通道（输入系统禁用旧输入时仍可呼出）。
- 新增补丁脚本、标定工具与调试开关清理；`GALLERY_ONLY` 支持单组定向加载，便于截图取证。

## 2026-12-01

- Phase 0：确认游戏版本 v0.7.5（Unity 2020.3.27f1c1 IL2CPP）；以 ThornSin-Trainer-Toolbox v1.0 的 BepInEx 6.0.0-be.697 套件完成注入底座安装；冒烟测试通过，存档哈希与安装前一致。
- Phase 1：UnityPy 1.25.4 解包 cg / characterres_player / characterres_enemy 三个 bundle（693/493/3825 对象）；生成 `web_gallery/data/index.json` 130 项（Spine 76 组 + 静态帧组 3 + 单图 51）；网页画廊接入 spine-player 4.2.120（与游戏 4.2.20 数据兼容），76 组批量解析全通过、无头浏览器渲染 SUCCESS。
- Phase 2：完成游戏内画廊插件（BepInEx 6 IL2CPP，C# net6.0）：catalog 二进制键表解析 + 76 组 SkeletonDataAsset 键重映射；SkeletonAnimation + RenderTexture 渲染；三栏 OnGUI 界面（分类/组/动画/皮肤）；F9 与鼠标交互；`GALLERY_TEST_ALL` 全量自检 76/76 通过。
- Phase 3：存档零影响与卸载回滚测试通过；补齐 README、使用手册、验收报告与截图；计划书归档。

## 2026-12-01（第 6 轮：布局修复 + 桌面端查看器面板）

- 游戏内：viewer 取景改按 mesh bounds（修复 `_baseSize` 被骨架像素宽度污染导致的 2785 倍缩放、画面极小）；RT 宽高比与皮肤切换解耦；缩放 `-`/`=` 可调并持久化到 `ui-scale.txt`；演示固定 16:9；cue 过短或含逗号时丢弃（修掉 `h -> attackSoundEnemy.wav` 误匹配）。
- 合成皮肤补 `skin-base`（眼/脸附件所在皮肤），修部分 CG 无五官。
- 网页/桌面端：查看器新增右侧面板（动画列表直接切换、皮肤分类下拉）；`/api/combo` 生成分类组合皮肤文件；默认动画按分类选择（CG/敌组取首段，玩家组取 idle）。
- 已知：桌面端分类下拉暂为只读（切换仍在修）。

