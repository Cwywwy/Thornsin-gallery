# shot-window.ps1 | dsh-agent | tests | capture a window of a process by title into tests\reports
param(
    [string]$ProcessName = "ThornSinGallery",
    [string]$Title = "ThornSin Gallery",
    [string]$Out = ""
)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing
$sig = @"
using System;
using System.Text;
using System.Runtime.InteropServices;
public class WShot {
    public delegate bool EnumProc(IntPtr h, IntPtr l);
    [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr l);
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
    [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECTZ r);
    [DllImport("user32.dll")] public static extern uint GetDpiForWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
}
public struct RECTZ { public int Left, Top, Right, Bottom; }
"@
Add-Type -TypeDefinition $sig

$target = (Get-Process $ProcessName -ErrorAction Stop | Select-Object -First 1).Id
$script:hwnd = [IntPtr]::Zero
$cb = [WShot+EnumProc]{
    param($h, $l)
    $pid2 = 0
    [void][WShot]::GetWindowThreadProcessId($h, [ref]$pid2)
    if ($pid2 -eq $target -and [WShot]::IsWindowVisible($h)) {
        $sb = New-Object System.Text.StringBuilder 256
        [void][WShot]::GetWindowText($h, $sb, 256)
        if ($sb.ToString() -eq $Title) { $script:hwnd = $h }
    }
    return $true
}
[void][WShot]::EnumWindows($cb, [IntPtr]::Zero)
if ($script:hwnd -eq [IntPtr]::Zero) { Write-Host "window '$Title' not found"; exit 1 }

$r = New-Object RECTZ
[void][WShot]::GetWindowRect($script:hwnd, [ref]$r)
$scale = [WShot]::GetDpiForWindow($script:hwnd) / 96.0
if ($scale -lt 1) { $scale = 1 }
$w = [int](($r.Right - $r.Left) * $scale)
$hh = [int](($r.Bottom - $r.Top) * $scale)
$bmp = New-Object System.Drawing.Bitmap($w, $hh)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$hdc = $g.GetHdc()
[void][WShot]::PrintWindow($script:hwnd, $hdc, 2)
$g.ReleaseHdc($hdc)
$g.Dispose()
if ($Out -eq "") {
    $Out = "D:\111\game\ThornSin\ThornSinGallery\tests\reports\shot-window-" + (Get-Date -Format "HHmmss") + ".png"
}
$bmp.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()
Write-Host "saved $Out ($w x $hh)"
