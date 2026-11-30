Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
$sig = @"
using System;
using System.Runtime.InteropServices;
public struct RECT { public int Left, Top, Right, Bottom; }
public class W32 {
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT rect);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr hWnd, IntPtr after, int x, int y, int cx, int cy, uint flags);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr hWnd, System.Text.StringBuilder text, int max);
}
"@
Add-Type -TypeDefinition $sig
$proc = Get-Process ThornSin -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $proc) { Write-Host "game not running"; exit 1 }
$h = $proc.MainWindowHandle
if ($h -eq [IntPtr]::Zero) { Write-Host "no main window handle"; exit 1 }
$sb = New-Object System.Text.StringBuilder 512
[void][W32]::GetWindowText($h, $sb, 512)
Write-Host ("title: " + $sb.ToString())
[void][W32]::ShowWindow($h, 9)
Start-Sleep -Milliseconds 300
[void][W32]::SetForegroundWindow($h)
[void][W32]::SetWindowPos($h, [IntPtr]::new(-1), 0, 0, 0, 0, 0x0001 -bor 0x0002)
Start-Sleep -Milliseconds 1200
$r = New-Object RECT
[void][W32]::GetWindowRect($h, [ref]$r)
$w = $r.Right - $r.Left; $hgt = $r.Bottom - $r.Top
Write-Host ("window " + $w + "x" + $hgt + " at " + $r.Left + "," + $r.Top)
if ($w -le 0 -or $hgt -le 0) { Write-Host "bad rect"; exit 1 }
$bmp = New-Object System.Drawing.Bitmap($w, $hgt)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($r.Left, $r.Top, 0, 0, $bmp.Size)
$out = "D:\111\game\ThornSin\ThornSinGallery\tests\reports\shot-gallery-" + (Get-Date -Format "HHmmss") + ".png"
$bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
Write-Host "saved $out"
