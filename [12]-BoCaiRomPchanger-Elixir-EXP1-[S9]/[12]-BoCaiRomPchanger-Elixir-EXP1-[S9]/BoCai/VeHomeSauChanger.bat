@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-EXP1.ps1" -Mode Home -BootTimeoutSeconds 120
set "RESULT=%ERRORLEVEL%"
echo.
if not "%RESULT%"=="0" echo STOPPED. Read the error and Logs before continuing.
pause
exit /b %RESULT%
