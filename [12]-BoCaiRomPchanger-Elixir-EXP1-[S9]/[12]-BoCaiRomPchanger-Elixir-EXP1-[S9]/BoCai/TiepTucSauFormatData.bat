@echo off
setlocal
cd /d "%~dp0"
echo Tiep tuc lan cai da Format Data thanh cong. Khong Format Data lan nua.
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-EXP1.ps1" -Mode ResumeInstall
set "RESULT=%ERRORLEVEL%"
echo.
if not "%RESULT%"=="0" echo STOPPED. Read the error and Logs before continuing.
pause
exit /b %RESULT%
