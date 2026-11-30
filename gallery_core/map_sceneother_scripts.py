# -*- coding: utf-8 -*-
# File: map_sceneother_scripts.py
# Author: dsh-agent
# Purpose: 枚举 sceneother bundle 的 MonoScript 映射并统计 MonoBehaviour 脚本分布
# Module: gallery_core
# Revision History:
#   2026-12-01: 初版
import UnityPy, json, collections, os

BP = r'D:\111\game\ThornSin\ThornSin_Data\StreamingAssets\aa\StandaloneWindows64\sceneother_scenes_all.bundle'
OUT = r'D:\111\game\ThornSin\ThornSinGallery\gallery_core\sceneother_scripts.json'

env = UnityPy.load(BP)
scripts = {}
mb = collections.Counter()
for obj in env.objects:
    if obj.type.name == 'MonoScript':
        try:
            d = obj.read()
            scripts[obj.path_id] = (d.m_ClassName, d.m_Namespace)
        except Exception:
            pass
    elif obj.type.name == 'MonoBehaviour':
        tt = obj.read_typetree()
        s = tt.get('m_Script')
        pid = s.get('m_PathID') if isinstance(s, dict) else s
        mb[pid] += 1

print('MonoScript 数量:', len(scripts))
for pid, cnt in mb.most_common(60):
    ns, cn = scripts.get(pid, ('?', '?'))
    full = f'{ns}.{cn}' if ns else cn
    print(f'  path_id={pid} {full}: {cnt}')

json.dump({str(k): {'class': v[0], 'ns': v[1]} for k, v in scripts.items()},
          open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('映射已写', OUT)
