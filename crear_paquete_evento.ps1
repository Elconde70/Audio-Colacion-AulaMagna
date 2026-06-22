[CmdletBinding()]
param(
  [string]$EventConfig = (Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) 'config\app_config.json'),
  [string]$Destination = (Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) 'paquetes_portables\AudioColacionAulaMagna_v1.0.0-rc1_portable')
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$bundle = Join-Path $root 'dist\AudioColacionAulaMagna'

if (-not (Test-Path -LiteralPath (Join-Path $bundle 'AudioColacionAulaMagna.exe'))) {
  throw 'No existe el onedir. Ejecute build_windows_onedir.ps1 antes de crear el paquete.'
}
if (Test-Path -LiteralPath $Destination) {
  throw "El destino ya existe: $Destination. Elija una carpeta nueva para no sobrescribir una preparación previa."
}

New-Item -ItemType Directory -Path $Destination -Force | Out-Null
Get-ChildItem -LiteralPath $bundle -Force | Copy-Item -Destination $Destination -Recurse -Force

$destinationConfig = Join-Path $Destination 'config'
$destinationLogs = Join-Path $Destination 'logs'
New-Item -ItemType Directory -Path $destinationConfig,$destinationLogs -Force | Out-Null
if (Test-Path -LiteralPath $EventConfig) {
  Copy-Item -LiteralPath $EventConfig -Destination (Join-Path $destinationConfig 'app_config.json') -Force
  $eventRoot = Split-Path -Parent $EventConfig
  if ((Split-Path -Leaf $EventConfig) -eq 'configuracion.json' -and (Test-Path -LiteralPath (Join-Path $eventRoot 'canciones'))) {
    $eventsDestination = Join-Path $Destination ('audio\eventos\' + (Split-Path -Leaf $eventRoot))
    New-Item -ItemType Directory -Path (Split-Path -Parent $eventsDestination) -Force | Out-Null
    Copy-Item -LiteralPath $eventRoot -Destination $eventsDestination -Recurse -Force
  }
}

Get-ChildItem -LiteralPath $destinationLogs -File -Recurse -ErrorAction SilentlyContinue | Remove-Item -Force
Copy-Item -LiteralPath (Join-Path $root 'MANUAL_OPERADOR.md'),(Join-Path $root 'CHECKLIST_EVENTO.md'),(Join-Path $root 'STREAM_DECK_CONFIGURACION.md'),(Join-Path $root 'verificar_instalacion.ps1') -Destination $Destination -Force
New-Item -ItemType Directory -Path (Join-Path $Destination 'assets') -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $root 'assets\stream_deck') -Destination (Join-Path $Destination 'assets\stream_deck') -Recurse -Force

$contents = @'
# Contenido del paquete portable

- `AudioColacionAulaMagna.exe` y carpeta `_internal/` con dependencias, tema institucional, logo y modelo Vosk.
- `config/` para la configuración local.
- `audio/eventos/` con las canciones locales cuando se entregó una configuración de evento.
- `logs/` vacío para la nueva ceremonia.
- `assets/stream_deck/` con iconos PNG.
- `MANUAL_OPERADOR.md`, `CHECKLIST_EVENTO.md` y `STREAM_DECK_CONFIGURACION.md`.
- `verificar_instalacion.ps1` para la laptop destino.

No se mueven ni eliminan los MP3 originales: el paquete contiene solo copias.
'@
Set-Content -LiteralPath (Join-Path $Destination 'CONTENIDO_PAQUETE.md') -Value $contents -Encoding UTF8

$zipPath = "$Destination.zip"
Compress-Archive -Path (Join-Path $Destination '*') -DestinationPath $zipPath -CompressionLevel Optimal
Write-Host "Paquete: $Destination"
Write-Host "ZIP: $zipPath"
