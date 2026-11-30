# keyboard driven interaction test (ASCII only)
$sig = @"
using System;
using System.Runtime.InteropServices;
public class Kx {
    [DllImport("user32.dll")] public static extern void keybd_event(byte bVk, byte bScan, uint dwFlags, UIntPtr dwExtraInfo);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    public const uint KEYEVENTF_KEYUP = 0x0002;
    public const byte VK_MENU = 0x12;
    public static bool Activate(IntPtr h) {
        ShowWindow(h, 9);
        BringWindowToTop(h);
        keybd_event(VK_MENU, 0, 0, UIntPtr.Zero);
        System.Threading.Thread.Sleep(80);
        SetForegroundWindow(h);
        System.Threading.Thread.Sleep(120);
        keybd_event(VK_MENU, 0, KEYEVENTF_KEYUP, UIntPtr.Zero);
        System.Threading.Thread.Sleep(300);
        return GetForegroundWindow() == h;
    }
    public static void Key(byte vk) {
        keybd_event(vk, 0, 0, UIntPtr.Zero);
        System.Threading.Thread.Sleep(70);
        keybd_event(vk, 0, KEYEVENTF_KEYUP, UIntPtr.Zero);
        System.Threading.Thread.Sleep(120);
    }
}
"@
Add-Type -TypeDefinition $sig
$h = (Get-Process ThornSin -ErrorAction SilentlyContinue | Select-Object -First 1).MainWindowHandle
$ok = [Kx]::Activate($h)
Write-Host ("active=" + $ok)
$shot = "D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\tools\screenshot.ps1"

# F9 off
[Kx]::Key(0x78)
Start-Sleep -Seconds 1
& $shot
# F9 on
[Kx]::Key(0x78)
Start-Sleep -Seconds 1
& $shot
# Down x3 then Enter
[Kx]::Key(0x28); [Kx]::Key(0x28); [Kx]::Key(0x28)
Start-Sleep -Milliseconds 400
[Kx]::Key(0x0D)
Start-Sleep -Seconds 6
& $shot
# N (next anim)
[Kx]::Key(0x4E)
Start-Sleep -Seconds 2
& $shot
# ] (next skin)
[Kx]::Key(0xDD)
Start-Sleep -Seconds 2
& $shot
