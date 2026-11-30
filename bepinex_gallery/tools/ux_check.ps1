Get-Process ThornSin -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 3
Copy-Item "D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\bin\ThornSinGallery.dll" "D:\111\game\ThornSin\BepInEx\plugins\ThornSinGallery" -Force
Copy-Item "D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\bin\ThornSinGallery.pdb" "D:\111\game\ThornSin\BepInEx\plugins\ThornSinGallery" -Force
Start-Process -FilePath "D:\111\game\ThornSin\ThornSin.exe" -WorkingDirectory "D:\111\game\ThornSin" | Out-Null
Start-Sleep -Seconds 25

$sig = @"
using System;
using System.Runtime.InteropServices;
public class Ck {
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
    [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
    [DllImport("user32.dll")] public static extern void keybd_event(byte b, byte s, uint f, UIntPtr e);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    public static bool Activate(IntPtr h) {
        keybd_event(0x12, 0, 0, UIntPtr.Zero); System.Threading.Thread.Sleep(80);
        SetForegroundWindow(h); System.Threading.Thread.Sleep(120);
        keybd_event(0x12, 0, 2, UIntPtr.Zero); System.Threading.Thread.Sleep(300);
        return GetForegroundWindow() == h;
    }
    public static void Click(int x, int y) {
        SetCursorPos(x, y); System.Threading.Thread.Sleep(150);
        mouse_event(2, 0, 0, 0, UIntPtr.Zero); System.Threading.Thread.Sleep(90);
        mouse_event(4, 0, 0, 0, UIntPtr.Zero); System.Threading.Thread.Sleep(300);
    }
}
"@
Add-Type -TypeDefinition $sig
$h = (Get-Process ThornSin | Select-Object -First 1).MainWindowHandle
Write-Host ("active=" + [Ck]::Activate($h))
& "D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\tools\screenshot.ps1"
Write-Host "--- click Gallery hint"
[Ck]::Click(80, 20)
Start-Sleep -Seconds 1
& "D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\tools\screenshot.ps1"
Write-Host "--- click a group row (Breastfeeding_01 y=72)"
[Ck]::Click(150, 72)
Start-Sleep -Seconds 5
& "D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\tools\screenshot.ps1"
