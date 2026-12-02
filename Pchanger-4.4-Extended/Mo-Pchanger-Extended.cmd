@echo off
setlocal
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0tools\Start-Pchanger-Extended.ps1" -Background
if errorlevel 1 pause
endlocal
