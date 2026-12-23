# Teste final do ambiente no Windows: compila o projeto, exporta e importa o modelo de teste.
# Uso:  powershell -ExecutionPolicy Bypass -File Tools\Validation\verify_env.ps1 [-Engine "C:\...\UE_5.x"]
param([string]$Engine)
$root = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$project = Join-Path $root 'Project\StreetBrasil.uproject'
$rows = [System.Collections.Generic.List[string]]::new()
function Note($item, $ok, $detail) { $mark = if ($ok) { 'OK' } else { 'FALHOU' }; $rows.Add("| $item | $mark | $detail |"); Write-Host "$mark  $item  $detail" }

$wanted = (Get-Content $project -Raw | ConvertFrom-Json).EngineAssociation
if (-not $Engine) { $Engine = (Get-ItemProperty "HKLM:\SOFTWARE\EpicGames\Unreal Engine\$wanted" -ErrorAction SilentlyContinue).InstalledDirectory }
$hasEngine = $Engine -and (Test-Path (Join-Path $Engine 'Engine\Build\BatchFiles\Build.bat'))
Note "Unreal Engine $wanted" $hasEngine "$Engine"

$blender = Get-ChildItem "$env:ProgramFiles\Blender Foundation\*\blender.exe" -ErrorAction SilentlyContinue | Sort-Object FullName | Select-Object -Last 1
Note 'Blender' ([bool]$blender) "$($blender.FullName)"
if ($blender) {
  & $blender.FullName -b --python-exit-code 1 -P (Join-Path $root 'Blender\Scripts\create_template.py') | Out-Null
  $fbx = Join-Path $root 'Blender\Exports\Test\SM_Test_Calibration.fbx'
  Note 'Exportacao do modelo de teste' ($LASTEXITCODE -eq 0 -and (Test-Path $fbx)) $fbx
}
& python (Join-Path $root 'Tools\Python\sb_tools.py') verify
Note 'Python e estrutura' ($LASTEXITCODE -eq 0) 'sb_tools.py verify'
& git -C $root lfs env | Out-Null
Note 'Git e Git LFS' ($LASTEXITCODE -eq 0) ''

if ($hasEngine) {
  & (Join-Path $Engine 'Engine\Build\BatchFiles\Build.bat') StreetBrasilEditor Win64 Development "-Project=$project" -WaitMutex
  $built = $LASTEXITCODE -eq 0
  Note 'Compilacao C++ (editor)' $built 'log no console acima'
  if ($built) {
    $report = Join-Path $root 'Project\Saved\SB_import_test.json'
    Remove-Item $report -ErrorAction SilentlyContinue
    $script = Join-Path $root 'Tools\Export\ue_import_test.py'
    & (Join-Path $Engine 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe') $project -run=pythonscript "-script=$script" -unattended -nosplash
    $result = if (Test-Path $report) { Get-Content $report -Raw | ConvertFrom-Json }
    Note 'Projeto inicializavel' ([bool]$result) 'editor em linha de comando'
    Note 'Importacao na Unreal' ([bool]$result.ok) ($result | ConvertTo-Json -Compress)
  }
}
$out = Join-Path $root 'Documentation\Testing\VALIDATION_WINDOWS.md'
$lines = @('# Validacao no Windows', '', "Gerado em $(Get-Date -Format 'yyyy-MM-dd HH:mm').", '', '| Item | Resultado | Detalhe |', '|---|---|---|') + $rows
[System.IO.File]::WriteAllLines($out, [string[]]$lines, [System.Text.UTF8Encoding]::new($false))
Write-Host "Relatorio: $out"
