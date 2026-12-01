import io

p = r"D:\111\game\ThornSin\ThornSinGallery\web_gallery\gallery.js"
s = io.open(p, encoding="utf-8").read()

start = s.index("async function openSpine(it, animName) {")
end = s.index("function applyComboSkin(player, meta, picks) {")
new_block = '''async function openSpine(it, animName) {
  state.metaCache = state.metaCache || {};
  let meta = state.metaCache[it.id] || null;
  if (meta === undefined) meta = null;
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
  if (meta && !state.skelBase) {
    try { state.skelBase = await fetch(it.spine.json).then((r) => r.json()); } catch (e) { state.skelBase = null; }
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
    if (meta && state.skelBase) {
      const merged = buildComboSkeleton(state.skelBase, meta, state.picks || {});
      blobUrl = URL.createObjectURL(new Blob([JSON.stringify(merged)], { type: "application/json" }));
      skelUrl = blobUrl;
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

'''
s = s[:start] + new_block + s[end:]

# skin change -> re-merge and reload
s = s.replace('''    sel.addEventListener("change", () => {
      state.picks = state.picks || {};
      state.picks[cat.name] = sel.value;
      if (state.player) applyComboSkin(state.player, meta, state.picks);
    });''',
'''    sel.addEventListener("change", () => {
      state.picks = state.picks || {};
      state.picks[cat.name] = sel.value;
      openSpine(it, state.anim);
    });''', 1)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("merge+blob viewer applied")
