const { spawn } = require("child_process");
const http = require("http");
const path = require("path");
const fs = require("fs");

const EDGE = "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe";
const REPO = "D:\\111\\game\\ThornSin\\ThornSinGallery";
const PORT = 9333;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function httpJson(method, urlPath) {
  return new Promise((res, rej) => {
    const req = http.request({ host: "127.0.0.1", port: PORT, path: urlPath, method }, (r) => {
      let d = "";
      r.on("data", (c) => (d += c));
      r.on("end", () => {
        try { res(JSON.parse(d)); } catch (e) { res(d); }
      });
    });
    req.on("error", rej);
    req.end();
  });
}

class CDP {
  constructor(wsUrl) {
    this.wsUrl = wsUrl;
    this.id = 0;
    this.pending = new Map();
  }
  connect() {
    return new Promise((res, rej) => {
      const WebSocket = require("ws");
      this.ws = new WebSocket(this.wsUrl);
      this.ws.on("open", () => res());
      this.ws.on("error", rej);
      this.ws.on("message", (buf) => {
        const msg = JSON.parse(buf.toString());
        if (msg.id && this.pending.has(msg.id)) {
          const { res, rej } = this.pending.get(msg.id);
          this.pending.delete(msg.id);
          if (msg.error) rej(new Error(JSON.stringify(msg.error)));
          else res(msg.result);
        }
      });
    });
  }
  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((res, rej) => {
      this.pending.set(id, { res, rej });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
}

(async () => {
  const profile = path.join(REPO, "tools", "_edge_profile");
  const child = spawn(EDGE, [
    "--headless=new",
    `--remote-debugging-port=${PORT}`,
    `--user-data-dir=${profile}`,
    "--no-first-run",
    "--disable-gpu",
    "about:blank",
  ], { detached: true, stdio: "ignore" });
  child.unref();
  for (let i = 0; i < 40; i++) {
    await sleep(250);
    try { await httpJson("GET", "/json/version"); break; } catch (e) { /* retry */ }
  }
  await httpJson("PUT", "/json/new?http://127.0.0.1:8080/");
  await sleep(1200);
  const tabs = await httpJson("GET", "/json/list");
  const tab = tabs.find((t) => (t.url || "").startsWith("http://127.0.0.1:8080/"));
  if (!tab) { console.log("no tab"); process.exit(1); }
  const cdp = new CDP(tab.webSocketDebuggerUrl);
  await cdp.connect();
  await cdp.send("Page.enable");
  await cdp.send("Runtime.enable");
  await cdp.send("Emulation.setDeviceMetricsOverride", { width: 1600, height: 1000, deviceScaleFactor: 1, mobile: false });
  await cdp.send("Emulation.setVisibleSize", { width: 1600, height: 1000 }).catch(() => {});
  await sleep(2500);
  // 打开 Breastfeeding_01
  await cdp.send("Runtime.evaluate", {
    expression: `(() => { const c = Array.from(document.querySelectorAll('.card')).find(x => (x.textContent||'').indexOf('Breastfeeding_01') >= 0); if (c) { c.click(); return 'clicked'; } return 'none'; })()`,
    returnByValue: true,
  });
  await sleep(4500);
  const out = await cdp.send("Runtime.evaluate", {
    expression: `(() => {
      if (!window.__p) return 'no player';
      const d = window.__p.skeleton.data;
      const names = d.skins.map(s => s.name);
      const combo = d.skins.find(s => s.name === 'gallery.combo');
      let atts = 0;
      if (combo) { const a = combo.attachments || combo.getAttachments; atts = combo.attachments ? Object.keys(combo.attachments).length : -1; }
      return JSON.stringify({ n: names.length, names: names.slice(0, 12), hasCombo: !!combo, attSlots: atts, skinNow: window.__p.skeleton.skin ? window.__p.skeleton.skin.name : null });
    })()`,
    returnByValue: true,
  });
  console.log("probe:", out.result.value);
  // 点第一个动画（CG 组一般第一段才是正片）
  await cdp.send("Runtime.evaluate", {
    expression: `(() => { const b = document.querySelector('.panel-item'); if (!b) return 'no anim btn'; b.click(); return 'anim clicked'; })()`,
    returnByValue: true,
  });
  await sleep(2500);
  // 切一个皮肤类别：shoes -> long_boots
  const chg = await cdp.send("Runtime.evaluate", {
    expression: `(() => {
      const sels = Array.from(document.querySelectorAll('.skin-row select'));
      const shoes = sels.find(s => Array.from(s.options).some(o => o.value === 'shoes/long_boots'));
      if (!shoes) return 'no shoes select';
      shoes.value = 'shoes/long_boots';
      shoes.dispatchEvent(new Event('change'));
      return 'changed';
    })()`,
    returnByValue: true,
  });
  console.log("skin change:", chg.result.value);
  await sleep(1200);
  const shot = await cdp.send("Page.captureScreenshot", { format: "png" });
  fs.writeFileSync(path.join(REPO, "tests", "reports", "shot-web-skinswitch.png"), Buffer.from(shot.data, "base64"));
  console.log("saved shot-web-skinswitch.png");
  try { child.kill(); } catch (e) {}
  process.exit(0);
})().catch((e) => { console.log("ERR", e.message); process.exit(1); });
