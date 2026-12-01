#!/usr/bin/env node
// File: server.js
// Author: dsh-agent
// Purpose: 画廊本地静态服务器（web_gallery 模块，无依赖，Node 内置 http）
// Module: web_gallery
// Revision History:
//   2026-12-01: 初版，静态托管 + 路径安全 + 自动打开浏览器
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

const server = http.createServer((req, res) => {
  const parsed = new URL(req.url, `http://${HOST}`);
  let urlPath = decodeURIComponent(parsed.pathname);
  if (urlPath === '/') urlPath = '/index.html';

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
