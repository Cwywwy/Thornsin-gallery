param(
    [int]$Only = 19,
    [string]$Keys = "G",
    [int]$WaitSec = 12
)
$ErrorActionPreference = "Stop"
$GameDir = "D:\111\game\ThornSin"
$Repo = "D:\111\game\ThornSin\ThornSinGallery"

$p = Get-Process ThornSin -ErrorAction SilentlyContinue | Select-Object -First 1
if ($p) { $p.CloseMainWindow() | Out-Null; Start-Sleep -Seconds 4; Get-Process ThornSin -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue; Start-Sleep -Seconds 2 }

Copy-Item "$Repo\bepinex_gallery\bin\ThornSinGallery.dll" "$GameDir\BepInEx\plugins\ThornSinGallery\ThornSinGallery.dll" -Force
Copy-Item "$Repo\bepinex_gallery\bin\ThornSinGallery.pdb" "$GameDir\BepInEx\plugins\ThornSinGallery\ThornSinGallery.pdb" -Force

$env:GALLERY_ONLY = "$Only"
$env:GALLERY_SHOW = "1"
Remove-Item Env:\GALLERY_ANIM -ErrorAction SilentlyContinue
Start-Process "$GameDir\ThornSin.exe"
Start-Sleep -Seconds $WaitSec

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public class Kb {
    [DllImport("user32.dll")] public static extern void keybd_event(byte b, byte s, uint f, UIntPtr e);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    public static bool Activate(IntPtr h) {
        keybd_event(0x12, 0, 0, UIntPtr.Zero); System.Threading.Thread.Sleep(80);
        SetForegroundWindow(h); System.Threading.Thread.Sleep(150);
        keybd_event(0x12, 0, 2, UIntPtr.Zero); System.Threading.Thread.Sleep(300);
        return GetForegroundWindow() == h;
    }
    public static void Press(byte vk) {
        keybd_event(vk, 0, 0, UIntPtr.Zero); System.Threading.Thread.Sleep(60);
        keybd_event(vk, 0, 2, UIntPtr.Zero); System.Threading.Thread.Sleep(150);
    }
}
"@
$h = (Get-Process ThornSin | Select-Object -First 1).MainWindowHandle
Write-Host ("active=" + [Kb]::Activate($h))
foreach ($ch in $Keys.ToCharArray()) {
    $vk = switch ($ch) { "G" { 0x47 } "F" { 0x46 } "N" { 0x4E } "P" { 0x50 } "Z" { 0x5A } default { 0 } }
    if ($vk -gt 0) { [Kb]::Press($vk) }
}
Start-Sleep -Seconds 3
& "$Repo\bepinex_gallery\tools\screenshot.ps1"
