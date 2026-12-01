param(
    [string]$Exe = "D:\111\game\ThornSin\ThornSinGallery\dist\ThornSinGallery\ThornSinGallery.exe",
    [string]$OutPrefix = "shot-desktop-combo"
)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public struct RECTD { public int Left, Top, Right, Bottom; }
public class DW {
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECTD r);
    [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
    [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
    [DllImport("user32.dll")] public static extern IntPtr FindWindowW(string cls, string title);
    [DllImport("user32.dll")] public static extern uint GetDpiForWindow(IntPtr h);
    public static void Click(int x, int y) {
        SetCursorPos(x, y); System.Threading.Thread.Sleep(200);
        mouse_event(2, 0, 0, 0, UIntPtr.Zero); System.Threading.Thread.Sleep(100);
        mouse_event(4, 0, 0, 0, UIntPtr.Zero);
    }
}
"@
function Capture([IntPtr]$h, [string]$file) {
    $r = New-Object RECTD
    [void][DW]::GetWindowRect($h, [ref]$r)
    $dpi = [DW]::GetDpiForWindow($h)
    $scale = $dpi / 96.0
    $w = [int](($r.Right - $r.Left) * $scale)
    $hh = [int](($r.Bottom - $r.Top) * $scale)
    $bmp = New-Object System.Drawing.Bitmap($w, $hh)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $hdc = $g.GetHdc()
    $ok = [DW]::PrintWindow($h, $hdc, 2)
    $g.ReleaseHdc($hdc); $g.Dispose()
    $bmp.Save($file, [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
    Write-Host ("captured " + $file + " ok=" + $ok + " " + $w + "x" + $hh)
}

Get-Process ThornSinGallery -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Start-Process $Exe
Start-Sleep -Seconds 8
$proc = Get-Process ThornSinGallery -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $proc) { Write-Host "process not found"; exit 1 }
$h = $proc.MainWindowHandle
if ($h -eq [IntPtr]::Zero) { Write-Host "window not found"; exit 1 }
[void][DW]::SetForegroundWindow($h)
Start-Sleep -Milliseconds 800
$r = New-Object RECTD
[void][DW]::GetWindowRect($h, [ref]$r)
$dpi = [DW]::GetDpiForWindow($h)
Write-Host ("rect " + ($r.Right - $r.Left) + "x" + ($r.Bottom - $r.Top) + " dpi=" + $dpi)
# 点击第一张卡片（按窗口物理矩形比例）
$k = $dpi / 96.0
$wl = [int]($r.Left * $k); $wt = [int]($r.Top * $k)
$ww = [int](($r.Right - $r.Left) * $k); $wh = [int](($r.Bottom - $r.Top) * $k)
Write-Host ("phys window " + $wl + "," + $wt + " " + $ww + "x" + $wh)
$cx = $wl + [int](0.21 * $ww)
$cy = $wt + [int](0.47 * $wh)
Write-Host ("click phys " + $cx + "," + $cy)
[DW]::Click($cx, $cy)
Start-Sleep -Seconds 5
Capture $h ("D:\111\game\ThornSin\ThornSinGallery\tests\reports\" + $OutPrefix + "-viewer.png")
