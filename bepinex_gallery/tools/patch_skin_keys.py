# patch_skin_keys.py | dsh-agent | bepinex_gallery | number keys cycle skin categories
import io

P = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
src = io.open(P, encoding="utf-8").read()

old = """                if (kb.leftBracketKey.wasPressedThisFrame) StepSkin(-1);
                if (kb.rightBracketKey.wasPressedThisFrame) StepSkin(1);"""
new = """                if (kb.leftBracketKey.wasPressedThisFrame) StepSkin(-1);
                if (kb.rightBracketKey.wasPressedThisFrame) StepSkin(1);
                if (kb.digit1Key.wasPressedThisFrame) CycleSkinCat(1);
                if (kb.digit2Key.wasPressedThisFrame) CycleSkinCat(2);
                if (kb.digit3Key.wasPressedThisFrame) CycleSkinCat(3);
                if (kb.digit4Key.wasPressedThisFrame) CycleSkinCat(4);
                if (kb.digit5Key.wasPressedThisFrame) CycleSkinCat(5);
                if (kb.digit6Key.wasPressedThisFrame) CycleSkinCat(6);
                if (kb.digit7Key.wasPressedThisFrame) CycleSkinCat(7);
                if (kb.digit8Key.wasPressedThisFrame) CycleSkinCat(8);
                if (kb.digit9Key.wasPressedThisFrame) CycleSkinCat(9);"""
assert old in src, "keys"
src = src.replace(old, new, 1)

old = """        private void StepSkinCat(string cat, int d)"""
new = """        private void CycleSkinCat(int n)
        {
            int idx = n - 1;
            if (idx >= 0 && idx < _skinCatOrder.Count) StepSkinCat(_skinCatOrder[idx], 1);
        }

        private void StepSkinCat(string cat, int d)"""
assert old in src, "cycle helper"
src = src.replace(old, new, 1)

io.open(P, "w", encoding="utf-8", newline="\n").write(src)
print("skin keys patched")
