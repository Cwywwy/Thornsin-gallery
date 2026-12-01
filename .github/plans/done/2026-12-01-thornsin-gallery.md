# ThornSin 画廊工具 执行计划书

- 创建日期：2026-12-01
- 项目目录：`D:\111\game\ThornSin\ThornSinGallery\`
- 状态：已完成（Phase 0 ✅ / Phase 1 ✅ / Phase 2 ✅ / Phase 3 ✅，2026-12-01 归档到 .github/plans/done/）
- 分支策略：项目内 git init，主干 main，工作分支 feature/gallery-mod

## 1. 目标与范围

为 Unity IL2CPP 游戏 ThornSin（ScarletPaper 制作，本机版本对应 v0.7.5）制作画廊/观看工具：

- 浏览全部 CG（静态图），按场景/章节分类，不漏不重；
- 播放 ACT 动作动画（角色 Spine 骨骼动画 / CG 演出）；
- 游戏内随时呼出画廊（快捷键），不重启游戏；
- 游戏本体零影响（可正常游玩、存档不受影响）。

范围外：剧情文本回想、音频提取播放、向他人分发素材（仅个人使用）。

## 2. 需求访谈结论（已与用户确认）

| 维度 | 结论 |
| --- | --- |
| 目标 | CG 图 + ACT 动作动画都要，随时能看能播 |
| 输出格式 | 先找 GitHub 现成方案，找不到就做游戏内 Mod（用户答「先5后3」） |
| 约束 | 允许修改游戏目录装入 Mod 加载器；游戏必须仍能正常玩 |
| 成功标准 | 全部 CG 可浏览且分类清楚；动作动画可播放；游戏内随时呼出画廊；游戏本体零影响 |
| 风险点 | 用户已全部接受：周期长不保证成功、版本更新需维护、仅个人使用、杀软白名单、可降级为解包+独立画廊 |

## 3. 环境与版本

| 项 | 值 | 说明 |
| --- | --- | --- |
| 游戏引擎 | Unity 2020.3.27（IL2CPP） | exe FileVersion 确认 |
| 资源结构 | Addressables bundle | cg_assets_all.bundle（719MB）为 CG 包；characterres_assets_player/enemy 为角色动画包 |
| 资源类型 | Sprite/Texture2D、Spine（SpineAtlasAsset/SkeletonDataAsset）、Timeline、AnimationClip | 来自 catalog.json m_resourceTypes |
| Python | 3.4.4（C:\Python34） | **过旧，本计划不依赖 Python**；需要脚本时用 Node |
| Node | v26.13.1 | 用于索引/静态服务器脚本 |
| .NET | dotnet 已安装（SDK 版本执行时确认，需 ≥6.0） | 用于构建 BepInEx 插件与 AssetRipper |
| 磁盘 | D 盘剩余 532.3 GB | 解包全量约 10-30 GB，充足 |
| 存档 | `%USERPROFILE%\AppData\LocalLow\ScarletPaper\ThornSin` | 已有 gamedata00.save，验收时备份对比 |
| 已有痕迹 | imgui.ini 含 `[thornsin_cheat]` 窗口 | 证明 ImGui 游戏内覆盖层在本机可行；BepInEx 目前未安装 |

## 4. 技术侦察结论

- GitHub 现成工具：**[hqzzlys/ThornSin-Trainer-Toolbox](https://github.com/hqzzlys/ThornSin-Trainer-Toolbox)**（v1.0，MIT）——专为 ThornSin v0.7.5 制作的 BepInEx 工具箱：F5 游戏内中文面板、资源清单扫描导出、内嵌 AssetRipper 资源查看、FMOD 音频提取，含安装/卸载器。**它证明了 BepInEx 在本游戏可用，但没有画廊功能**，故采用「复用其底座 + 自研画廊」路线。
- CG 资源形态：Timeline 演出（TimelineAsset + Cinemachine + Spine + Sprite），ACT 动作为 Spine 骨骼动画。外部播放 Spine 可用浏览器版 spine-player；游戏内播放走游戏自身的播放系统。
- 方案定稿：
  1. **先解包 + 独立网页画廊**（快速见效，也是降级兜底）；
  2. **再做游戏内 BepInEx 画廊插件**（主目标，F9 呼出，调游戏自身系统播放）。

### Phase 2 前置侦察结论（2026-12-01 实测）

- **CG 场景位置**：7 个 CG 场景（Assets/Scenes/{CG000,CG001,CG002,CG_Girl01,CG_Goblin01,CG_GoblinRide,CG_Boss04End01}.unity）全部位于 `sceneother_scenes_all.bundle`（133.8MB，含 Title/Loading/Settlement/Opening/Home 等）；scene0-4 为关卡、scenestory 为 LvStory000-002。
- **游戏内脚本地图**（Il2CppDumper v6.7.46 全量 dump 在 docs/references/il2cpp_dump/）：CG 播放核心类 = `CGCtrl`（ACT 场景控制器：ani/skeleton/inputCtrl/progress 等）、`CGCtrlSimple`、`EnteractCGCtrl`（互动 ACT：progressBar/ChangeSkin/ColiderCheck）；`GameManager.MoveToEndCG()`/`MoveBackToScene()`；`DialogueEvent`（playOnStart/dialogueGraph/onEndEvent，cg_assets_all 内 prefab，运行时实例化）；`BigDialogueUI` 对话系统。
- **资源加载键（决定性）**：Addressables 目录中每个 Spine 角色都有现成 **SkeletonDataAsset 资产**（Spine.Unity），路径键 = 资产路径。共 **76 组**：CG 17 组（`Assets/ResThornSin/Art/CG/<组>/<组>_SkeletonData.asset`：HCG01/HCG01_ride/HCG00/HCG02/Breastfeeding01/GoblinCG01/NPC_H_001-003/PassageCG01-02/Remember1/shop_cg_01-05）、玩家 5 组（Player01/respawn/Menu_Stand/Mouth/vagina）、敌人 54 组（Boss_01-04 各战斗+H 变体、Enemy_001-020 各战斗+H 变体及 Boss_04 攻击物件）。资产自带 atlas/material/贴图依赖链。
- **插件架构定稿（L2 资源直载路线）**：`Addressables.LoadAssetAsync<SkeletonDataAsset>(路径键)` → 新建 GameObject + `AddComponent<SkeletonAnimation>()`（spine-unity 运行时，游戏内置）→ `AnimationState.SetAnimation(0, 动画名, loop)`。动画名运行时从 SkeletonDataAsset.GetSkeletonData(false).Animations 枚举，无需内置清单。UI 用 Unity OnGUI（零第三方依赖，比 ImGui 稳）；F9 呼出、分类列表 + 动画列表 + 播放控制。不加载 CG 场景（避免游戏状态副作用），CG/ACT 统一走 Spine 直载。

## 5. 模块划分

| 模块 | 职责 | 交互方式 | 状态 |
| --- | --- | --- | --- |
| gallery_core（Core） | 资源索引数据模型：CG/动画清单、分类、资产路径映射（JSON schema + Node 索引构建脚本） | 被 web_gallery 与 bepinex_gallery 共同消费 | 新增 |
| extract_tool | 调用 AssetRipper 解包 cg/characterres bundle，导出 PNG 与 Spine JSON/atlas，生成索引 | 产出 → gallery_core 索引 + web_gallery/assets | 新增 |
| web_gallery | 静态网页画廊：分类缩略图、大图浏览、Spine 动画播放，本地静态服务器 | 消费 gallery_core 索引 | 新增 |
| bepinex_gallery | 游戏内画廊插件（C# net6.0，BepInEx 6 IL2CPP + Il2CppInterop，ImGui UI，F9 呼出，调用游戏自身 CG/Spine 播放系统） | 游戏运行时加载；独立于 web_gallery | 新增 |
| docs | 计划书、README、CHANGELOG、测试报告、第三方许可说明 | — | 新增 |

Core 稳定、Modules 可独立启停：卸载 web_gallery 不影响插件，反之亦然。

## 6. 阶段拆分

### Phase 0 侦察与地基（预期 0.5-1 小时）
- 确认游戏精确版本（0.7.x 具体值）；备份存档与游戏关键文件清单；
- 下载并安装 ThornSin-Trainer-Toolbox v1.0（或等价 BepInEx 6 IL2CPP 包）到游戏目录，验证游戏正常启动、F5 面板可用、主线与存档无损；
- 克隆工具箱源码仓库到 docs/references/ 作为逆向参考（MIT）。
- **完成标准**：BepInEx 就绪；游戏启动、游玩、存档全正常（与安装前行为一致）。
- **产出**：安装说明、验证记录、游戏目录变更清单。
- **实际结果**：BepInEx 6.0.0-be.697 注入成功，ThornSin Trainer 1.0.0 加载（F5 面板），游戏正常退出，存档前后哈希一致。

### Phase 1 资源清点与外部网页画廊（预期 1-2 小时）✅ 已完成
- AssetRipper 解包 cg_assets_all.bundle 与 characterres_assets_player/enemy.bundle；→ 实际采用 UnityPy 1.25.4（随包 AssetRipper 无 CLI），产出 _images/_textassets/_typetree/manifest.json；
- Node 脚本建立 CG 清单（分组/命名/路径）与 Spine 动画清单；
- 制作静态网页画廊：分类、缩略图、大图、Spine 动画播放（spine-web-player 4.2.120，与游戏数据 spine 4.2.20 原生兼容），Node 本地静态服务器启动脚本。
- **完成标准**：浏览器中可分类浏览全部 CG；Spine 动作可播放；清单与 AssetRipper 导出对账无漏。
- **产出**：web_gallery 全量静态站点 + 索引 JSON。
- **实际结果**：index.json 130 项（spine_cg 17 / spine_enemy 55 / spine_player 4 / stills_cg 3 帧组 / stills_other 51）；76 组 Spine 骨架经 check_all.js 批量解析全部 OK；无头 Edge 真实渲染 SUCCESS；服务器 130 缩略图全部 200。

### Phase 2 游戏内画廊插件（核心）✅ 已完成
- 已完成：逆向定位（CG 场景位置、CGCtrl/DialogueEvent 体系、76 组 SkeletonDataAsset 路径键）——见上文「Phase 2 前置侦察结论」；
- 构建环境：本地安装 .NET 6 SDK（`tools/dotnet-sdk/`，不动系统目录）；
- 编写 GalleryPlugin（C# net6.0，BepInEx 6 IL2CPP + Il2CppInterop）：
  - F9 呼出/关闭 Unity OnGUI 画廊 UI（分类列表：CG 17 / 玩家 5 / 敌人 54）；
  - `Addressables.LoadAssetAsync<SkeletonDataAsset>` + `SkeletonAnimation` 播放所选动画（运行时枚举动画名）；
  - 退出时销毁临时对象、恢复输入状态，全程不触碰存档；
- 安装 = 编译 DLL 复制到 `BepInEx/plugins/ThornSinGallery/`，卸载 = 删除该目录。
- **完成标准**：游戏内随时呼出；全部 CG 可播；ACT 动作可播；退出画廊后游戏零影响。
- **实际结果（2026-12-01）**：
  - 环境：本地 .NET SDK 6.0.428（tools/dotnet-sdk/，未动系统目录）；插件直接引用 BepInEx core/interop 程序集，无需 nuget。
  - 实现：`bepinex_gallery/GalleryPlugin.cs`（`BasePlugin.Load()` 挂 `GalleryBehaviour`）+ `GalleryBehaviour.cs`（约 800 行，全 GUI.* 立即模式 UI：三栏布局 = 分类页签/组列表、中央渲染窗、动画与皮肤列表；`Addressables.LoadAssetAsync<SkeletonDataAsset>` → `SkeletonAnimation` + 正交相机 + RenderTexture；按 MeshRenderer.bounds 自适应纵横比与取景，皮肤切换后重取景）。
  - 键表：真实 Addressables 键来自 catalog.json 的二进制键表（脚本 `parse_catalog_full.py` + `remap_keys.py`），生成 `GalleryData.cs`（76 组：CG 17 / Player 5 / Enemy 54）。
  - 关键结论：①本作 Active Input Handling=Input System，IMGUI 鼠标事件不可靠 → 以键盘（Keyboard.current + IMGUI KeyDown 双通道）为主、鼠标点击为辅；②GUILayout 被 IL2CPP strip（GUILayoutEntry 缺失）→ 只用 GUI.* 立即模式；③`AsyncOperationHandle.IsValid()` 对 default 值抛 NRE → 自维护布尔；④Spine 数据 4.2.20 与游戏内 spine-unity 4.2 运行时原生兼容。
  - 验证：`GALLERY_TEST_ALL=1` 全量自检 **76/76 组加载成功（ok=76 fail=0）**，每组动画/皮肤枚举正常；截图抽验 CG（HCG01、Breastfeeding_01）、玩家（Player01：idle + _fullskin/_origin）、敌人（Boss_04_H01、H_020）渲染正确。
  - 安装 = 复制 `ThornSinGallery.dll`（+pdb）到 `BepInEx/plugins/ThornSinGallery/`；卸载 = 删除该目录。
- **产出**：bepinex_gallery 源码 + 编译 DLL + 安装/卸载脚本。

### Phase 3 验收与收尾 ✅ 已完成
- 双端验收（网页画廊 + 游戏内插件）按成功标准逐项核对；
- 游戏本体零影响验证（存档备份前后对比、无插件状态行为一致）；
- 测试报告、README、CHANGELOG、计划归档到 .github/plans/done/。
- **实际结果（2026-12-01）**：存档零影响（gamedata00.save SHA256 C7973F56… 与安装前基线一致、globaldata.save B441F27E… 一致）；卸载回滚测试通过（移走插件目录后游戏正常启动，仅 Trainer 加载、无报错，恢复后正常）；验收报告 `tests/reports/2026-12-01-07-38.report-1.md`；截图 `tests/reports/shot-gallery-*.png`。已知限制：标题界面鼠标点击偶发不灵，操作以 F9 + 键盘为主。

## 7. 测试策略

- 本体零影响：安装前后分别启动游戏进入同一存档对比行为；卸载回滚测试；
- 画廊完整性：CG 总数/分类与 AssetRipper 清单对账，无漏无重；
- 播放测试：每种 CG 类型抽样播放；Spine 动画循环/切换/退出；
- 边界用例：空场景呼出、战斗中呼出、CG 播放中切场景、连续呼出/关闭；
- 失败详情写入 tests/reports/<时间戳>.report-<次数>.md，全部通过才交付。

## 8. 风险与限制

| 风险 | 应对 |
| --- | --- |
| IL2CPP 逆向不确定，CG 播放系统定位困难 | 用户已接受；Phase 1 外部画廊保底；最多两轮降级尝试 |
| 游戏版本非 0.7.5 或后续更新 | Phase 0 先精确核对版本；插件锁定 v0.7.5 并在 README 注明 |
| BepInEx 被杀软拦截 | 安装时提示白名单（用户已接受） |
| Spine 版本差异导致外部播放器不兼容 | 以 AssetRipper 导出版本实测为准，必要时选对应 spine-player 版本 |
| 版权 | 仅个人使用、不分发素材；项目仓库不含任何提取资源 |

## 9. 预计新增/修改/删除文件清单

新增（`D:\111\game\ThornSin\ThornSinGallery\`）：
- `.github/plans/2026-12-01-thornsin-gallery.md`（本计划）
- `README.md`、`CHANGELOG.md`、`.gitignore`
- `gallery_core/index_schema.json`、`gallery_core/index_builder.mjs`
- `extract_tool/`（AssetRipper 下载与调用脚本）
- `web_gallery/index.html`、`web_gallery/app.js`、`web_gallery/style.css`、`web_gallery/start_server.mjs`、`web_gallery/data/*.json`
- `bepinex_gallery/`（csproj、Plugin 源码、JSON 索引、安装脚本）
- `docs/references/`（工具箱源码克隆等参考）
- `tests/reports/*`

修改（游戏目录 `D:\111\game\ThornSin\`，全部可逆、可卸载）：
- 新增 `BepInEx/`、`winhttp.dll`、`doorstop_config.ini`、`changelog.txt` 等 BepInEx 加载器文件
- 游戏原始文件一律不改、不删

删除：无（卸载 = 移除上述新增文件即还原）。

## 10. 交付与验收标准（对应访谈结论）

1. 网页画廊可分类浏览全部 CG，无漏无重 → 对应「全部 CG 可浏览且分类清楚」；
2. Spine ACT 动作在网页与游戏内均可播放 → 对应「动作动画可播放」；
3. 游戏内 F9 随时呼出画廊 → 对应「游戏内随时呼出画廊」；
4. 卸载后游戏目录恢复原状、存档无变化 → 对应「游戏本体零影响」。

## 后续迭代记录

- 迭代 2（2026-12-01）：皮肤按类别叠加（自动从 names 推导类别，可混搭）；回归 76/76 通过。
- 迭代 2（2026-12-01）：界面尺寸改为「设计宽 1600 + GUI.matrix 等比缩放」，居中修复、字号提升、支持 -/= 与 `GALLERY_UI_SCALE` 调节。
- 待办：游戏内/网页画廊音频接入（FMOD 或 wav 提取）；独立外部画廊 exe（Electron/Tauri）。
- 迭代 3（2026-12-01 晚）：游戏内声音（FMOD bank → vgmstream 提取 → winmm waveOut 播放，Audio 页签）；外部独立版改为 .NET 6 + WebView2 自包含 exe（Electron 运行时下载失败）；提交 2463110 并推送 main。
- 迭代 3 合规：仓库仅保留技术代码；截图与反编译产物移出并重写历史；新增 LICENSE 与 docs/getting-started.md；main 重写为 a8352e0 并 force-push。

## 10. 后续迭代记录（2026-12-01）

- 迭代 2：分层皮肤（类别叠加）、界面尺寸/居中/字号修复、`GALLERY_UI_SCALE`、F9 IMGUI 键盘通道。
- 迭代 3：仓库版权合规（只同步技术部分、历史重写）、新手文档、游戏内音频（waveOut 播放 wav，Audio 页签）、桌面版 WebView2 宿主（自包含 exe）。
- 迭代 4：声音事件精确匹配（FMOD 事件 GUID 表 + `AnimationState.Event`）、左右侧栏等宽并居中渲染、`Z` 缩放循环。
