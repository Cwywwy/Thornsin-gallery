#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# File: inventory.py
# Author: dsh-agent
# Purpose: 统计 Unity Addressables bundle 内对象类型与数量（extract_tool 模块）
# Module: extract_tool
# Revision History:
#   2026-12-01: 初版，支持单 bundle 对象类型盘点与按类型抽样名称列表

import sys
import json
from collections import Counter
import UnityPy


def main():
    bundle_path = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    env = UnityPy.load(bundle_path)
    counts = Counter()
    samples = {}
    containers = getattr(env, "container", None) or {}
    container_paths = list(containers.keys())
    for obj in env.objects:
        counts[obj.type.name] += 1
        if limit and len(samples.get(obj.type.name, [])) < limit:
            try:
                t = obj.read()
                name = getattr(t, "m_Name", None) or getattr(t, "name", None)
            except Exception:
                name = None
            samples.setdefault(obj.type.name, []).append(
                {"path_id": obj.path_id, "name": name}
            )
    print(json.dumps(
        {
            "bundle": bundle_path,
            "type_counts": dict(counts.most_common()),
            "samples": samples,
            "container_count": len(container_paths),
            "container_samples": container_paths[:limit] if limit else [],
        },
        ensure_ascii=False, indent=1,
    ))


if __name__ == "__main__":
    main()
