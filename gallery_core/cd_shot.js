// cd_shot.js - 用 CDP 打开网页画廊、点击第一张 Spine 卡片、截图保存
// 用法：node gallery_core/cd_shot.js <url> <outPng> [waitMs] [clickSelector]
const fs = require("fs");
const http = require("http");

const url = process.argv[2] || "http://127.0.0.1:8080/";
const out = process.argv[3] || "shot-cd.png";
const waitMs = Number(process.argv[4] || 4000);
const selector = process.argv[5] || ".card";
const cdpPort = 9333;

const agent = new http.Agent({ keepAlive: false });
function request(method, path) {
  return new Promise((resolve, reject) => {
    const req = http.request(
      { host: "127.0.0.1", port: cdpPort, path, method, agent },
      (res) => {
        let body = "";
        res.on("data", (c) => (body += c));
        res.on("end", () => resolve(body));
      }
    );
    req.on("error", reject);
    req.end();
  });
}
async function getJson(path) {
  const body = await request("GET", path);
  return JSON.parse(body);
}

function sleep(ms) {
  return new Promise((r) => setTimeout(r, ms));
}

(async () => {
  const body = await request("PUT", "/json/new?about:blank");
  const t = JSON.parse(body);
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  let seq = 0;
  const pending = new Map();
  ws.onmessage = (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) {
      const { resolve, reject } = pending.get(msg.id);
      pending.delete(msg.id);
      if (msg.error) reject(new Error(JSON.stringify(msg.error)));
      else resolve(msg.result);
    }
  };
  const send = (method, params) =>
    new Promise((resolve, reject) => {
      const id = ++seq;
      pending.set(id, { resolve, reject });
      ws.send(JSON.stringify({ id, method, params: params || {} }));
    });
  await new Promise((r) => (ws.onopen = r));
  await send("Page.enable");
  await send("Emulation.setDeviceMetricsOverride", {
    width: 1600,
    height: 1000,
    deviceScaleFactor: 1,
    mobile: false,
  });
  await send("Page.navigate", { url });
  await sleep(waitMs);
  const clicked = await send("Runtime.evaluate", {
    expression: `(() => {
      const sel = ${JSON.stringify(selector)};
      let el = null;
      if (sel.startsWith("text:")) {
        const want = sel.slice(5);
        el = Array.from(document.querySelectorAll(".card")).find(c => (c.textContent || "").indexOf(want) >= 0) || null;
      } else {
        el = document.querySelector(sel);
      }
      if (!el) return "no-element";
      el.click();
      return "clicked";
    })()`,
    returnByValue: true,
  });
  console.log("click:", clicked.result && clicked.result.value);
  await sleep(3500);
  const shot = await send("Page.captureScreenshot", { format: "png" });
  fs.writeFileSync(out, Buffer.from(shot.data, "base64"));
  console.log("saved", out);
  ws.close();
  process.exit(0);
})().catch((e) => {
  console.error("ERR", e.message);
  process.exit(1);
});
