[CmdletBinding()]
param(
  [string]$Root = (Split-Path -Parent $MyInvocation.MyCommand.Path)
)

$ErrorActionPreference = 'Stop'
$hasError = $false

function Write-Check([string]$Name, [bool]$Ok, [string]$Detail, [bool]$Required = $true) {
  $prefix = if ($Ok) { 'OK' } elseif ($Required) { 'ERROR' } else { 'ADVERTENCIA' }
  Write-Host "[$prefix] ${Name}: $Detail"
  if (-not $Ok -and $Required) { $script:hasError = $true }
}

$exe = Join-Path $Root 'AudioColacionAulaMagna.exe'
$internal = Join-Path $Root '_internal'
$model = Join-Path $internal 'models\vosk-es\am'
$theme = Join-Path $internal 'utn_haedo_app_theme\static\css\utn_haedo_theme.css'
$configDir = Join-Path $Root 'config'
$logsDir = Join-Path $Root 'logs'

Write-Check 'Ejecutable' (Test-Path -LiteralPath $exe) $exe
Write-Check 'Modelo Vosk' (Test-Path -LiteralPath $model) $model
Write-Check 'Tema institucional' (Test-Path -LiteralPath $theme) $theme
Write-Check 'Carpeta de configuración' (Test-Path -LiteralPath $configDir) $configDir
Write-Check 'Carpeta de logs' (Test-Path -LiteralPath $logsDir) $logsDir

try {
  $probe = Join-Path $configDir '.write_probe'
  [System.IO.File]::WriteAllText($probe, 'ok')
  Remove-Item -LiteralPath $probe -Force
  Write-Check 'Permiso de escritura' $true $configDir
} catch {
  Write-Check 'Permiso de escritura' $false $_.Exception.Message
}

$audioDevices = @(Get-CimInstance Win32_SoundDevice -ErrorAction Stop | Select-Object -ExpandProperty Name)
$audioDetail = if ($audioDevices.Count) { $audioDevices -join '; ' } else { 'No detectados; validar durante la prueba física con la consola del Aula Magna' }
Write-Check 'Dispositivos de audio' ($audioDevices.Count -gt 0) $audioDetail $false

$vlc = (Get-Command vlc -ErrorAction SilentlyContinue)
if (-not $vlc) {
  $vlcPath = Join-Path ${env:ProgramFiles} 'VideoLAN\VLC\vlc.exe'
  $vlc = if (Test-Path -LiteralPath $vlcPath) { $vlcPath } else { $null }
}
Write-Check 'VLC de respaldo' ($null -ne $vlc) 'Instale VLC si no está disponible' $false

try {
  $streamDeck = @(Get-CimInstance Win32_PnPEntity -ErrorAction Stop | Where-Object { $_.Name -match 'Stream Deck|Elgato' })
  Write-Check 'Stream Deck' ($streamDeck.Count -gt 0) 'No detectado; conectar solo si será usado' $false
} catch {
  Write-Check 'Stream Deck' $false 'No se pudo consultar; verifique visualmente' $false
}

$configuration = Join-Path $configDir 'app_config.json'
if (Test-Path -LiteralPath $configuration) {
  try {
    $data = Get-Content -LiteralPath $configuration -Raw | ConvertFrom-Json
    $missing = @($data.songs | Where-Object { $_.path -and -not (Test-Path -LiteralPath $_.path) })
    $songsDetail = if ($missing.Count) { "Faltan $($missing.Count) archivos" } else { 'Rutas disponibles o sin canciones cargadas' }
    Write-Check 'MP3 configurados' ($missing.Count -eq 0) $songsDetail
  } catch {
    Write-Check 'Configuración de canciones' $false $_.Exception.Message
  }
} else {
  Write-Check 'Configuración de canciones' $false 'No existe app_config.json todavía' $false
}

if ($hasError) { exit 1 }
