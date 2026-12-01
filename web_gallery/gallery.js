/*
 * File: gallery.js
 * Author: dsh-agent
 * Purpose: ThornSin 画廊前端逻辑：网格渲染、搜索/分类筛选、全屏查看器与 Spine 播放
 * Module: web_gallery
 * Revision History:
 *   2026-12-01: 初版，接入 spine-player 4.3.13（全局对象 spine.SpinePlayer）
 */
"use strict";

const CATEGORY_ALL = "全部";
const KIND_LABEL = { spine: "Spine 动画", frames: "CG 帧组", image: "图片" };

const state = {
  index: null,
  items: [],          // 过滤后的条目
  item: null,         // 当前查看条目
  frame: 0,           // frames/image 条目的当前帧
  player: null,       // SpinePlayer 实例
  search: "",
  category: CATEGORY_ALL,
};

const $ = (id) => document.getElementById(id);
const grid = $("grid"), viewer = $("viewer"), viewerBody = $("viewer-body");
const loading = $("loading");

function esc(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]));
}

function filtered() {
  const q = state.search.trim().toLowerCase();
  return state.index.items.filter((it) => {
    if (state.category !== CATEGORY_ALL && it.category !== state.category) return false;
    if (q && !it.title.toLowerCase().includes(q)) return false;
    return true;
  });
}

function renderGrid() {
  state.items = filtered();
  grid.innerHTML = "";
  const n = state.items.length;
  for (const it of state.items) {
    const card = document.createElement("div");
    card.className = "card";
    card.tabIndex = 0;
    card.innerHTML = `
      <img class="thumb" src="${esc(it.thumb || it.thumb_src)}" alt="${esc(it.title)}" loading="lazy">
      <div class="card-info">
        <div class="card-title">${esc(it.title)}</div>
        <div class="card-meta">${KIND_LABEL[it.kind] || it.kind}${
          it.kind === "spine" ? ` · ${it.spine.animations.length} 动画` :
          it.kind === "frames" ? ` · ${it.images.length} 帧` : ""}</div>
      </div>`;
    card.addEventListener("click", () => openItem(it));
    card.addEventListener("keydown", (e) => { if (e.key === "Enter") openItem(it); });
    grid.appendChild(card);
  }
  $("stats").textContent = `共 ${n} 项`;
  if (!n) grid.innerHTML = '<div class="empty">没有匹配的结果</div>';
}

function disposePlayer() {
  if (state.player) {
    try { state.player.dispose(); } catch (e) { /* ignore */ }
    state.player = null;
  }
}

function pickDefaultAnim(anims, category) {
  const list = anims || [];
  if (!list.length) return undefined;
  const cgLike = category === "spine_cg" || category === "spine_enemy";
  if (cgLike) return list[0];
  const prefer = ["idle", "idle_birth", "normal_idle", "mix_normal", "run", "1", "aa"];
  for (const p of prefer) {
    if (list.indexOf(p) >= 0) return p;
  }
  return list[0];
}

async function openItem(it) {
  state.item = it;
  state.frame = 0;
  viewerBody.innerHTML = "";
  disposePlayer();
  $("viewer-title").textContent = it.title;
  if (it.kind === "spine") {
    await openSpine(it, pickDefaultAnim(it.spine.animations, it.category));
  } else {
    showImage();
  }
  viewer.classList.remove("hidden");
  updatePos();
}

function skinIndex(skins, name) {
  if (Array.isArray(skins)) return skins.find((s) => s && s.name === name) || null;
  return skins && skins[name] ? { name, attachments: skins[name].attachments || skins[name] } : null;
}

function buildComboSkeleton(base, meta, picks) {
  const out = JSON.parse(JSON.stringify(base));
  const skins = out.skins;
  const combo = { name: "gallery.combo", attachments: {} };
  const add = (n) => {
    const s = skinIndex(skins, n);
    if (!s) return;
    const att = s.attachments || {};
    for (const slot of Object.keys(att)) {
      combo.attachments[slot] = combo.attachments[slot] || {};
      Object.assign(combo.attachments[slot], att[slot]);
    }
  };
  add("default");
  add("skin-base");
  add("_fullskin/_origin");
  for (const cat of meta.categories || []) {
    const pick = picks[cat.name];
    if (pick) add(cat.name + "/" + pick);
  }
  if (Array.isArray(skins)) skins.push(combo);
  else {
    if (!skins["gallery.combo"]) skins["gallery.combo"] = { attachments: {} };
    skins["gallery.combo"].attachments = combo.attachments;
  }
  return out;
}

