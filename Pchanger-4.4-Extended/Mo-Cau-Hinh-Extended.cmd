@echo off
setlocal
set "PCHANGER_JAVA=C:\Program Files\BellSoft\LibericaJDK-11-Full\bin\javaw.exe"
if not exist "%PCHANGER_JAVA%" (
 echo Khong tim thay Liberica JDK 11. Sua duong dan PCHANGER_JAVA trong file nay.
 pause
 exit /b 1
)
pushd "%~dp0"
start "Cau hinh Extended" "%PCHANGER_JAVA%" "-Dpchanger.root=%~dp0." "-Duser.dir=%~dp0." -cp "%~dp0Pchanger-4.4-Extended.jar;%~dp0data\lib\*" com.example.fxproject.ext.ExtendedUi
popd
endlocal
