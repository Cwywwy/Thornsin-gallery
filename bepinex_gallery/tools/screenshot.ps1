Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
$sig = @"
using System;
using System.Runtime.InteropServices;
public struct RECTS { public int Left, Top, Right, Bottom; }
public class WS {
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECTS r);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint flags);
    [DllImport("user32.dll")] public static extern void keybd_event(byte b, byte s, uint f, UIntPtr e);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    public static bool Force(IntPtr h) {
        ShowWindow(h, 9);
        keybd_event(0x12, 0, 0, UIntPtr.Zero); System.Threading.Thread.Sleep(60);
        SetForegroundWindow(h); System.Threading.Thread.Sleep(120);
        keybd_event(0x12, 0, 2, UIntPtr.Zero); System.Threading.Thread.Sleep(200);
        SetWindowPos(h, IntPtr.Zero, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0040);
        return GetForegroundWindow() == h;
    }
}
"@
Add-Type -TypeDefinition $sig
$proc = Get-Process ThornSin -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $proc) { Write-Host "game not running"; exit 1 }
$h = $proc.MainWindowHandle
if ($h -eq [IntPtr]::Zero) { Write-Host "no main window"; exit 1 }
$ok = [WS]::Force($h)
Write-Host ("foreground=" + $ok)
Start-Sleep -Milliseconds 1600
$r = New-Object RECTS
[void][WS]::GetWindowRect($h, [ref]$r)
$w = $r.Right - $r.Left; $hh = $r.Bottom - $r.Top
if ($w -le 0 -or $hh -le 0) { Write-Host "bad rect"; exit 1 }
$bmp = New-Object System.Drawing.Bitmap($w, $hh)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($r.Left, $r.Top, 0, 0, $bmp.Size)
$out = "D:\111\game\ThornSin\ThornSinGallery\tests\reports\shot-gallery-" + (Get-Date -Format "HHmmss") + ".png"
$bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
Write-Host "saved $out"
