// File: parse_catalog.js
// Author: dsh-agent
// Purpose: 解码 Addressables catalog.json 的 base64 字符串数据，输出 key→bundle 映射清单
// Module: gallery_core
// Revision History:
//   2026-12-01: 初版
'use strict';

const fs = require('fs');
const path = require('path');

const catPath = process.argv[2];
const outPath = process.argv[3] || 'catalog_entries.json';
const j = JSON.parse(fs.readFileSync(catPath, 'utf8'));

const keys = Buffer.from(j.m_KeyDataString, 'base64').toString('utf8').split('|');
const entries = Buffer.from(j.m_EntryDataString, 'base64').toString('utf8').split('|');
console.log(`keys=${keys.length} entries=${entries.length}`);
console.log('样例 key[0..5]:', JSON.stringify(keys.slice(0, 5)));
console.log('样例 entry[0..2]:', JSON.stringify(entries.slice(0, 2)));

const rows = [];
let bad = 0;
for (const e of entries) {
  const f = e.split(',');
  if (f.length < 7) { bad++; continue; }
  const internalId = j.m_InternalIds[parseInt(f[0], 10)];
  const primaryKey = keys[parseInt(f[5], 10)];
  const resourceType = j.m_resourceTypes[parseInt(f[6], 10)];
  rows.push({ key: primaryKey, internalId, resourceType });
}
console.log(`有效行 ${rows.length}，坏行 ${bad}`);

// 场景条目
const scenes = rows.filter(r => r.key.endsWith('.unity'));
console.log(`场景条目 ${scenes.length} 个`);
for (const s of scenes.filter(x => /CG|Story|Settlement/.test(x.key))) {
  console.log(`  ${s.key} => ${s.internalId}`);
}

fs.writeFileSync(outPath, JSON.stringify(rows, null, 1), 'utf8');
console.log(`全量写入 ${outPath}`);
