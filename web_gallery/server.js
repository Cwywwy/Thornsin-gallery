#!/usr/bin/env node
// File: server.js
// Author: dsh-agent
// Purpose: 画廊本地静态服务器（web_gallery 模块，无依赖，Node 内置 http）
// Module: web_gallery
// Revision History:
//   2026-12-01: 初版，静态托管 + 路径安全 + 自动打开浏览器
//   2026-12-01: 增加 /api/audio 与 /audio/<kind>/<file> 音频路由
//   2026-12-01: 增加 /api/combo 分组皮肤合并接口（供查看器按类别换装）
'use strict';

const http = require('http');
const fs = require('fs');
const path = require('path');
const { exec } = require('child_process');

const ROOT = __dirname;
const AUDIO = path.resolve(__dirname, '..', 'tools', 'audio_out');
const PORT = Number(process.env.GALLERY_PORT) || 8080;
const HOST = '127.0.0.1';

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.atlas': 'text/plain; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.ico': 'image/x-icon',
};

function skinIndex(skins, name) {
  if (Array.isArray(skins)) return skins.find((s) => s && s.name === name) || null;
  return skins && skins[name] ? { name, attachments: skins[name].attachments || skins[name] } : null;
}

// 合并 default + skin-base + _fullskin/_origin + 指定分类皮肤，输出 gallery.combo
function mergeCombo(base, picks) {
  const out = JSON.parse(JSON.stringify(base));
  const skins = out.skins;
  const combo = { name: 'gallery.combo', attachments: {} };
  const existing = skinIndex(skins, 'gallery.combo');
  if (existing && existing.attachments) {
    for (const slot of Object.keys(existing.attachments)) {
      combo.attachments[slot] = Object.assign({}, existing.attachments[slot]);
    }
  }
  const add = (skinName) => {
    const s = skinIndex(skins, skinName);
    if (!s) return;
    const att = s.attachments || {};
    for (const slot of Object.keys(att)) {
      combo.attachments[slot] = combo.attachments[slot] || {};
      Object.assign(combo.attachments[slot], att[slot]);
    }
  };
  add('default');
  add('skin-base') || add('skin/base');
  const allNames = (Array.isArray(skins) ? skins.map((x) => x && x.name) : Object.keys(skins || {})).filter(Boolean);
  const full = allNames.filter((n) => n.indexOf('_fullskin/') === 0);
  const origin = full.find((n) => n.endsWith('/_origin')) || full[0];
  if (origin) add(origin);
  for (const [cat, opt] of picks) add(cat + '/' + opt);
  if (Array.isArray(skins)) skins.push(combo);
  else if (skins) skins['gallery.combo'] = { attachments: combo.attachments };
  return out;
}

const server = http.createServer((req, res) => {
  const parsed = new URL(req.url, `http://${HOST}`);
  let urlPath = decodeURIComponent(parsed.pathname);
  if (urlPath === '/') urlPath = '/index.html';

  if (urlPath === '/api/combo') {
    try {
      const id = parsed.searchParams.get('id') || '';
      const picks = (parsed.searchParams.get('p') || '')
        .split(',')
        .filter((x) => x.indexOf(':') > 0)
        .map((x) => x.split(':'));
      const index = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'index.json'), 'utf8'));
      const item = (index.items || []).find((it) => it.id === id);
      if (!item || item.kind !== 'spine') {
        res.writeHead(404, { 'Content-Type': 'application/json' }).end(JSON.stringify({ error: 'item not found' }));
        return;
      }
      const comboFile = item.spine.combo ? path.join(ROOT, item.spine.combo) : null;
      const baseFile = comboFile && fs.existsSync(comboFile) ? comboFile : path.join(ROOT, item.spine.json);
      const base = JSON.parse(fs.readFileSync(baseFile, 'utf8'));
      const merged = mergeCombo(base, picks);
      const outDir = path.join(ROOT, 'data', '_combo');
      fs.mkdirSync(outDir, { recursive: true });
      const key = (item.id + (picks.length ? '_' + picks.map((x) => x.join('-')).join('_') : '')).replace(/[^a-zA-Z0-9_-]/g, '_');
      const outFile = path.join(outDir, key + '.json');
      fs.writeFileSync(outFile, JSON.stringify(merged));
      res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
      res.end(JSON.stringify({ url: 'data/_combo/' + key + '.json' }));
      return;
    } catch (e) {
      res.writeHead(500, { 'Content-Type': 'application/json' }).end(JSON.stringify({ error: String(e && e.message) }));
      return;
    }
  }

  if (urlPath.startsWith('/api/audio')) {
    const kind = parsed.searchParams.get('kind') || 'mus';
    if (kind !== 'mus' && kind !== 'voc' && kind !== 'sfx') {
      res.writeHead(400).end('bad kind');
      return;
    }
    let files = [];
    try {
      files = fs.readdirSync(path.join(AUDIO, kind)).filter((f) => f.toLowerCase().endsWith('.wav')).sort();
    } catch (e) {
      files = [];
    }
    res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify(files));
    return;
  }
  if (urlPath.startsWith('/audio/')) {
    const file = path.resolve(AUDIO, urlPath.slice('/audio/'.length));
    if (!file.startsWith(AUDIO) || !fs.existsSync(file)) {
      res.writeHead(404).end('Not Found');
      return;
    }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'audio/wav' });
    fs.createReadStream(file).pipe(res);
    return;
  }

  const filePath = path.normalize(path.join(ROOT, urlPath));
  if (!filePath.startsWith(ROOT + path.sep) && filePath !== path.join(ROOT, 'index.html')) {
    res.writeHead(403).end('Forbidden');
    return;
  }
  fs.readFile(filePath, (err, data) => {
    if (err) {
      res.writeHead(404).end('Not Found');
      return;
    }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(filePath)] || 'application/octet-stream' });
    res.end(data);
  });
});

server.listen(PORT, HOST, () => {
  const url = `http://${HOST}:${PORT}/`;
  console.log(`ThornSin 画廊: ${url}`);
  if (process.env.NO_OPEN !== '1') {
    exec(`start "" "${url}"`, { shell: 'cmd.exe' });
  }
});
