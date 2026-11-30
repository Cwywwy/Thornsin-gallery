// GalleryPlugin.cs | dsh-agent | bepinex_gallery | BepInEx IL2CPP plugin entry for the in-game gallery
// revision history:
// 2026-12-01: initial version - BasePlugin entry, mounts GalleryBehaviour
using BepInEx;
using BepInEx.Unity.IL2CPP;

namespace ThornSinGallery
{
    [BepInPlugin("gallery.thornsin.dsh", "ThornSin Gallery", "0.1.0")]
    public class GalleryPlugin : BasePlugin
    {
        public override void Load()
        {
            Log.LogInfo("ThornSin Gallery plugin loading");
            AddComponent<GalleryBehaviour>();
            Log.LogInfo("ThornSin Gallery plugin loaded");
        }
    }
}
