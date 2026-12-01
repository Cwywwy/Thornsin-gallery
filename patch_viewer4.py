import io, re

p = r"D:\111\game\ThornSin\ThornSinGallery\web_gallery\gallery.js"
s = io.open(p, encoding="utf-8").read()

start = s.index("async function openSpine(it, animName) {")
end = s.index("function applyComboSkin(player, meta, picks) {")
new_block = '''async function openSpine(it, animName) {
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
      if (merged && !merged.error) {
        blobUrl = URL.createObjectURL(new Blob([JSON.stringify(merged)], { type: "application/json" }));
        skelUrl = blobUrl;
      }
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

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("server-side combo viewer applied")
