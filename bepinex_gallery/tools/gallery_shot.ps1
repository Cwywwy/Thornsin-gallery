param([int]$Index = 19)
$ErrorActionPreference = "Stop"
Get-Process ThornSin -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 3
Copy-Item "D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\bin\ThornSinGallery.dll" "D:\111\game\ThornSin\BepInEx\plugins\ThornSinGallery" -Force
Copy-Item "D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\bin\ThornSinGallery.pdb" "D:\111\game\ThornSin\BepInEx\plugins\ThornSinGallery" -Force
$env:GALLERY_ONLY = "$Index"
Start-Process -FilePath "D:\111\game\ThornSin\ThornSin.exe" -WorkingDirectory "D:\111\game\ThornSin" | Out-Null
Start-Sleep -Seconds 30
& "D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\tools\screenshot.ps1"
$log = "D:\111\game\ThornSin\BepInEx\LogOutput.log"
$fs = [System.IO.File]::Open($log, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
$sr = New-Object System.IO.StreamReader($fs, [System.Text.Encoding]::UTF8)
$txt = $sr.ReadToEnd(); $sr.Close(); $fs.Close()
$txt -split "`r?`n" | Select-String -Pattern "only load|loaded ok|cam.bounds|SetSkin|skin ->" | Select-Object -Last 6 | ForEach-Object { $_.ToString() }
