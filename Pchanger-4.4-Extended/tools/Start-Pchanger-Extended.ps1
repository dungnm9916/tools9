param([switch]$VerifyOnly, [switch]$Background)
$ErrorActionPreference = 'Stop'
if ($Background) {
    $BackgroundArguments = '-NoProfile -ExecutionPolicy Bypass -File "' + $PSCommandPath + '"'
    Start-Process -FilePath 'powershell.exe' -ArgumentList $BackgroundArguments -WindowStyle Hidden | Out-Null
    exit 0
}
$RuntimeRoot = Split-Path -Parent $PSScriptRoot
$JavaExe = 'C:\Program Files\BellSoft\LibericaJDK-11-Full\bin\java.exe'
$AppJar = Join-Path $RuntimeRoot 'Pchanger-4.4-Extended.jar'
if (!(Test-Path -LiteralPath $JavaExe -PathType Leaf)) { throw 'Khong tim thay Liberica JDK 11.' }
if (!(Test-Path -LiteralPath $AppJar -PathType Leaf)) { throw 'Khong tim thay Pchanger-4.4-Extended.jar.' }
$LogRoot = Join-Path $RuntimeRoot 'data\extended\logs'
$SessionName = 'launcher-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + [Guid]::NewGuid().ToString('N').Substring(0,8)
$OutLog = Join-Path $LogRoot ($SessionName + '.stdout.log')
$ErrLog = Join-Path $LogRoot ($SessionName + '.stderr.log')
$JvmLog = Join-Path $LogRoot ($SessionName + '.jvm.log')
$Arguments = '"-Dpchanger.root=' + $RuntimeRoot + '" "-Duser.dir=' + $RuntimeRoot + '" -Dfile.encoding=UTF-8 "-XX:ErrorFile=' + $JvmLog + '" -cp "' + $AppJar + ';' + (Join-Path $RuntimeRoot 'data\lib\*') + '" com.example.fxproject.ext.OriginalLauncher'
if ($VerifyOnly) {
    [pscustomobject]@{ Root=$RuntimeRoot; JarSha256=(Get-FileHash -LiteralPath $AppJar -Algorithm SHA256).Hash; LogRoot=$LogRoot; Arguments=$Arguments }
    exit 0
}
New-Item -ItemType Directory -Path $LogRoot -Force | Out-Null
$AppProcess = Start-Process -FilePath $JavaExe -ArgumentList $Arguments -WorkingDirectory $RuntimeRoot -WindowStyle Hidden -RedirectStandardOutput $OutLog -RedirectStandardError $ErrLog -PassThru
[pscustomobject]@{ Started=(Get-Date).ToString('o'); ProcessId=$AppProcess.Id; JarSha256=(Get-FileHash -LiteralPath $AppJar -Algorithm SHA256).Hash; Stdout=$OutLog; Stderr=$ErrLog; JvmError=$JvmLog } | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $LogRoot 'latest-session.json') -Encoding UTF8
# Keep the redirecting host alive so it captures output for the entire app session.
$AppProcess.WaitForExit()
