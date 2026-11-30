// File: parse_check.js
// Author: dsh-agent
// Purpose: 在 Node 中复现 Spine 4.2 骨架 JSON 的解析错误并打印完整堆栈（诊断用）
// Module: gallery_core
// Revision History:
//   2026-12-01: 初版
'use strict';

const path = require('path');
const fs = require('fs');

// spine-player.js 是浏览器 IIFE（var spine = ...），不写 module.exports；
// 用 Function 包装执行并取出 spine 全局变量
function loadSpine(jsPath) {
  const src = fs.readFileSync(jsPath, 'utf8');
  const m = { exports: {} };
  const fn = new Function('module', 'exports', src + '\n;module.exports = spine;');
  fn(m, m.exports);
  return m.exports;
}

const spine = loadSpine(path.join(__dirname, '..', 'web_gallery', 'vendor', 'spine-player.js'));

const skelPath = process.argv[2] || path.join(__dirname, '..', 'web_gallery', 'data', 'spine', 'sp_HCG01_3', 'skeleton.json');
const atlasPath = process.argv[3] || path.join(__dirname, '..', 'web_gallery', 'data', 'spine', 'sp_HCG01_3', 'skeleton.atlas');
const json = JSON.parse(fs.readFileSync(skelPath, 'utf8'));
const atlasText = fs.readFileSync(atlasPath, 'utf8');

// 与浏览器内 SpinePlayer 相同的加载路径：TextureAtlas + AtlasAttachmentLoader
const fakeTextures = {};
const atlas = new spine.TextureAtlas(atlasText, (p) => {
  if (!fakeTextures[p]) fakeTextures[p] = { width: 64, height: 64 };
  return fakeTextures[p];
});
const loader = new spine.AtlasAttachmentLoader(atlas);

try {
  const j = new spine.SkeletonJson(loader);
  const data = j.readSkeletonData(json);
  console.log('PARSE OK');
  console.log('bones:', data.bones.length, 'slots:', data.slots.length, 'skins:', data.skins.length,
    'animations:', data.animations.length);
  console.log('first anim:', data.animations[0].name, 'duration:', data.animations[0].duration);
} catch (e) {
  console.log('PARSE FAIL:', e.message);
  console.log(e.stack);
  process.exit(1);
}
