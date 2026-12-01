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

function pickDefaultAnim(anims) {
  const prefer = ["idle", "idle_birth", "normal_idle", "mix_normal", "run", "1", "aa"];
  const list = anims || [];
  for (const p of prefer) {
    if (list.indexOf(p) >= 0) return p;
  }
  return list.length ? list[0] : undefined;
}

async function openItem(it) {
  state.item = it;
  state.frame = 0;
  viewerBody.innerHTML = "";
  disposePlayer();
  $("viewer-title").textContent = it.title;
  if (it.kind === "spine") {
    const host = document.createElement("div");
    host.id = "spine-host";
    viewerBody.appendChild(host);
    showLoading(true);
    try {
      const combo = it.spine.combo ? it.spine.combo : null;
      state.player = new spine.SpinePlayer(host, {
        skeleton: combo ? combo : it.spine.json,
        skin: combo ? "gallery.combo" : undefined,
        animation: pickDefaultAnim(it.spine.animations),
        atlasUrl: it.spine.atlas,
        animations: it.spine.animations,
        showControls: true,
        alpha: true,
        backgroundColor: "#1c1c22",
        success: () => showLoading(false),
        error: (player, msg) => {
          showLoading(false);
          viewerBody.innerHTML = `<div class="error">Spine 加载失败：${esc(msg)}</div>`;
        },
      });
    } catch (e) {
      showLoading(false);
      viewerBody.innerHTML = `<div class="error">Spine 初始化失败：${esc(e.message)}</div>`;
    }
  } else {
    showImage();
  }
  viewer.classList.remove("hidden");
  updatePos();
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
