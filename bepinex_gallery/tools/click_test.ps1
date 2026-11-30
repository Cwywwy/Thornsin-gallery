# click test v3: DPI aware + foreground activation via ALT trick (ASCII only)
$sig = @"
using System;
using System.Runtime.InteropServices;
public class Ux {
    [DllImport("shcore.dll")] public static extern int SetProcessDpiAwareness(int v);
    [DllImport("user32.dll")] public static extern void mouse_event(uint dwFlags, int dx, int dy, uint dwData, UIntPtr dwExtraInfo);
    [DllImport("user32.dll")] public static extern void keybd_event(byte bVk, byte bScan, uint dwFlags, UIntPtr dwExtraInfo);
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    public const uint MOUSEEVENTF_LEFTDOWN = 0x0002;
    public const uint MOUSEEVENTF_LEFTUP = 0x0004;
    public const uint KEYEVENTF_KEYUP = 0x0002;
    public const byte VK_MENU = 0x12;
    public static void Click(int x, int y) {
        SetCursorPos(x, y);
        System.Threading.Thread.Sleep(220);
        mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, UIntPtr.Zero);
        System.Threading.Thread.Sleep(90);
        mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, UIntPtr.Zero);
    }
    public static void Key(byte vk) {
        keybd_event(vk, 0, 0, UIntPtr.Zero);
        System.Threading.Thread.Sleep(90);
        keybd_event(vk, 0, KEYEVENTF_KEYUP, UIntPtr.Zero);
    }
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
}
"@
Add-Type -TypeDefinition $sig
[void][Ux]::SetProcessDpiAwareness(2)
$h = (Get-Process ThornSin -ErrorAction SilentlyContinue | Select-Object -First 1).MainWindowHandle
Write-Host ("hwnd=" + $h)
$ok = [Ux]::Activate($h)
Write-Host ("active=" + $ok)
Start-Sleep -Milliseconds 500
$log = "D:\111\game\ThornSin\BepInEx\LogOutput.log"
function LogTail($n) {
    $fs = [System.IO.File]::Open($log, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
    $sr = New-Object System.IO.StreamReader($fs, [System.Text.Encoding]::UTF8)
    $t = $sr.ReadToEnd(); $sr.Close(); $fs.Close()
    ($t -split "`r?`n" | Select-Object -Last $n) -join "`n"
}
# 先点一下窗口标题栏区域激活（无害）
[Ux]::Click(1100, 8)
Start-Sleep -Milliseconds 800
Write-Host ("after titlebar click active=" + ([Ux]::GetForegroundWindow() -eq $h))
# 点击左侧列表第 3 行 HCG01（y=60+2*26+13=125）
[Ux]::Click(150, 125)
Start-Sleep -Seconds 5
Write-Host (LogTail 8)
& "D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\tools\screenshot.ps1"
