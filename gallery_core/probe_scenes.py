# -*- coding: utf-8 -*-
# File: probe_scenes.py
# Author: dsh-agent
# Purpose: 定位 7 个 CG 场景在哪些 bundle 中，并列出场景 bundle 内的对象构成
# Module: gallery_core
# Revision History:
#   2026-12-01: 初版
import sys, os
import UnityPy

AA_DIR = sys.argv[1]
TARGETS = [
    "Assets/Scenes/CG000.unity", "Assets/Scenes/CG001.unity", "Assets/Scenes/CG002.unity",
    "Assets/Scenes/CG_Girl01.unity", "Assets/Scenes/CG_Goblin01.unity",
    "Assets/Scenes/CG_GoblinRide.unity", "Assets/Scenes/CG_Boss04End01.unity",
]
BUNDLES = [
    "scene0_scenes_all.bundle", "scene1_scenes_all.bundle", "scene2_scenes_all.bundle",
    "scene3_scenes_all.bundle", "scene4_scenes_all.bundle",
    "sceneother_scenes_all.bundle", "scenestory_scenes_all.bundle",
]

def is_unity_scene_obj(obj):
    # 场景对象在 UnityPy 中 type 为 Scene
    return getattr(obj, 'type', None) is not None and obj.type.name == 'Scene'

for bname in BUNDLES:
    bp = os.path.join(AA_DIR, bname)
    if not os.path.exists(bp):
        print(f"{bname}: 文件不存在")
        continue
    print(f"\n===== {bname} ({os.path.getsize(bp)/1048576:.1f}MB) =====")
    try:
        env = UnityPy.load(bp)
    except Exception as e:
        print(f"  打开失败: {e}")
        continue
    found = {}
    other_objs = {}
    for obj in env.objects:
        cpath = getattr(obj, 'container', None)
        # UnityPy 容器路径在读取路径信息时可用
        paths = getattr(obj, 'container_paths', None)
        type_name = obj.type.name
        if type_name == 'Scene':
            found[obj.path_id] = 'Scene'
        else:
            other_objs[type_name] = other_objs.get(type_name, 0) + 1
    if found:
        print(f"  场景对象 {len(found)} 个")
    # 通过 container 获取所有含 .unity 的键
    unity_keys = []
    for k in getattr(env, 'container', {}).keys():
        if str(k).endswith('.unity'):
            unity_keys.append(k)
    for k in unity_keys:
        print(f"  container: {k}")
    # 对象类型统计（前 15）
    top = sorted(other_objs.items(), key=lambda kv: -kv[1])[:15]
    print(f"  其他对象类型: {top}")
    if not found and not unity_keys:
        print("  (无场景对象)")
