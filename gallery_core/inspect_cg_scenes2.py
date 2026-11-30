# -*- coding: utf-8 -*-
# File: inspect_cg_scenes2.py
# Author: dsh-agent
# Purpose: 按 (m_FileID,m_PathID) 精确统计 sceneother 脚本引用；导出真 CGCtrl 字段；重建 cg bundle 脚本映射
# Module: gallery_core
# Revision History:
#   2026-12-01: 初版
import UnityPy, json, collections

SCENEOTHER = r'D:\111\game\ThornSin\ThornSin_Data\StreamingAssets\aa\StandaloneWindows64\sceneother_scenes_all.bundle'
CG_BUNDLE = r'D:\111\game\ThornSin\ThornSin_Data\StreamingAssets\aa\StandaloneWindows64\cg_assets_all.bundle'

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

# 1) cg bundle 脚本映射
env_cg, by_pid_cg = build_index(CG_BUNDLE)
cg_scripts = {}
for obj in env_cg.objects:
    if obj.type.name == 'MonoScript':
        try:
            d = obj.read()
            cg_scripts[obj.path_id] = (d.m_ClassName, d.m_Namespace)
        except Exception:
            pass
json.dump({str(k): {'class': v[0], 'ns': v[1]} for k, v in cg_scripts.items()},
          open(r'D:\111\game\ThornSin\ThornSinGallery\gallery_core\cg_scripts.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print(f'cg bundle MonoScript: {len(cg_scripts)} 个')
for pid, (cn, ns) in sorted(cg_scripts.items()):
    print(f'  cg pid={pid} {ns}.{cn}')

# 2) sceneother 精确 (fileID,pid) 统计
env, by_pid = build_index(SCENEOTHER)
mb = collections.Counter()
cgctrl_objs = []
for obj in env.objects:
    if obj.type.name != 'MonoBehaviour':
        continue
    tt = obj.read_typetree()
    s = tt.get('m_Script')
    if not isinstance(s, dict):
        continue
    key = (s.get('m_FileID'), s.get('m_PathID'))
    mb[key] += 1
    if key[1] == 2:
        cgctrl_objs.append((obj, tt, key))

print('\nsceneother (fileID,pid) top 50:')
for (fid, pid), cnt in mb.most_common(50):
    tag = cg_scripts.get(pid, None)
    tag = f'={tag[1]}.{tag[0]}' if tag else ''
    print(f'  fileID={fid} pid={pid} x{cnt}{tag}')

print('\npid==2 的 MonoBehaviour（CGCtrl 候选）:')
for obj, tt, key in cgctrl_objs:
    gname = go_name(by_pid, tt.get('m_GameObject'))
    nkeys = len([k for k in tt.keys() if k not in ('m_Script','m_EditorHideFlags','m_Enabled','m_EditorClassIdentifier','m_GameObject','m_Name')])
    print(f'  obj={obj.path_id} fileID={key[0]} GO={gname} 业务字段数={nkeys}')

# 3) 导出真 CGCtrl（业务字段多的）
print('\n真 CGCtrl 字段样张:')
for obj, tt, key in cgctrl_objs:
    nkeys = len([k for k in tt.keys() if k not in ('m_Script','m_EditorHideFlags','m_Enabled','m_EditorClassIdentifier','m_GameObject','m_Name')])
    if nkeys < 5:
        continue
    gname = go_name(by_pid, tt.get('m_GameObject'))
    print(f'--- obj={obj.path_id} GO={gname}')
    for k, v in tt.items():
        if k in ('m_Script','m_EditorHideFlags','m_Enabled','m_EditorClassIdentifier','m_GameObject','m_Name'):
            continue
        vs = str(v)
        if len(vs) > 140:
            vs = vs[:140] + '…'
        print(f'    {k} = {vs}')
