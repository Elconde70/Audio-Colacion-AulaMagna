$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

& .\.venv\Scripts\python.exe -m PyInstaller `
  --noconfirm `
  --clean `
  --onedir `
  --name AudioColacionAulaMagna `
  --add-data 'utn_haedo_app_theme;utn_haedo_app_theme' `
  --add-data 'models\vosk-es;models\vosk-es' `
  --collect-all customtkinter `
  --collect-all vosk `
  --hidden-import sounddevice `
  --hidden-import pygame `
  --hidden-import keyboard `
  app.py

Write-Host "Ejecutable: $root\dist\AudioColacionAulaMagna\AudioColacionAulaMagna.exe"
