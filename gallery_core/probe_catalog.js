// File: probe_catalog.js
// Author: dsh-agent
// Purpose: 定位 7 个 CG 场景所在的 Addressables bundle 文件（通过 m_InternalIds 直接对账，绕过二进制条目格式）
// Module: gallery_core
// Revision History:
//   2026-12-01: 初版
'use strict';

const fs = require('fs');
const path = require('path');

const catPath = process.argv[2];
const aaDir = process.argv[3]; // .../StreamingAssets/aa
const j = JSON.parse(fs.readFileSync(catPath, 'utf8'));

const targets = [
  'Assets/Scenes/CG000.unity', 'Assets/Scenes/CG001.unity', 'Assets/Scenes/CG002.unity',
  'Assets/Scenes/CG_Girl01.unity', 'Assets/Scenes/CG_Goblin01.unity',
  'Assets/Scenes/CG_GoblinRide.unity', 'Assets/Scenes/CG_Boss04End01.unity',
];

// m_InternalIds: 路径或 bundle 名。找出所有 .bundle 内部 id
const sceneBundles = j.m_InternalIds.filter(x => /scenes_all\.bundle/i.test(x));
console.log('场景相关 bundle 条目:');
for (const s of sceneBundles) console.log('  ' + s);

// 也从 m_InternalIds 直接找目标场景资源（scene 资源在 AA 里可能以独立条目出现）
console.log('\nm_InternalIds 中的 CG 场景条目:');
for (const t of targets) {
  const hit = j.m_InternalIds.filter(x => x && x.includes(t.replace('Assets/Scenes/', '')));
  console.log(`  ${t} => ${hit.length ? hit.join(' ; ') : '(无)'}`);
}

// 列出 aa 目录下所有 bundle 文件及大小
console.log('\naa 目录 bundle 文件:');
const files = fs.readdirSync(aaDir).filter(f => f.endsWith('.bundle')).map(f => {
  const st = fs.statSync(path.join(aaDir, f));
  return { f, size: st.size };
}).sort((a, b) => b.size - a.size);
for (const x of files) console.log(`  ${x.f}  ${(x.size / 1048576).toFixed(1)}MB`);

// m_InternalIds 里路径指向的 hash 文件名与逻辑名配对
console.log('\n逻辑名 -> aa 内文件名（场景类）:');
for (const s of j.m_InternalIds) {
  if (/\.bundle$/i.test(s) && /scenes|story|other/i.test(s)) {
    console.log('  ' + s);
  }
}
