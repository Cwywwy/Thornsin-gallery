# inspect_fmod.ps1 - dump FMODUnity / FMOD type surface via Mono.Cecil
param([string]$Out = "D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\tools\fmod_surface.txt")
$ErrorActionPreference = "Stop"
Add-Type -Path "D:\111\game\ThornSin\BepInEx\core\Mono.Cecil.dll"
$interop = "D:\111\game\ThornSin\BepInEx\interop"
$targets = @(
    @{ path = "$interop\FMODUnity.dll"; filter = @("FMODUnity.RuntimeManager", "FMODUnity.EventReference", "FMODUnity.StudioEventEmitter") },
    @{ path = "$interop\FMODUnity.dll"; filter = @("FMODUnity.FMODEventReference") },
    @{ path = "$interop\FMODUnity.dll"; filter = @("FMODUnity.RuntimeUtils") },
    @{ path = "$interop\FMODUnity.dll"; filter = @("FMOD.GUID") },
    @{ path = "$interop\FMODUnity.dll"; filter = @("FMOD.Studio.EventInstance", "FMOD.Studio.EventDescription") }
)
$sb = New-Object System.Text.StringBuilder
foreach ($t in $targets) {
    $asm = [Mono.Cecil.AssemblyDefinition]::ReadAssembly($t.path)
    $null = $sb.AppendLine("")
    $null = $sb.AppendLine("== " + $asm.Name.Name + " : " + ($t.filter -join ", "))
    $matched = 0
    foreach ($type in $asm.MainModule.Types) {
        $hit = $false
        foreach ($f in $t.filter) { if ($type.FullName.StartsWith($f)) { $hit = $true; break } }
        if ($hit) {
            $matched++
            $null = $sb.AppendLine("TYPE " + $type.FullName + " [base:" + $(if ($type.BaseType) { $type.BaseType.FullName } else { "-" }) + "]")
            foreach ($fl in $type.Fields) { $null = $sb.AppendLine("  F " + $fl.FieldType.FullName + " " + $fl.Name) }
            foreach ($prop in $type.Properties) { $null = $sb.AppendLine("  P " + $prop.PropertyType.FullName + " " + $prop.Name) }
            foreach ($m in $type.Methods) {
                if ($m.IsGetter -or $m.IsSetter -or $m.IsConstructor) { continue }
                $ps = $m.Parameters | ForEach-Object { $_.ParameterType.FullName + " " + $_.Name }
                $null = $sb.AppendLine("  M " + $m.ReturnType.FullName + " " + $m.Name + "(" + ($ps -join ", ") + ")" + $(if ($m.IsStatic) { " static" } else { "" }))
            }
        }
    }
    $null = $sb.AppendLine("  (matched $matched types)")
    $asm.Dispose()
}
Set-Content -Path $Out -Value $sb.ToString() -Encoding UTF8
Write-Host "written to $Out"
