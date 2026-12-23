# Auditoria do computador (somente leitura; nao instala nem altera nada).
# Uso, na raiz do repositorio:  powershell -ExecutionPolicy Bypass -File Tools\Validation\audit_windows.ps1
$ErrorActionPreference = 'SilentlyContinue'
$root = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$hw = [System.Collections.Generic.List[string]]::new()
$sw = [System.Collections.Generic.List[string]]::new()

$os = Get-CimInstance Win32_OperatingSystem
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
$ram = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB, 1)
$hw.Add('# Auditoria de hardware'); $hw.Add(''); $hw.Add("Gerado em $(Get-Date -Format 'yyyy-MM-dd HH:mm') por audit_windows.ps1.")
$hw.Add(''); $hw.Add('| Item | Valor |'); $hw.Add('|---|---|')
$hw.Add("| Sistema | $($os.Caption) $($os.Version) |")
$hw.Add("| Processador | $($cpu.Name.Trim()) ($($cpu.NumberOfCores) nucleos / $($cpu.NumberOfLogicalProcessors) threads) |")
$hw.Add("| Memoria RAM | $ram GB |")
# AdapterRAM do WMI satura em 4 GB; o registro informa o valor de 64 bits
$vramMax = 0
foreach ($key in Get-ChildItem 'HKLM:\SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}') {
  $p = Get-ItemProperty $key.PSPath
  if ($p.'HardwareInformation.qwMemorySize') {
    $vram = [math]::Round($p.'HardwareInformation.qwMemorySize' / 1GB, 1)
    $vramMax = [math]::Max($vramMax, $vram)
    $hw.Add("| Placa de video | $($p.DriverDesc), $vram GB, driver $($p.DriverVersion) |")
  }
}
if ($vramMax -eq 0) {
  foreach ($g in Get-CimInstance Win32_VideoController) { $hw.Add("| Placa de video | $($g.Name), VRAM nao identificada, driver $($g.DriverVersion) |") }
}
foreach ($d in Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3') {
  $hw.Add("| Disco $($d.DeviceID) | $([math]::Round($d.FreeSpace/1GB)) GB livres de $([math]::Round($d.Size/1GB)) GB |")
}

# perfil sugerido (regra de partida; ajustar apos medir com 'stat unit' no projeto)
if ($vramMax -ge 12 -and $ram -ge 32) { $tier = 'Alto: escalabilidade Epic, Lumen e VSM ligados, meta 60 fps em 1440p.' }
elseif ($vramMax -ge 8 -and $ram -ge 16) { $tier = 'Medio: escalabilidade High, Lumen por software, TSR, meta 60 fps em 1080p.' }
else { $tier = 'Baixo ou nao identificado: escalabilidade Medium, avaliar desligar Lumen e VSM, meta 30-60 fps em 1080p.' }
$hw.Add(''); $hw.Add("## Recomendacao inicial"); $hw.Add(''); $hw.Add($tier)

$sw.Add('# Versoes de software'); $sw.Add(''); $sw.Add('| Ferramenta | Encontrado |'); $sw.Add('|---|---|')
function Row($name, $value) { if (-not $value) { $value = '**nao encontrado**' }; $sw.Add("| $name | $value |") }
$ue = Get-ChildItem 'HKLM:\SOFTWARE\EpicGames\Unreal Engine' | ForEach-Object { "$($_.PSChildName) em $((Get-ItemProperty $_.PSPath).InstalledDirectory)" }
Row 'Unreal Engine' ($ue -join '; ')
$vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
if (Test-Path $vswhere) {
  Row 'Visual Studio' ((& $vswhere -all -products * -format json | ConvertFrom-Json | ForEach-Object { "$($_.displayName) $($_.installationVersion)" }) -join '; ')
  Row 'Workload Desenvolvimento de jogos com C++' (& $vswhere -latest -products * -requires Microsoft.VisualStudio.Workload.NativeGame -property displayName)
  $msvc = & $vswhere -latest -products * -property installationPath
  Row 'MSVC toolsets' ((Get-ChildItem "$msvc\VC\Tools\MSVC" | Select-Object -ExpandProperty Name) -join ', ')
} else { Row 'Visual Studio' $null }
Row 'Windows SDK' ((Get-ChildItem "${env:ProgramFiles(x86)}\Windows Kits\10\Include" | Select-Object -ExpandProperty Name) -join ', ')
$blender = Get-ChildItem "$env:ProgramFiles\Blender Foundation\*\blender.exe" | ForEach-Object { (& $_.FullName --version | Select-Object -First 1) }
Row 'Blender' ($blender -join '; ')
Row 'Python (sistema)' (& python --version)
Row 'Git' (& git --version)
Row 'Git LFS' (& git lfs version)
Row '.NET SDK' ((& dotnet --list-sdks) -join '; ')

$enc = [System.Text.UTF8Encoding]::new($false)
[System.IO.File]::WriteAllLines((Join-Path $root 'Documentation\Architecture\HARDWARE_AUDIT.md'), $hw, $enc)
[System.IO.File]::WriteAllLines((Join-Path $root 'Documentation\Architecture\SOFTWARE_VERSIONS.md'), $sw, $enc)
$hw; ''; $sw
