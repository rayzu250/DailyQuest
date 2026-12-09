# Ejecuta todas las suites y resume el estado de cada una.
# Uso: powershell -ExecutionPolicy Bypass -File tests\run-all.ps1 [-ProjectDir <ruta>] [-SdkDir <renpy-sdk>]
# Por defecto prueba el proyecto actual con un savedir aislado; pasa -ProjectDir
# para correr sobre una copia. Los baselines de imagen se regeneran siempre
# (--overwrite-screenshots), así que un cambio visual no reporta un falso fallo.
#
# Fases:
#   A) arranque musical: exige un savedir virgen y dos procesos encadenados.
#   B) cadena de suites con savedir virgen por suite (ninguna hereda el estado de
#      la anterior); la unica excepcion es quest_restore, que prueba el documento
#      que deja quest.
#   C) ocean_theme aislado.
param(
    [string]$ProjectDir = (Split-Path (Split-Path $PSCommandPath)),
    [string]$SdkDir = $env:RENPY_SDK
)
if ($SdkDir) { $env:RENPY_SDK = $SdkDir }

$ProjectDir = (Resolve-Path $ProjectDir).Path
$runner = Join-Path (Split-Path $PSCommandPath) 'run-one.ps1'
$saves = Join-Path $ProjectDir 'tests\runtime-saves'
"Proyecto: $ProjectDir"

function Reset-Savedir {
    Remove-Item -Recurse -Force $saves -ErrorAction SilentlyContinue
    New-Item -ItemType Directory -Force -Path $saves | Out-Null
}

function Invoke-Suite {
    param([string]$Name, [int]$TimeoutSec)
    $output = powershell -ExecutionPolicy Bypass -File $runner -TestCase $Name -ProjectDir $ProjectDir -TimeoutSec $TimeoutSec
    $status = ($output | Where-Object { $_ -match 'Status:' } | Select-Object -First 1)
    if (-not $status) { $status = '(sin status)' }
    $failed = ($output | Where-Object { $_ -match '^\s+FAILED  ' } | ForEach-Object { $_.Trim() }) -join ', '
    '{0,-24} {1} {2}' -f $Name, $status.Trim(), $failed
}

Reset-Savedir
'--- fase A: arranque musical ---'
Invoke-Suite 'music_first_launch' 70
Invoke-Suite 'music_resume_launch' 70

Reset-Savedir
'--- fase B: cadena de suites ---'
$chain = @(
    @{ t = 'quest'; s = 90 },
    @{ t = 'quest_restore'; s = 40 },
    @{ t = 'secondary'; s = 80 },
    @{ t = 'base_rooms'; s = 60 },
    @{ t = 'expanded_worlds'; s = 70 },
    @{ t = 'help_notifications'; s = 60 },
    @{ t = 'illustrated_themes'; s = 70 },
    @{ t = 'options_guide'; s = 70 },
    @{ t = 'reminders'; s = 70 },
    @{ t = 'recurrence_edit'; s = 80 },
    @{ t = 'list_end_date'; s = 60 },
    @{ t = 'rename_task'; s = 60 },
    @{ t = 'startup'; s = 60 }
)
foreach ($item in $chain) {
    if ($item.t -ne 'quest_restore') { Reset-Savedir }
    Invoke-Suite $item.t $item.s
}

Reset-Savedir
'--- fase C: ocean_theme ---'
Invoke-Suite 'ocean_theme' 90
