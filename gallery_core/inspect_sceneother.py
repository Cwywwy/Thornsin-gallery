# -*- coding: utf-8 -*-
# File: inspect_sceneother.py
# Author: dsh-agent
# Purpose: 辨识 sceneother bundle 内未知脚本类，并导出 CGCtrl/DialogueEvent 实例概览
# Module: gallery_core
# Revision History:
#   2026-12-01: 初版
import UnityPy, json, collections

BP = r'D:\111\game\ThornSin\ThornSin_Data\StreamingAssets\aa\StandaloneWindows64\sceneother_scenes_all.bundle'
env = UnityPy.load(BP)

# 建立 path_id -> 对象查找
objs_by_pid = {}
for obj in env.objects:
    objs_by_pid.setdefault(obj.path_id, []).append(obj)

def gameobject_name(pptr):
    if not isinstance(pptr, dict):
        return None
    pid = pptr.get('m_PathID')
    for o in objs_by_pid.get(pid, []):
        if o.type.name == 'GameObject':
            try:
                return o.read().m_Name
            except Exception:
                return None
    return None

UNKNOWN = [-7030229213176759517, 7292074621909112818, -8629670940306736029,
           -6482561452368747536, 5162523648560857710, 4554676352285796699,
           -6123209036660115946]
print('===== 未知脚本样例 typetree 键 ====="')
seen = set()
for obj in env.objects:
    if obj.type.name != 'MonoBehaviour':
        continue
    tt = obj.read_typetree()
    s = tt.get('m_Script')
    pid = s.get('m_PathID') if isinstance(s, dict) else s
    if pid in UNKNOWN and pid not in seen:
        seen.add(pid)
        keys = [k for k in tt.keys() if k not in ('m_Script', 'm_EditorHideFlags', 'm_Enabled', 'm_EditorClassIdentifier', 'm_GameObject')]
        gname = gameobject_name(tt.get('m_GameObject'))
        print(f'--- script {pid} | GameObject={gname}')
        print(f'    字段: {keys[:20]}')
        if len(seen) == len(UNKNOWN):
            break

print('\n===== CGCtrl (path_id=2) 实例 =====')
cgctrls = []
for obj in env.objects:
    if obj.type.name != 'MonoBehaviour':
        continue
    tt = obj.read_typetree()
    s = tt.get('m_Script')
    pid = s.get('m_PathID') if isinstance(s, dict) else s
    if pid == 2:
        cgctrls.append((obj.path_id, gameobject_name(tt.get('m_GameObject')), tt))
print(f'共 {len(cgctrls)} 个')
for pid, gname, tt in cgctrls[:12]:
    interesting = {k: (v if not isinstance(v, (dict, list)) or len(str(v)) < 120 else str(v)[:120] + '…')
                   for k, v in tt.items()
                   if k in ('ani', 'skeleton', 'inputCtrl', 'loopTime', 'endGameOnEnd', 'm_Name', 'progress')}
    print(f'  obj={pid} GO={gname} {interesting}')
# 保存全部 CGCtrl typetree 供后续
with open(r'D:\111\game\ThornSin\ThornSinGallery\gallery_core\cgctrl_instances.json', 'w', encoding='utf-8') as f:
    json.dump([{'path_id': p, 'go': g, 'tree': t} for p, g, t in cgctrls], f, ensure_ascii=False, indent=1)
print('CGCtrl typetree 已写 gallery_core/cgctrl_instances.json')
