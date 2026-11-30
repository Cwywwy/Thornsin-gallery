// File: check_all.js
// Author: dsh-agent
// Purpose: 批量校验全部 Spine 组：用 spine-player 4.2.120（原生 4.2 格式）解析全部骨架，找真实数据问题
// Module: gallery_core
// Revision History:
//   2026-12-01: 初版
//   2026-12-01: Switched target from 4.3.13 to 4.2.120; removed parent-to-source transform as 4.2 reader handles linkedmesh parent natively.
'use strict';

const path = require('path');
const fs = require('fs');

function loadSpine(jsPath) {
  const src = fs.readFileSync(jsPath, 'utf8');
  const m = { exports: {} };
  const fn = new Function('module', 'exports', src + '\n;module.exports = spine;');
  fn(m, m.exports);
  return m.exports;
}

const ROOT = path.join(__dirname, '..');
const spine = loadSpine(path.join(ROOT, 'web_gallery', 'vendor', 'spine-player.js'));
const index = JSON.parse(fs.readFileSync(path.join(ROOT, 'web_gallery', 'data', 'index.json'), 'utf8'));

let ok = 0, fail = 0;
const failures = [];
for (const it of index.items) {
  if (it.kind !== 'spine') continue;
  const gdir = path.join(ROOT, 'web_gallery', it.spine.json.replace(/\/skeleton\.json$/, ''));
  const json = JSON.parse(fs.readFileSync(path.join(gdir, 'skeleton.json'), 'utf8'));
  const atlasText = fs.readFileSync(path.join(gdir, 'skeleton.atlas'), 'utf8');
  try {
    const atlas = new spine.TextureAtlas(atlasText, (p) => ({ width: 64, height: 64 }));
    const loader = new spine.AtlasAttachmentLoader(atlas);
    const data = new spine.SkeletonJson(loader).readSkeletonData(json);
    ok++;
    console.log(`OK   ${it.title} (${data.animations.length} anims)`);
  } catch (e) {
    fail++;
    failures.push(`${it.title}: ${e.message}`);
    console.log(`FAIL ${it.title}: ${e.message}`);
  }
}
console.log(`\n合计: OK ${ok} / FAIL ${fail}`);
if (fail) {
  console.log('失败列表:');
  failures.forEach((f) => console.log('  ' + f));
  process.exit(1);
}