async function openSpine(it, animName) {
  state.metaCache = state.metaCache || {};
  let meta = state.metaCache[it.id] || null;
  if (!meta && it.spine.skins_meta) {
    try {
      meta = await fetch(it.spine.skins_meta).then((r) => r.json());
      state.metaCache[it.id] = meta;
    } catch (e) { meta = null; }
  }
  if (meta && state.skelBaseId !== it.id) {
    state.skelBaseId = it.id;
    state.picks = {};
    for (const cat of meta.categories || []) if (cat.pick) state.picks[cat.name] = cat.pick;
  }
  const wrap = document.createElement("div");
  wrap.className = "viewer-body-row";
  const host = document.createElement("div");
  host.id = "spine-host";
  const panel = document.createElement("div");
  panel.id = "skin-panel";
  wrap.appendChild(host);
  wrap.appendChild(panel);
  viewerBody.innerHTML = "";
  viewerBody.appendChild(wrap);
  showLoading(true);
  disposePlayer();
  state.anim = animName;
  let skelUrl = it.spine.combo || it.spine.json;
  let blobUrl = null;
  try {
    if (meta) {
      const picks = meta.categories
        .filter((c) => state.picks && state.picks[c.name])
        .map((c) => c.name + ":" + state.picks[c.name])
        .join(",");
      const q = `/api/combo?id=${encodeURIComponent(it.id)}&p=${encodeURIComponent(picks)}`;
      const merged = await fetch(q).then((r) => r.json());
      if (merged && merged.url) skelUrl = it.spine.combo || merged.url;
    }
    state.player = new spine.SpinePlayer(host, {
      skeleton: skelUrl,
      skin: meta ? "gallery.combo" : undefined,
      animation: animName,
      atlasUrl: it.spine.atlas,
      animations: it.spine.animations,
      showControls: false,
      alpha: true,
      backgroundColor: "#1c1c22",
      success: (player) => { window.__p = player; showLoading(false); buildSidePanel(it, panel, meta); },
      error: (player, msg) => {
        showLoading(false);
        host.innerHTML = `<div class="error">Spine 加载失败：${esc(msg)}</div>`;
      },
    });
  } catch (e) {
    showLoading(false);
    host.innerHTML = `<div class="error">Spine 初始化失败：${esc(e.message)}</div>`;
  }
}

function applyComboSkin(player, meta, picks) {
  const sk = player.skeleton;
  if (!sk || !sk.data) return;
  const data = sk.data;
  const combo = new spine.Skin("gallery.combo");
  const add = (n) => { try { const s = data.findSkin(n); if (s) combo.addSkin(s); } catch (e) {} };
  add("default");
  add("skin-base");
  add("_fullskin/_origin");
  for (const cat of meta.categories || []) {
    const pick = picks[cat.name];
    if (pick) add(cat.name + "/" + pick);
  }
  sk.setSkin(combo);
  sk.setSlotsToSetupPose();
}

function setAnim(name) {
  state.anim = name;
  const pl = state.player;
  if (pl && pl.animationState) {
    try { pl.animationState.setAnimation(0, name, true); return true; } catch (e) {}
  }
  return false;
}

