const http = require("http");
const path = require("path");
const fs = require("fs");

const PORT = 9333;
const REPO = "D:\\111\\game\\ThornSin\\ThornSinGallery";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function httpJson(method, urlPath) {
  return new Promise((res, rej) => {
    const req = http.request({ host: "127.0.0.1", port: PORT, path: urlPath, method }, (r) => {
      let d = "";
      r.on("data", (c) => (d += c));
      r.on("end", () => { try { res(JSON.parse(d)); } catch (e) { res(d); } });
    });
    req.on("error", rej);
    req.end();
  });
}

class CDP {
  constructor(wsUrl) { this.wsUrl = wsUrl; this.id = 0; this.pending = new Map(); }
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
          if (msg.error) rej(new Error(JSON.stringify(msg.error))); else res(msg.result);
        }
      });
    });
  }
  send(method, params = {}) {
    const id = ++this.id;
    return new Promise((res, rej) => { this.pending.set(id, { res, rej }); this.ws.send(JSON.stringify({ id, method, params })); });
  }
}

(async () => {
  const tabs = await httpJson("GET", "/json/list").catch(() => null);
  if (!tabs) { console.log("no debug port"); process.exit(2); }
  const tab = tabs.find((t) => (t.type === "page") && (t.url || "").indexOf("127.0.0.1") >= 0);
  if (!tab) { console.log("no gallery tab", JSON.stringify(tabs.map((t) => t.url))); process.exit(1); }
  const cdp = new CDP(tab.webSocketDebuggerUrl);
  await cdp.connect();
  await cdp.send("Page.enable");
  await cdp.send("Runtime.enable");
  await sleep(800);
  const click = await cdp.send("Runtime.evaluate", {
    expression: `(() => { const c = Array.from(document.querySelectorAll('.card')).find(x => (x.textContent||'').indexOf('Breastfeeding_01') >= 0); if (!c) return 'no card'; c.click(); return 'clicked'; })()`,
    returnByValue: true,
  });
  console.log("click:", click.result.value);
  await sleep(4000);
  const probe = await cdp.send("Runtime.evaluate", {
    expression: `(() => ({ hasPanel: !!document.querySelector('#skin-panel'), anims: document.querySelectorAll('.panel-item').length, skins: document.querySelectorAll('.skin-row').length, hasCanvas: !!document.querySelector('#spine-host canvas') }))()`,
    returnByValue: true,
  });
  console.log("probe:", JSON.stringify(probe.result.value));
  const shot = await cdp.send("Page.captureScreenshot", { format: "png" });
  fs.writeFileSync(path.join(REPO, "tests", "reports", "shot-desktop-v2-viewer.png"), Buffer.from(shot.data, "base64"));
  console.log("saved shot-desktop-v2-viewer.png");
  process.exit(0);
})().catch((e) => { console.log("ERR", e.message); process.exit(1); });
