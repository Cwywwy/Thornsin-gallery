# -*- coding: utf-8 -*-
p = r"D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\GalleryBehaviour.cs"
s = open(p, encoding="utf-8").read()
old = """                    var aa = atlasAssets[i];
                    if (aa == null) continue;
                    var en = aa.Materials;
                    if (en == null) continue;
                    foreach (Material m in en)
                    {
                        if (m != null) mats.Add(m);
                    }"""
new = """                    var aa = atlasAssets[i];
                    if (aa == null) continue;
                    var sa = aa as Spine.Unity.SpineAtlasAsset;
                    if (sa != null && sa.materials != null)
                    {
                        for (int k = 0; k < sa.materials.Length; k++)
                        {
                            var m = sa.materials[k];
                            if (m != null) mats.Add(m);
                        }
                        continue;
                    }
                    var pm = aa.PrimaryMaterial;
                    if (pm != null) mats.Add(pm);"""
assert old in s, "pattern not found"
s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("patched FixMaterials")
