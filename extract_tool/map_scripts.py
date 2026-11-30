# File: map_scripts.py
# Author: dsh-agent
# Purpose: 列出 bundle 内全部 MonoScript（path_id → 类名），用于解析 m_Script 引用
# Module: extract_tool
# Revision History:
#   2026-12-01: 初版
import sys, json, UnityPy

def main():
    bundle = sys.argv[1]
    out = {}
    env = UnityPy.load(bundle)
    for obj in env.objects:
        if obj.type.name == 'MonoScript':
            try:
                d = obj.read()
                cls = getattr(d, 'm_ClassName', None)
                ns = getattr(d, 'm_Namespace', None)
                out[str(obj.path_id)] = (ns or '') + '.' + (cls or '') if ns else (cls or '')
            except Exception as e:
                out[str(obj.path_id)] = 'ERROR: %s' % e
    print(json.dumps(out, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
