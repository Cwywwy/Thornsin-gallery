# interactive UI verification: skin change + group switch + animation switch
$sig = @"
using System;
using System.Runtime.InteropServices;
public class Ix {
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
    [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
    [DllImport("user32.dll")] public static extern void keybd_event(byte b, byte s, uint f, UIntPtr e);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr h);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    public const uint UP = 0x0002;
    public const byte MENU = 0x12;
    public static bool Activate(IntPtr h) {
        ShowWindow(h, 9);
        BringWindowToTop(h);
        keybd_event(MENU, 0, 0, UIntPtr.Zero);
        System.Threading.Thread.Sleep(80);
        SetForegroundWindow(h);
        System.Threading.Thread.Sleep(120);
        keybd_event(MENU, 0, UP, UIntPtr.Zero);
        System.Threading.Thread.Sleep(300);
        return GetForegroundWindow() == h;
    }
    public static void Click(int x, int y) {
        SetCursorPos(x, y);
        System.Threading.Thread.Sleep(120);
        mouse_event(0x0002, 0, 0, 0, UIntPtr.Zero);
        System.Threading.Thread.Sleep(90);
        mouse_event(0x0004, 0, 0, 0, UIntPtr.Zero);
        System.Threading.Thread.Sleep(250);
    }
}
"@
Add-Type -TypeDefinition $sig
$h = (Get-Process ThornSin -ErrorAction SilentlyContinue | Select-Object -First 1).MainWindowHandle
Write-Host ("active=" + [Ix]::Activate($h))
$shot = "D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\tools\screenshot.ps1"

# 1) current view (H_020 after TEST_ALL)
& $shot
# 2) click a skin row in right panel (skins list area)
[Ix]::Click(1960, 560)
Start-Sleep -Seconds 1
& $shot
# 3) switch to CG tab then click HCG01 row (row index 2)
[Ix]::Click(44, 36)
Start-Sleep -Milliseconds 400
[Ix]::Click(150, 125)
Start-Sleep -Seconds 5
& $shot
# 4) click second animation row in right panel
[Ix]::Click(1960, 100)
Start-Sleep -Seconds 3
& $shot
