# -*- coding: utf-8 -*-
# File: inspect_cg_scenes.py
# Author: dsh-agent
# Purpose: 修正 CGCtrl 实例筛选（同文件 m_FileID=0），并检查 scenestory bundle 的 DialogueEvent 分布
# Module: gallery_core
# Revision History:
#   2026-12-01: 初版
import UnityPy, json, collections

SCENEOTHER = r'D:\111\game\ThornSin\ThornSin_Data\StreamingAssets\aa\StandaloneWindows64\sceneother_scenes_all.bundle'
STORY = r'D:\111\game\ThornSin\ThornSin_Data\StreamingAssets\aa\StandaloneWindows64\scenestory_scenes_all.bundle'

def build_index(bp):
    env = UnityPy.load(bp)
    by_pid = {}
    for obj in env.objects:
        by_pid.setdefault(obj.path_id, []).append(obj)
    return env, by_pid

def go_name(by_pid, pptr):
    if not isinstance(pptr, dict):
        return None
    for o in by_pid.get(pptr.get('m_PathID'), []):
        if o.type.name == 'GameObject':
            try:
                return o.read().m_Name
            except Exception:
                return None
    return None

env, by_pid = build_index(SCENEOTHER)
print('===== sceneother 真 CGCtrl（同文件 pid=2）=====')
n = 0
for obj in env.objects:
    if obj.type.name != 'MonoBehaviour':
        continue
    tt = obj.read_typetree()
    s = tt.get('m_Script')
    if not isinstance(s, dict) or s.get('m_FileID') != 0 or s.get('m_PathID') != 2:
        continue
    n += 1
    gname = go_name(by_pid, tt.get('m_GameObject'))
    keys = [k for k in tt.keys() if k not in ('m_Script','m_EditorHideFlags','m_Enabled','m_EditorClassIdentifier','m_GameObject','m_Name')]
    print(f'  obj={obj.path_id} GO={gname} 字段数={len(keys)}')
    print(f'    字段: {keys}')
    if n >= 10:
        break
print(f'真 CGCtrl 总数: 需全量统计')

env2, by_pid2 = build_index(STORY)
print('\n===== scenestory MonoScript 映射 =====')
scripts = {}
mb = collections.Counter()
for obj in env2.objects:
    if obj.type.name == 'MonoScript':
        try:
            d = obj.read()
            scripts[obj.path_id] = (d.m_ClassName, d.m_Namespace)
        except Exception:
            pass
    elif obj.type.name == 'MonoBehaviour':
        tt = obj.read_typetree()
        s = tt.get('m_Script')
        if isinstance(s, dict):
            mb[(s.get('m_FileID'), s.get('m_PathID'))] += 1
for (fid, pid), cnt in mb.most_common(30):
    ns, cn = scripts.get(pid, ('?','?'))
    print(f'  fileID={fid} pid={pid} {ns}.{cn}: {cnt}')