function buildSidePanel(it, panel, meta) {
  panel.innerHTML = "";
  const animTitle = document.createElement("div");
  animTitle.className = "panel-title";
  animTitle.textContent = "动画";
  panel.appendChild(animTitle);
  const animBox = document.createElement("div");
  animBox.className = "panel-list";
  for (const a of it.spine.animations || []) {
    const b = document.createElement("button");
    b.className = "panel-item" + (a === state.anim ? " on" : "");
    b.textContent = a;
    b.addEventListener("click", () => { if (!setAnim(a)) openSpine(it, a); else markAnim(animBox, a); });
    animBox.appendChild(b);
  }
  panel.appendChild(animBox);
  if (!meta) return;
  const skinTitle = document.createElement("div");
  skinTitle.className = "panel-title";
  skinTitle.textContent = "皮肤（按类别）";
  panel.appendChild(skinTitle);
  const skinBox = document.createElement("div");
  skinBox.className = "panel-list";
  for (const cat of meta.categories) {
    const row = document.createElement("label");
    row.className = "skin-row";
    const name = document.createElement("span");
    name.textContent = cat.name;
    const sel = document.createElement("select");
    sel.disabled = true;
    sel.title = "分类切换待修复（当前显示合成后的默认搭配）";
    for (const opt of cat.options || []) {
      const o = document.createElement("option");
      o.value = opt;
      o.textContent = opt;
      if (state.picks && state.picks[cat.name] === opt) o.selected = true;
      sel.appendChild(o);
    }
    sel.addEventListener("change", () => {
      state.picks = state.picks || {};
      state.picks[cat.name] = sel.value;
      openSpine(it, state.anim);
    });
    row.appendChild(name);
    row.appendChild(sel);
    skinBox.appendChild(row);
  }
  panel.appendChild(skinBox);
}


function showImage() {
  const it = state.item;
  viewerBody.innerHTML = "";
  const img = document.createElement("img");
  img.id = "viewer-img";
  img.src = it.images[state.frame];
  img.alt = it.title;
  viewerBody.appendChild(img);
}

function stepFrame(d) {
  const it = state.item;
  if (!it || it.kind === "spine") return;
  let f = state.frame + d;
  if (f < 0) { prevItem(); return; }
  if (f >= it.images.length) { nextItem(); return; }
  state.frame = f;
  showImage();
  updatePos();
}

function prevItem() { moveItem(-1); }
function nextItem() { moveItem(1); }

function moveItem(d) {
  const idx = state.items.indexOf(state.item);
  if (idx < 0) return;
  const target = state.items[idx + d];
  if (!target) return;
  openItem(target);
}

function updatePos() {
  const it = state.item;
  const idx = state.items.indexOf(it);
  let pos = `第 ${idx + 1} / ${state.items.length} 项`;
  if (it && it.kind !== "spine") pos += ` · 帧 ${state.frame + 1}/${it.images.length}`;
  $("viewer-pos").textContent = pos;
}

function showLoading(v) {
  loading.classList.toggle("hidden", !v);
}

function closeViewer() {
  disposePlayer();
  viewer.classList.add("hidden");
  viewerBody.innerHTML = "";
  state.item = null;
  state.frame = 0;
}

async function init() {
  showLoading(true);
  try {
    const res = await fetch("data/index.json");
    state.index = await res.json();
  } catch (e) {
    showLoading(false);
    grid.innerHTML = `<div class="error">索引加载失败：${esc(e.message)}</div>`;
    return;
  }
  const sel = $("category");
  sel.innerHTML = "";
  const all = document.createElement("option");
  all.value = CATEGORY_ALL; all.textContent = CATEGORY_ALL;
  sel.appendChild(all);
  for (const c of state.index.categories) {
    const o = document.createElement("option");
    o.value = c.id; o.textContent = c.label;
    sel.appendChild(o);
  }
  sel.value = CATEGORY_ALL;
  showLoading(false);
  renderGrid();
}

$("search").addEventListener("input", (e) => { state.search = e.target.value; renderGrid(); });
$("category").addEventListener("change", (e) => { state.category = e.target.value; renderGrid(); });
$("viewer-close").addEventListener("click", closeViewer);
$("nav-prev").addEventListener("click", () => {
  if (state.item && state.item.kind !== "spine" && state.frame > 0) stepFrame(-1);
  else prevItem();
});
$("nav-next").addEventListener("click", () => {
  if (state.item && state.item.kind !== "spine" && state.frame < state.item.images.length - 1) stepFrame(1);
  else nextItem();
});
document.addEventListener("keydown", (e) => {
  if (viewer.classList.contains("hidden")) return;
  if (e.key === "Escape") closeViewer();
  else if (e.key === "ArrowLeft") stepFrame(-1);
  else if (e.key === "ArrowRight") stepFrame(1);
});
viewer.addEventListener("click", (e) => {
  if (e.target === viewer) closeViewer();
});

init();

function markAnim(box, name) {
  for (const el of box.children) el.classList.toggle("on", el.textContent === name);
}
