import io
p = r"D:\111\game\ThornSin\ThornSinGallery\web_gallery\gallery.js"
s = io.open(p, encoding="utf-8").read()
old = """    disposePlayer();
    state.anim = animName;
    state.player = new spine.SpinePlayer(host, {
      skeleton: skel,"""
new = """    disposePlayer();
    if (state.skelUrl) { try { URL.revokeObjectURL(state.skelUrl); } catch (e) {} state.skelUrl = null; }
    if (meta) {
      state.skelUrl = URL.createObjectURL(new Blob([JSON.stringify(skel)], { type: "application/json" }));
      skel = state.skelUrl;
    }
    state.anim = animName;
    state.player = new spine.SpinePlayer(host, {
      skeleton: skel,"""
assert old in s
s = s.replace(old, new, 1)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("blob url wired")
