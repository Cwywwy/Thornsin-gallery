# 变更日志

## 2026-12-01

- Phase 0：确认游戏版本 v0.7.5（Unity 2020.3.27f1c1 IL2CPP）；以 ThornSin-Trainer-Toolbox v1.0 的 BepInEx 6.0.0-be.697 套件完成注入底座安装；冒烟测试通过，存档哈希与安装前一致。
- Phase 1：UnityPy 1.25.4 解包 cg / characterres_player / characterres_enemy 三个 bundle（693/493/3825 对象）；生成 `web_gallery/data/index.json` 130 项（Spine 76 组 + 静态帧组 3 + 单图 51）；网页画廊接入 spine-player 4.2.120（与游戏 4.2.20 数据兼容），76 组批量解析全通过、无头浏览器渲染 SUCCESS。
- Phase 2：完成游戏内画廊插件（BepInEx 6 IL2CPP，C# net6.0）：catalog 二进制键表解析 + 76 组 SkeletonDataAsset 键重映射；SkeletonAnimation + RenderTexture 渲染；三栏 OnGUI 界面（分类/组/动画/皮肤）；F9 与鼠标交互；`GALLERY_TEST_ALL` 全量自检 76/76 通过。
- Phase 3：存档零影响与卸载回滚测试通过；补齐 README、使用手册、验收报告与截图；计划书归档。
