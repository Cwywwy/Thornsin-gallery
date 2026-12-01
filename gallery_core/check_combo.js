// check_combo.js - 校验生成的 skeleton.combo.json 能被 spine 4.2 运行时解析且包含 gallery.combo 皮肤
// 用法：node gallery_core/check_combo.js
const fs = require("fs");
const path = require("path");

const root = path.resolve(__dirname, "..");
const dataDir = path.join(root, "web_gallery", "data");
const vendor = path.join(root, "web_gallery", "vendor", "spine-player.js");

const src = fs.readFileSync(vendor, "utf8");
const mod = { exports: {} };
new Function("module", "exports", src + "\n;module.exports = spine;")(mod, mod.exports);
const spine = mod.exports;

const idx = JSON.parse(fs.readFileSync(path.join(dataDir, "index.json"), "utf8"));

function fakeTextureLoader(texture) {
  texture.setFilters(9729, 9729);
  texture.setWrappers(33071, 33071);
  texture.setSize(64, 64);
}

let ok = 0;
let fail = 0;
for (const it of idx.items) {
  if (it.kind !== "spine") continue;
  const comboUrl = it.spine.combo;
  if (!comboUrl) continue;
  try {
    const json = JSON.parse(fs.readFileSync(path.join(root, "web_gallery", comboUrl), "utf8"));
    const atlasText = fs.readFileSync(path.join(root, "web_gallery", it.spine.atlas), "utf8");
    const atlas = new spine.TextureAtlas(atlasText, fakeTextureLoader);
    const jsonObj = new spine.SkeletonJson(new spine.AtlasAttachmentLoader(atlas));
    const data = jsonObj.readSkeletonData(json);
    data.findSkin("gallery.combo");
    ok++;
  } catch (err) {
    fail++;
    console.log("FAIL", it.title, err.message);
  }
}
console.log("combo skins ok:", ok, "fail:", fail);
process.exit(fail === 0 ? 0 : 1);
