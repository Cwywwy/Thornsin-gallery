# inspect_dlls.ps1 - dump type/member surface of plugin-relevant assemblies via Mono.Cecil
param(
    [string]$Out = "D:\111\game\ThornSin\ThornSinGallery\bepinex_gallery\tools\dll_surface.txt"
)
$ErrorActionPreference = "Stop"
Add-Type -Path "D:\111\game\ThornSin\BepInEx\core\Mono.Cecil.dll"
$core = "D:\111\game\ThornSin\BepInEx\core"
$interop = "D:\111\game\ThornSin\BepInEx\interop"
$targets = @(
    @{ path = "$core\BepInEx.Core.dll";             filter = @("BepInEx.BaseUnityPlugin", "BepInEx.PluginInfo", "BepInEx.BepInPlugin", "BepInEx.Logging") },
    @{ path = "$core\BepInEx.Unity.IL2CPP.dll";    filter = @("BepInEx.Unity.IL2CPP") },
    @{ path = "$core\Il2CppInterop.Runtime.dll";   filter = @("UnityEngine") },
    @{ path = "$interop\UnityEngine.CoreModule.dll"; filter = @("UnityEngine.GameObject", "UnityEngine.MonoBehaviour", "UnityEngine.Component", "UnityEngine.Object", "UnityEngine.Transform", "UnityEngine.Behaviour", "UnityEngine.ScriptableObject") },
    @{ path = "$interop\UnityEngine.IMGUIModule.dll"; filter = @("UnityEngine.GUI", "UnityEngine.GUILayout", "UnityEngine.GUIStyle", "UnityEngine.GUISkin", "UnityEngine.GUIUtility", "UnityEngine.GUIContent") },
    @{ path = "$interop\UnityEngine.InputLegacyModule.dll"; filter = @("UnityEngine.Input", "UnityEngine.KeyCode") },
    @{ path = "$interop\spine-unity.dll";          filter = @("Spine.Unity") },
    @{ path = "$interop\spine-csharp.dll";         filter = @("Spine.Animation", "Spine.AnimationState", "Spine.SkeletonData", "Spine.TrackEntry", "Spine.Skeleton", "Spine.Skin", "Spine.EventData", "Spine.MixAndMatch") },
    @{ path = "$interop\Unity.Addressables.dll";   filter = @("UnityEngine.AddressableAssets") },
    @{ path = "$interop\Unity.ResourceManager.dll"; filter = @("UnityEngine.ResourceManagement.AsyncOperations.AsyncOperationHandle") }
)
$sb = New-Object System.Text.StringBuilder
foreach ($t in $targets) {
    $asm = [Mono.Cecil.AssemblyDefinition]::ReadAssembly($t.path)
    $null = $sb.AppendLine("")
    $null = $sb.AppendLine("======================================================================")
    $null = $sb.AppendLine("ASSEMBLY: " + $asm.Name.Name)
    $null = $sb.AppendLine("  refs: " + (($asm.MainModule.AssemblyReferences | ForEach-Object { $_.Name }) -join ", "))
    $null = $sb.AppendLine("======================================================================")
    $matched = 0
    foreach ($type in $asm.MainModule.Types) {
        $full = $type.FullName
        $hit = $false
        foreach ($f in $t.filter) { if ($full.StartsWith($f)) { $hit = $true; break } }
        if ($hit) {
            $matched++
            $null = $sb.AppendLine(("TYPE " + $full + "  [base: " + $(if ($type.BaseType) { $type.BaseType.FullName } else { "-" }) + "]"))
            foreach ($prop in $type.Properties) {
                $null = $sb.AppendLine(("  P " + $prop.PropertyType.FullName + " " + $prop.Name + $(if ($prop.GetMethod) { " {get}" } else { "" }) + $(if ($prop.SetMethod) { " {set}" } else { "" })))
            }
            foreach ($m in $type.Methods) {
                if ($m.IsGetter -or $m.IsSetter -or $m.IsConstructor) { continue }
                $ps = $m.Parameters | ForEach-Object { $_.ParameterType.FullName + " " + $_.Name }
                $null = $sb.AppendLine(("  M " + $m.ReturnType.FullName + " " + $m.Name + "(" + ($ps -join ", ") + ")" + $(if ($m.IsStatic) { " static" } else { "" })))
            }
        }
    }
    $null = $sb.AppendLine("  (matched $matched types)")
    $asm.Dispose()
}
Set-Content -Path $Out -Value $sb.ToString() -Encoding UTF8
Write-Host "written to $Out"
