const fs = require("fs");
const path = require("path");

const REPO = "D:\\111\\game\\ThornSin\\ThornSinGallery";
const dir = path.join(REPO, "web_gallery", "data", "spine", "sp_Breastfeeding_01_1");
const skeletonPath = path.join(dir, "skeleton.json");
const comboPath = path.join(dir, "skeleton.combo.json");

const vendor = fs.readFileSync(path.join(REPO, "web_gallery", "vendor", "spine-player.js"), "utf8");
const moduleObj = { exports: {} };
new Function("module", "exports", vendor + "\n;module.exports = spine;")(moduleObj, moduleObj.exports);
const spine = moduleObj.exports;

function skinIndex(skins, name) {
  if (Array.isArray(skins)) return skins.find((s) => s && s.name === name) || null;
  return skins && skins[name] ? { name, attachments: skins[name].attachments || skins[name] } : null;
}

function merge(base, picks) {
  const out = JSON.parse(JSON.stringify(base));
  const skins = out.skins;
  const combo = { name: "gallery.combo", attachments: {} };
  const add = (n) => {
    const s = skinIndex(skins, n);
    if (!s) { console.log("miss skin", n); return; }
    const att = s.attachments || {};
    for (const slot of Object.keys(att)) {
      combo.attachments[slot] = combo.attachments[slot] || {};
      Object.assign(combo.attachments[slot], att[slot]);
    }
  };
  add("default");
  add("skin-base");
  add("_fullskin/_origin");
  for (const cat of picks) add(cat);
  if (Array.isArray(skins)) skins.push(combo);
  else {
    if (!skins["gallery.combo"]) skins["gallery.combo"] = { attachments: {} };
    skins["gallery.combo"].attachments = combo.attachments;
  }
  return out;
}

function tryParse(label, json, skinName) {
  try {
    const atlas = new spine.TextureAtlas(fs.readFileSync(path.join(dir, "skeleton.atlas"), "utf8"), () => new spine.Texture(new Uint8Array(), 2, 2));
    const loader = new spine.AtlasAttachmentLoader(atlas);
    const sj = new spine.SkeletonJson(loader);
    const data = sj.readSkeletonData(JSON.stringify(json));
    const skel = new spine.Skeleton(data);
    if (skinName) {
      const sk = data.findSkin(skinName);
      if (!sk) { console.log(label, "skin not found:", skinName); return; }
      skel.setSkin(sk);
      skel.setToSetupPose();
    }
    const a = new spine.AnimationState(new spine.AnimationStateData(data));
    a.setAnimation(0, data.animations[0].name, true);
    for (let i = 0; i < 30; i++) a.update(0.1);
    console.log(label, "ok anims", data.animations.length, "skins", data.skins.length, "skinNow", skel.skin ? skel.skin.name : null);
  } catch (e) {
    console.log(label, "FAIL", e.message);
  }
}

const base = JSON.parse(fs.readFileSync(skeletonPath, "utf8"));
const prebuilt = JSON.parse(fs.readFileSync(comboPath, "utf8"));
tryParse("prebuilt", prebuilt, "gallery.combo");
tryParse("jsmerge", merge(base, ["accessories/gold_earring", "headwear/origin", "neck/origin", "shoes/origin", "stockings/origin"]), "gallery.combo");
