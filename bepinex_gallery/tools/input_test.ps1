$sig = @"
using System;
using System.Runtime.InteropServices;
public class InputSim {
    [DllImport("user32.dll")] public static extern void mouse_event(uint dwFlags, int dx, int dy, uint dwData, UIntPtr dwExtraInfo);
    [DllImport("user32.dll")] public static extern void keybd_event(byte bVk, byte bScan, uint dwFlags, UIntPtr dwExtraInfo);
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    public const uint MOUSEEVENTF_LEFTDOWN = 0x0002;
    public const uint MOUSEEVENTF_LEFTUP = 0x0004;
    public const uint KEYEVENTF_KEYUP = 0x0002;
    public static void Click(int x, int y) {
        SetCursorPos(x, y);
        System.Threading.Thread.Sleep(250);
        mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, UIntPtr.Zero);
        System.Threading.Thread.Sleep(80);
        mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, UIntPtr.Zero);
    }
    public static void Key(byte vk) {
        keybd_event(vk, 0, 0, UIntPtr.Zero);
        System.Threading.Thread.Sleep(80);
        keybd_event(vk, 0, KEYEVENTF_KEYUP, UIntPtr.Zero);
    }
}
"@
Add-Type -TypeDefinition $sig
$h = (Get-Process ThornSin -ErrorAction SilentlyContinue | Select-Object -First 1).MainWindowHandle
[void][InputSim]::ShowWindow($h, 9)
[void][InputSim]::SetForegroundWindow($h)
Start-Sleep -Milliseconds 900
$shot = "D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\tools\screenshot.ps1"

# 1) F5 关闭训练器
[InputSim]::Key(0x74)
Start-Sleep -Seconds 2
& $shot

# 2) 点击左侧列表第 3 行 HCG01（y=60+2*26+13=125）
[InputSim]::Click(150, 125)
Start-Sleep -Seconds 5
& $shot

# 3) 点击右侧动画列表第 3 行（y=32+2*26+13=97）
[InputSim]::Click(2030, 97)
Start-Sleep -Seconds 3
& $shot
