import io, re

p = r"D:\111\game\ThornSin\ThornSinGallery\web_gallery\gallery.js"
s = io.open(p, encoding="utf-8").read()

start = s.index("async function openSpine(it, animName) {")
end = s.index("function buildSidePanel(it, panel, meta) {")
new_block = '''async function openSpine(it, animName) {
  state.metaCache = state.metaCache || {};
  let meta = state.metaCache[it.id] || null;
  if (!meta && it.spine.skins_meta) {
    try {
      meta = await fetch(it.spine.skins_meta).then((r) => r.json());
      state.metaCache[it.id] = meta;
    } catch (e) { meta = null; }
  }
  if (meta && (!state.picks || state.skelBaseId !== it.id)) {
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
  try {
    state.player = new spine.SpinePlayer(host, {
      skeleton: it.spine.json,
      animation: animName,
      atlasUrl: it.spine.atlas,
      animations: it.spine.animations,
      showControls: false,
      alpha: true,
      backgroundColor: "#1c1c22",
      success: (player) => {
        try { if (meta) applyComboSkin(player, meta, state.picks); } catch (e) { console.warn("skin", e); }
        showLoading(false);
        buildSidePanel(it, panel, meta);
      },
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

'''
s = s[:start] + new_block + s[end:]

# animation buttons: prefer setAnim, fallback reload
s = s.replace('    b.addEventListener("click", () => openSpine(it, a));',
              '    b.addEventListener("click", () => { if (!setAnim(a)) openSpine(it, a); else markAnim(animBox, a); });', 1)

# skin change: re-apply skin only
s = s.replace('''    sel.addEventListener("change", () => {
      state.picks = state.picks || {};
      state.picks[cat.name] = sel.value;
      openSpine(it, state.anim);
    });''',
'''    sel.addEventListener("change", () => {
      state.picks = state.picks || {};
      state.picks[cat.name] = sel.value;
      if (state.player) applyComboSkin(state.player, meta, state.picks);
    });''', 1)

extra = '''
function markAnim(box, name) {
  for (const el of box.children) el.classList.toggle("on", el.textContent === name);
}
'''
s = s.rstrip() + "\n" + extra

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("runtime skin approach applied")
