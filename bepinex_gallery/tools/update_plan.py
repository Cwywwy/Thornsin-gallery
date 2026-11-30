import io, sys
p = r'D:\111\game\ThornSin\ThornSinGallery\.github\plans\2026-12-01-thornsin-gallery.md'
src = open(p, encoding='utf-8').read()

old_status = '- 状态：执行中（Phase 0 ✅ 完成 / Phase 1 ✅ 完成 / Phase 2 进行中 / Phase 3 待开始）'
new_status = '- 状态：已完成（Phase 0 ✅ / Phase 1 ✅ / Phase 2 ✅ / Phase 3 ✅，2026-12-01 归档到 .github/plans/done/）'
assert old_status in src
src = src.replace(old_status, new_status, 1)

old_p2 = '### Phase 2 游戏内画廊插件（核心，预期 3-6 小时，不保证一次成功）'
new_p2 = '### Phase 2 游戏内画廊插件（核心）✅ 已完成'
assert old_p2 in src
src = src.replace(old_p2, new_p2, 1)

old_p3 = '### Phase 3 验收与收尾（预期 0.5 小时）'
new_p3 = '### Phase 3 验收与收尾 ✅ 已完成'
assert old_p3 in src
src = src.replace(old_p3, new_p3, 1)

anchor = '- **产出**：bepinex_gallery 源码 + 编译 DLL + 安装/卸载脚本。'
p2_result = '''- **实际结果（2026-12-01）**：
  - 环境：本地 .NET SDK 6.0.428（tools/dotnet-sdk/，未动系统目录）；插件直接引用 BepInEx core/interop 程序集，无需 nuget。
  - 实现：`bepinex_gallery/GalleryPlugin.cs`（`BasePlugin.Load()` 挂 `GalleryBehaviour`）+ `GalleryBehaviour.cs`（约 800 行，全 GUI.* 立即模式 UI：三栏布局 = 分类页签/组列表、中央渲染窗、动画与皮肤列表；`Addressables.LoadAssetAsync<SkeletonDataAsset>` → `SkeletonAnimation` + 正交相机 + RenderTexture；按 MeshRenderer.bounds 自适应纵横比与取景，皮肤切换后重取景）。
  - 键表：真实 Addressables 键来自 catalog.json 的二进制键表（脚本 `parse_catalog_full.py` + `remap_keys.py`），生成 `GalleryData.cs`（76 组：CG 17 / Player 5 / Enemy 54）。
  - 关键结论：①本作 Active Input Handling=Input System，IMGUI 鼠标事件不可靠 → 以键盘（Keyboard.current + IMGUI KeyDown 双通道）为主、鼠标点击为辅；②GUILayout 被 IL2CPP strip（GUILayoutEntry 缺失）→ 只用 GUI.* 立即模式；③`AsyncOperationHandle.IsValid()` 对 default 值抛 NRE → 自维护布尔；④Spine 数据 4.2.20 与游戏内 spine-unity 4.2 运行时原生兼容。
  - 验证：`GALLERY_TEST_ALL=1` 全量自检 **76/76 组加载成功（ok=76 fail=0）**，每组动画/皮肤枚举正常；截图抽验 CG（HCG01、Breastfeeding_01）、玩家（Player01：idle + _fullskin/_origin）、敌人（Boss_04_H01、H_020）渲染正确。
  - 安装 = 复制 `ThornSinGallery.dll`（+pdb）到 `BepInEx/plugins/ThornSinGallery/`；卸载 = 删除该目录。
- **产出**：bepinex_gallery 源码 + 编译 DLL + 安装/卸载脚本。'''
assert anchor in src
src = src.replace(anchor, p2_result, 1)

anchor3 = '- 测试报告、README、CHANGELOG、计划归档到 .github/plans/done/。'
p3_result = '''- 测试报告、README、CHANGELOG、计划归档到 .github/plans/done/。
- **实际结果（2026-12-01）**：存档零影响（gamedata00.save SHA256 C7973F56… 与安装前基线一致、globaldata.save B441F27E… 一致）；卸载回滚测试通过（移走插件目录后游戏正常启动，仅 Trainer 加载、无报错，恢复后正常）；验收报告 `tests/reports/2026-12-01-07-38.report-1.md`；截图 `tests/reports/shot-gallery-*.png`。已知限制：标题界面鼠标点击偶发不灵，操作以 F9 + 键盘为主。'''
assert anchor3 in src
src = src.replace(anchor3, p3_result, 1)

open(p, 'w', encoding='utf-8', newline='\n').write(src)
print('plan updated')
