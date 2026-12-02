param(
    [ValidateSet('Validate', 'Install', 'CleanInstall', 'ResumeInstall', 'CheckResume', 'Logs', 'English', 'Home')]
    [string]$Mode = 'CleanInstall',
    [ValidateRange(10, 1800)]
    [int]$BootTimeoutSeconds = 900
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$BundleRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$Adb = Join-Path $PSScriptRoot 'adb\adb.exe'
$Rom = Join-Path $PSScriptRoot 'RomInstall\Pchanger.zip'
$ExpectedRomHash = '8dc72a383e412d3f94d5eb8f99d6db1f677a15151009b103d052ee178a96d220'
$RemoteRom = '/sdcard/RomInstall/Pchanger.zip'
$LogRoot = Join-Path $PSScriptRoot 'Logs'
[IO.Directory]::CreateDirectory($LogRoot) | Out-Null
$RunId = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
$LogFile = Join-Path $LogRoot "$RunId-$Mode.log"
$Serial = $null
$HostAdbPublicKey = $null
# Keep the old Install entry point, but it now always formats data.
if ($Mode -eq 'Install') { $Mode = 'CleanInstall' }

function Write-Step([string]$Message) {
    Write-Host $Message
    [IO.File]::AppendAllText($LogFile, "$(Get-Date -Format o) $Message`r`n", [Text.Encoding]::UTF8)
}

# Quote according to the Windows argv rules, including paths containing spaces.
function Quote-Argument([string]$Value) {
    if ($Value -notmatch '[\s"]' -and $Value.Length -gt 0) { return $Value }
    $Value = [regex]::Replace($Value, '(\\*)"', '$1$1\"')
    $Value = [regex]::Replace($Value, '(\\+)$', '$1$1')
    return '"' + $Value + '"'
}

function Invoke-Adb([string[]]$Arguments, [int]$TimeoutSeconds = 30, [switch]$AllowFailure) {
    $Start = New-Object Diagnostics.ProcessStartInfo
    $Start.FileName = $Adb
    $Start.Arguments = ($Arguments | ForEach-Object { Quote-Argument $_ }) -join ' '
    $Start.UseShellExecute = $false
    $Start.CreateNoWindow = $true
    $Start.RedirectStandardOutput = $true
    $Start.RedirectStandardError = $true
    $Start.RedirectStandardInput = $true
    $Start.StandardOutputEncoding = [Text.Encoding]::UTF8
    $Start.StandardErrorEncoding = [Text.Encoding]::UTF8
    $Process = New-Object Diagnostics.Process
    $Process.StartInfo = $Start
    try {
        [void]$Process.Start()
        $Process.StandardInput.Close()
        $OutTask = $Process.StandardOutput.ReadToEndAsync()
        $ErrTask = $Process.StandardError.ReadToEndAsync()
        if (-not $Process.WaitForExit($TimeoutSeconds * 1000)) {
            try { $Process.Kill() } catch {}
            $Message = "ADB command timed out after $TimeoutSeconds seconds: $($Start.Arguments)"
            [IO.File]::AppendAllText($LogFile, "$Message`r`n", [Text.Encoding]::UTF8)
            if ($AllowFailure) { return [pscustomobject]@{ Code = 124; Output = ''; Error = $Message } }
            throw $Message
        }
        $Stdout = $OutTask.GetAwaiter().GetResult()
        $Stderr = $ErrTask.GetAwaiter().GetResult()
        $Code = $Process.ExitCode
        [IO.File]::AppendAllText($LogFile, "ADB $($Start.Arguments)`r`n$Stdout$Stderr`r`nexit=$Code`r`n", [Text.Encoding]::UTF8)
        if ($Code -ne 0 -and -not $AllowFailure) { throw "ADB failed ($Code): $Stdout $Stderr" }
        return [pscustomobject]@{ Code = $Code; Output = $Stdout; Error = $Stderr }
    } finally { $Process.Dispose() }
}

function Invoke-Device([string[]]$Arguments, [int]$TimeoutSeconds = 30, [switch]$AllowFailure) {
    if (-not $Serial) { throw 'No device selected.' }
    Invoke-Adb -Arguments (@('-s', $Serial) + $Arguments) -TimeoutSeconds $TimeoutSeconds -AllowFailure:$AllowFailure
}

function Verify-Bundle {
    Write-Step 'Checking every packaged file against SHA256SUMS.json...'
    $Manifest = Get-Content -LiteralPath (Join-Path $BundleRoot 'SHA256SUMS.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($Entry in $Manifest.files) {
        $Path = [IO.Path]::GetFullPath((Join-Path $BundleRoot $Entry.path))
        if (-not $Path.StartsWith($BundleRoot + '\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Manifest path escapes bundle.' }
        if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) { throw "Missing file: $($Entry.path)" }
        if ((Get-Item -LiteralPath $Path).Length -ne $Entry.size) { throw "Wrong file size: $($Entry.path)" }
        if ((Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant() -ne $Entry.sha256) { throw "Checksum mismatch: $($Entry.path)" }
    }
    if ((Get-FileHash -LiteralPath $Rom -Algorithm SHA256).Hash.ToLowerInvariant() -ne $ExpectedRomHash) { throw 'This is not the expected EXP1 ROM.' }
    Write-Step "PASS: $($Manifest.files.Count) files verified; EXP1 ROM SHA-256 matches."
}

function Get-Devices {
    $Result = Invoke-Adb -Arguments @('devices')
    foreach ($Line in ($Result.Output -split '\r?\n')) {
        if ($Line -match '^(\S+)\s+(device|recovery|unauthorized|offline|sideload|bootloader)(?:\s|$)') {
            [pscustomobject]@{ Serial = $Matches[1]; State = $Matches[2] }
        }
    }
}

function Select-OnlyDevice {
    $Devices = @(Get-Devices)
    if ($Devices.Count -ne 1) { throw "Connect exactly ONE S9. ADB reports $($Devices.Count) devices." }
    if ($Devices[0].State -notin @('device', 'recovery')) { throw "ADB state is $($Devices[0].State). Authorize USB debugging or enter normal TWRP mode (not sideload)." }
    $script:Serial = $Devices[0].Serial
    Write-Step "Selected device: $Serial ($($Devices[0].State))"
}

function Assert-Starlte {
    $Names = @()
    foreach ($Key in @('ro.product.device', 'ro.build.product', 'ro.product.vendor.device')) {
        $Value = (Invoke-Device -Arguments @('shell', 'getprop', $Key)).Output.Trim()
        $Names += $Value
        Write-Step "$Key=$Value"
    }
    if ($Names -notcontains 'starlte') { throw 'Device is not identified as S9 Exynos starlte. Stopping.' }
    if (@($Names | Where-Object { $_ -match 'star2lte|starqlte|star2qlte' }).Count -gt 0) { throw 'Conflicting S9+/Snapdragon codename. Stopping.' }
}

function Get-TwrpVersion {
    return (Invoke-Device -Arguments @('shell', 'getprop', 'ro.twrp.version') -AllowFailure).Output.Trim()
}

function Wait-Twrp([string]$PreviousBootId = '') {
    $Deadline = [DateTime]::UtcNow.AddSeconds(180)
    while ([DateTime]::UtcNow -lt $Deadline) {
        $Devices = @(Get-Devices)
        if ($Devices.Count -gt 1) { throw 'More than one device connected. Stopping.' }
        if ($Devices.Count -eq 1 -and $Devices[0].State -in @('device', 'recovery')) {
            if ($PreviousBootId -and $Devices[0].Serial -ne $Serial) { throw 'Recovery device changed after Format Data. Stopping.' }
            $script:Serial = $Devices[0].Serial
            if (Get-TwrpVersion) {
                if (-not $PreviousBootId) { return }
                $BootId = (Invoke-Device -Arguments @('shell', 'cat', '/proc/sys/kernel/random/boot_id') -AllowFailure).Output.Trim()
                if ($BootId -and $BootId -ne $PreviousBootId) { return }
            }
        }
        Start-Sleep -Seconds 2
    }
    throw 'TWRP did not become ready within 180 seconds. Check the phone screen and USB connection.'
}

function Assert-Twrp {
    $Version = Get-TwrpVersion
    if (-not $Version) { throw 'TWRP is required. The phone is not in TWRP; enter recovery before continuing. No flash or format performed.' }
    Assert-Starlte
    Write-Step "TWRP version: $Version"
    [void](Invoke-Device -Arguments @('shell', 'command -v twrp && command -v sha256sum && command -v unzip && command -v chcon'))
}

function Save-RecoveryLog {
    if ($Serial) {
        $Destination = Join-Path $LogRoot "$RunId-recovery.log"
        $Result = Invoke-Device -Arguments @('pull', '/tmp/recovery.log', $Destination) -TimeoutSeconds 30 -AllowFailure
        if ($Result.Code -eq 0) {
            Write-Step "Recovery log: $Destination"
            return $Destination
        }
    }
}


function Assert-RecoveryIdle {
    # Do not submit another recovery command while a ZIP updater is active.
    $Processes = (Invoke-Device -Arguments @('shell', 'ps')).Output
    if ($Processes -match 'twrp install|/tmp/updater|update-binary\.elixir') {
        throw 'TWRP is installing a ZIP. Wait until it finishes before formatting, installing or restarting recovery.'
    }
}

function Set-TwrpEnglish {
    Assert-RecoveryIdle
    [void](Invoke-Device -Arguments @('pull', '/sdcard/TWRP/.twrps', (Join-Path $LogRoot "$RunId-twrps-before-English.bin")) -AllowFailure)
    $BootId = (Invoke-Device -Arguments @('shell', 'cat', '/proc/sys/kernel/random/boot_id')).Output.Trim()
    if (-not $BootId) { throw 'Cannot identify the current recovery boot.' }
    Write-Step 'Setting TWRP language to English and restarting recovery to apply it...'
    $Result = Invoke-Device -Arguments @('shell', 'twrp', 'set', 'tw_language', 'en') -AllowFailure
    Assert-TwrpCommand $Result 'TWRP English language'
    # TWRP saves its preferences before its own reboot command.
    # A disconnect is expected, so verify the next boot instead of its exit code.
    [void](Invoke-Device -Arguments @('reboot', 'recovery') -TimeoutSeconds 30 -AllowFailure)
    $Deadline = [DateTime]::UtcNow.AddSeconds(180)
    while ([DateTime]::UtcNow -lt $Deadline) {
        Start-Sleep -Seconds 2
        $Devices = @(Get-Devices)
        if ($Devices.Count -gt 1) { throw 'More than one device connected. Stopping.' }
        $Current = @($Devices | Where-Object { $_.Serial -eq $Serial -and $_.State -in @('device', 'recovery') })
        if ($Current.Count -eq 1 -and (Get-TwrpVersion)) {
            $NewId = (Invoke-Device -Arguments @('shell', 'cat', '/proc/sys/kernel/random/boot_id') -AllowFailure).Output.Trim()
            if ($NewId -and $NewId -ne $BootId) {
                Assert-Twrp
                Write-Step 'TWRP restarted with English selected.'
                return
            }
        }
    }
    throw 'TWRP did not restart within 180 seconds after selecting English. Inspect the phone.'
}

function Get-HostAdbPublicKey {
    if ($env:ADB_VENDOR_KEYS) {
        throw 'Custom ADB_VENDOR_KEYS is configured. Use the default PC ADB key/server for this clean installer.'
    }
    $KeyPath = Join-Path ([Environment]::GetFolderPath('UserProfile')) '.android\adbkey.pub'
    if (-not (Test-Path -LiteralPath $KeyPath -PathType Leaf)) {
        throw 'PC ADB public key is missing. Run the bundled adb once to create it, then retry before formatting.'
    }
    $Key = (Get-Content -LiteralPath $KeyPath -Raw).Trim()
    if ($Key -notmatch '^[A-Za-z0-9+/]+={0,2}(?: [^\r\n]+)?$') { throw 'Invalid PC ADB public key.' }
    $EncodedKey = ($Key -split ' ', 2)[0]
    if ([Convert]::FromBase64String($EncodedKey).Length -ne 524) { throw 'Unexpected PC ADB public key size.' }
    # The comment is optional; only retain the public key, never the private key.
    return $EncodedKey
}


function Assert-AdbIsolation {
    $Viewer = @(Get-Process -Name 'xViewer' -ErrorAction SilentlyContinue)
    $ViewerAdb = @(Get-Process -Name 'adb' -ErrorAction SilentlyContinue |
        Where-Object { $_.Path -match '[\\/]xViewer[\\/]tools[\\/]adb\.exe$' })
    if ($Viewer.Count -or $ViewerAdb.Count) {
        throw 'Close xViewer completely before installing. Its separate ADB server can capture the S9 USB connection after a recovery reboot. If its ADB server remains after closing the app, stop that server on port 5038. No format or flash performed.'
    }
}

function Save-InstallCheckpoint([string]$Stage, [string]$RecoveryBootId = '') {
    $State = [ordered]@{
        schema = 1; stage = $Stage; serial = $Serial; rom_sha256 = $ExpectedRomHash
        recovery_boot_id = $RecoveryBootId; updated = (Get-Date -Format o)
        source_log = [IO.Path]::GetFileName($LogFile)
    }
    $StatePath = Join-Path $LogRoot 'clean-install-state.json'
    [IO.File]::WriteAllText($StatePath, ($State | ConvertTo-Json), (New-Object Text.UTF8Encoding($false)))
}

function Get-LegacyFormatBootId {
    $Legacy = Get-ChildItem -LiteralPath $LogRoot -Filter '*CleanInstall.log' -File |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (-not $Legacy) { return '' }
    $Text = [IO.File]::ReadAllText($Legacy.FullName)
    $Pattern = '(?s)ADB -s (\S+) shell twrp format data\r?\nFormatting Data using mke2fs\.\.\..*?Done processing script file\r?\n\r?\nexit=0'
    $Match = [regex]::Match($Text, $Pattern)
    if (-not $Match.Success -or $Match.Groups[1].Value -cne $Serial -or
        $Text -notmatch 'PASS: \d+ files verified' -or $Text -match 'Installing EXP1\.') { return '' }
    $BeforeFormat = $Text.Substring(0, $Match.Index)
    $BootPattern = '(?m)^ADB -s ' + [regex]::Escape($Serial) + ' shell cat /proc/sys/kernel/random/boot_id\r?\n([0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12})\r?\n\r?\nexit=0'
    $BootMatches = [regex]::Matches($BeforeFormat, $BootPattern)
    if ($BootMatches.Count) { return $BootMatches[$BootMatches.Count - 1].Groups[1].Value }
    return ''
}

function Assert-ResumeInstall {
    Assert-Twrp
    Assert-RecoveryIdle
    $StatePath = Join-Path $LogRoot 'clean-install-state.json'
    if (-not (Test-Path -LiteralPath $StatePath)) {
        # Import a successful format from the older installer that stopped at cache wipe.
        $Legacy = Get-ChildItem -LiteralPath $LogRoot -Filter '*CleanInstall.log' -File |
            Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if (-not $Legacy) { throw 'No successful Format Data checkpoint. Use the clean installer only if a new format is intended.' }
        $Text = [IO.File]::ReadAllText($Legacy.FullName)
        $Pattern = '(?s)ADB -s (\S+) shell twrp format data\r?\nFormatting Data using mke2fs\.\.\..*?Done processing script file\r?\n\r?\nexit=0'
        $Match = [regex]::Match($Text, $Pattern)
        if (-not $Match.Success -or $Match.Groups[1].Value -cne $Serial -or
            $Text -notmatch 'PASS: \d+ files verified' -or $Text -match 'Installing EXP1\.') {
            throw 'The latest clean-install log does not confirm Format Data for this device before any ROM flash.'
        }
        Save-InstallCheckpoint 'DataFormatted' (Get-LegacyFormatBootId)
        Write-Step "Imported successful Format Data from $($Legacy.Name)."
    }
    $State = Get-Content -LiteralPath $StatePath -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($State.schema -ne 1 -or $State.stage -ne 'DataFormatted' -or
        $State.serial -cne $Serial -or $State.rom_sha256 -cne $ExpectedRomHash) {
        throw 'Resume checkpoint does not match this device/ROM or a flash was already attempted. Inspect Logs; do not format automatically.'
    }
    # Never treat an unmounted or already-booted /data as the freshly formatted state.
    $FreshData = 'awk ''$2 == "/data" {found=1} END {exit !found}'' /proc/mounts && test -d /data/media/0 && test ! -d /data/system && test ! -d /data/app && test ! -d /data/user'
    $Result = Invoke-Device -Arguments @('shell', $FreshData) -AllowFailure
    if ($Result.Code -ne 0) { throw 'Data is not mounted/fresh anymore. Resume will not flash or format; inspect the phone.' }
    if (-not $State.recovery_boot_id) {
        $LegacyBootId = Get-LegacyFormatBootId
        if ($LegacyBootId) {
            Save-InstallCheckpoint 'DataFormatted' $LegacyBootId
            $State.recovery_boot_id = $LegacyBootId
            Write-Step 'Recovered the pre-format recovery boot ID from the successful clean-install log.'
        }
    }
    $script:ResumeRecoveryBootId = [string]$State.recovery_boot_id
    Write-Step 'PASS: same S9/ROM, confirmed Format Data checkpoint, fresh mounted data. Resume will NOT format again.'
}

function Set-HostAdbAuthorization {
    if (-not $HostAdbPublicKey) { throw 'PC ADB public key was not checked before Format Data.' }
    Write-Step 'Authorizing this PC for ADB on the freshly formatted Android data partition...'
    # /data remains mounted because the ROM ZIP is installed from /sdcard.
    # Check the mount directly; do not send another TWRP CLI request after install.
    $Mounted = 'awk ''$2 == "/data" {found=1} END {exit !found}'' /proc/mounts && test -d /data/media/0'
    [void](Invoke-Device -Arguments @('shell', $Mounted))
    $KeyFile = Join-Path $LogRoot "$RunId-adbkey.pub"
    try {
        [IO.File]::WriteAllText($KeyFile, $HostAdbPublicKey + "`n", (New-Object Text.UTF8Encoding($false)))
        [void](Invoke-Device -Arguments @('push', $KeyFile, '/tmp/pchanger-host-adbkey.pub'))
        # Android 12 labels /data/misc/adb and its files adb_keys_file.
        $Command = 'mkdir -p /data/misc/adb && chown 1000:9998 /data/misc && chmod 1771 /data/misc && chown 1000:2000 /data/misc/adb && chmod 2750 /data/misc/adb && cat /tmp/pchanger-host-adbkey.pub > /data/misc/adb/adb_keys && chown 1000:2000 /data/misc/adb/adb_keys && chmod 640 /data/misc/adb/adb_keys && chcon -v u:object_r:system_data_file:s0 /data/misc && chcon -v u:object_r:adb_keys_file:s0 /data/misc/adb /data/misc/adb/adb_keys && sync'
        [void](Invoke-Device -Arguments @('shell', $Command))
        $StoredKey = (Invoke-Device -Arguments @('shell', 'cat', '/data/misc/adb/adb_keys')).Output.Trim()
        if ($StoredKey -cne $HostAdbPublicKey) { throw 'PC ADB authorization did not persist.' }
        $Labels = (Invoke-Device -Arguments @('shell', 'ls -Zd /data/misc /data/misc/adb /data/misc/adb/adb_keys')).Output
        if ([regex]::Matches($Labels, 'u:object_r:adb_keys_file:s0').Count -ne 2 -or $Labels -notmatch 'u:object_r:system_data_file:s0') {
            throw 'ADB authorization SELinux labels could not be confirmed.'
        }
    } finally {
        if (Test-Path -LiteralPath $KeyFile) { Remove-Item -LiteralPath $KeyFile -Force }
    }
}

function Restore-AndroidSetup {
    $Revision = (Invoke-Device -Arguments @('shell', 'getprop', 'ro.pchanger.port.revision')).Output.Trim()
    if ($Revision -ne 'R4') { throw 'Home repair requires the installed Pchanger Elixir EXP1 R4 port.' }
    $UserId = (Invoke-Device -Arguments @('shell', 'am get-current-user')).Output.Trim()
    if ($UserId -ne '0') { throw 'Home repair supports the primary Android user 0 only.' }
    $BeforeGlobal = (Invoke-Device -Arguments @('shell', 'settings get global device_provisioned')).Output.Trim()
    $BeforeSecure = (Invoke-Device -Arguments @('shell', 'settings --user 0 get secure user_setup_complete')).Output.Trim()
    $BeforeDisabled = (Invoke-Device -Arguments @('shell', 'pm list packages -d --user 0')).Output
    Write-Step "Setup state before repair: device_provisioned=$BeforeGlobal; user_setup_complete=$BeforeSecure"
    [IO.File]::WriteAllText((Join-Path $LogRoot "$RunId-setup-before.txt"), "device_provisioned=$BeforeGlobal`r`nuser_setup_complete=$BeforeSecure`r`n$BeforeDisabled", [Text.Encoding]::UTF8)
    Write-Step 'Restoring completed setup and disabling Google Setup Wizard for user 0...'
    [void](Invoke-Device -Arguments @('shell', 'settings put global device_provisioned 1'))
    [void](Invoke-Device -Arguments @('shell', 'settings --user 0 put secure user_setup_complete 1'))
    foreach ($WizardPackage in @('com.google.android.setupwizard', 'com.google.android.pixel.setupwizard', 'com.android.provision')) {
        $Wizard = Invoke-Device -Arguments @('shell', "pm path $WizardPackage") -AllowFailure
        if ($Wizard.Output -notmatch '(?m)^package:') { continue }
        [void](Invoke-Device -Arguments @('shell', "pm disable-user --user 0 $WizardPackage"))
        $Disabled = (Invoke-Device -Arguments @('shell', 'pm list packages -d --user 0')).Output
        if ($Disabled -notmatch ('(?m)^package:' + [regex]::Escape($WizardPackage) + '\s*$')) {
            throw "Setup package $WizardPackage was not disabled. Inspect the repair log."
        }
        [void](Invoke-Device -Arguments @('shell', "am force-stop --user 0 $WizardPackage") -AllowFailure)
    }
    $Global = (Invoke-Device -Arguments @('shell', 'settings get global device_provisioned')).Output.Trim()
    $Secure = (Invoke-Device -Arguments @('shell', 'settings --user 0 get secure user_setup_complete')).Output.Trim()
    if ($Global -ne '1' -or $Secure -ne '1') { throw 'Android setup flags did not persist. Inspect the repair log.' }
}

function Wait-AndroidHome {
    Write-Step "Waiting up to $BootTimeoutSeconds seconds for Android to finish booting..."
    $Deadline = [DateTime]::UtcNow.AddSeconds($BootTimeoutSeconds)
    $NextNotice = [DateTime]::UtcNow.AddSeconds(30)
    $PreparedBootId = ''
    $StableHomeCount = 0
    while ([DateTime]::UtcNow -lt $Deadline) {
        $HomeVisible = $false
        $Devices = @(Get-Devices)
        if ($Devices.Count -gt 1) { throw 'More than one device connected. Stopping.' }
        $Current = @($Devices | Where-Object { $_.Serial -eq $Serial })
        if ($Current.Count -eq 1 -and $Current[0].State -eq 'device') {
            $Boot = Invoke-Device -Arguments @('shell', 'getprop', 'sys.boot_completed') -TimeoutSeconds 10 -AllowFailure
            $Animation = Invoke-Device -Arguments @('shell', 'getprop', 'init.svc.bootanim') -TimeoutSeconds 10 -AllowFailure
            if ($Boot.Code -eq 0 -and $Boot.Output.Trim() -eq '1' -and $Animation.Code -eq 0 -and $Animation.Output.Trim() -eq 'stopped') {
                $BootIdResult = Invoke-Device -Arguments @('shell', 'cat', '/proc/sys/kernel/random/boot_id') -AllowFailure
                $BootId = $BootIdResult.Output.Trim()
                if ($BootIdResult.Code -eq 0 -and $BootId -and $BootId -ne $PreparedBootId) {
                    Restore-AndroidSetup
                    $PreparedBootId = $BootId
                    $StableHomeCount = 0
                }
                $HomeResult = Invoke-Device -Arguments @('shell', 'cmd package resolve-activity --brief --user 0 -a android.intent.action.MAIN -c android.intent.category.HOME') -AllowFailure
                $Component = @($HomeResult.Output -split '\r?\n' | Where-Object { $_ -match '^[A-Za-z0-9_.]+/[A-Za-z0-9_.$]+$' } | Select-Object -Last 1)
                if ($HomeResult.Code -eq 0 -and $Component.Count -eq 1 -and $BootId -and $PreparedBootId -eq $BootId) {
                    $Package = ($Component[0] -split '/')[0]
                    if ($Component[0] -match '(?i)setupwizard|provision|FallbackHome|ResolverActivity') {
                        Write-Step 'Waiting for the real Launcher to become available...'
                    } else {
                        [void](Invoke-Device -Arguments @('shell', 'input keyevent KEYCODE_WAKEUP') -AllowFailure)
                        [void](Invoke-Device -Arguments @('shell', 'wm dismiss-keyguard') -AllowFailure)
                        $StartHome = Invoke-Device -Arguments @('shell', "am start -W --user 0 -n $($Component[0]) -a android.intent.action.MAIN -c android.intent.category.HOME") -AllowFailure
                        $Focus = Invoke-Device -Arguments @('shell', 'dumpsys window') -AllowFailure
                        $FocusLines = @($Focus.Output -split '\r?\n' | Where-Object { $_ -match 'mCurrentFocus=' })
                        $Resumed = Invoke-Device -Arguments @('shell', 'dumpsys activity activities') -AllowFailure
                        $ResumedLines = @($Resumed.Output -split '\r?\n' | Where-Object { $_ -match 'mResumedActivity:|topResumedActivity=' })
                        $FocusPattern = '(?<![A-Za-z0-9_.])' + [regex]::Escape($Package) + '/'
                        $HomeVisible = $StartHome.Code -eq 0 -and ($StartHome.Output + $StartHome.Error) -notmatch '(?im)^Error:' -and $Focus.Code -eq 0 -and ($FocusLines -join "`n") -match $FocusPattern -and $Resumed.Code -eq 0 -and ($ResumedLines -join "`n") -match $FocusPattern
                    }
                }
            }
        }
        if ($HomeVisible) {
            $StableHomeCount++
            if ($StableHomeCount -ge 3) {
                Write-Step "PASS: Android boot completed; setup completed; Home is visible and stable ($Package)."
                return
            }
        } else { $StableHomeCount = 0 }
        if ([DateTime]::UtcNow -ge $NextNotice) {
            Write-Step 'Still waiting for Android/Home. If USB authorization appears, approve it on the phone.'
            $NextNotice = [DateTime]::UtcNow.AddSeconds(30)
        }
        Start-Sleep -Seconds 3
    }
    try {
        $BootLog = Invoke-Device -Arguments @('logcat', '-b', 'all', '-d', '-t', '3000') -TimeoutSeconds 15 -AllowFailure
        [IO.File]::WriteAllText((Join-Path $LogRoot "$RunId-boot-logcat.txt"), $BootLog.Output + $BootLog.Error, [Text.Encoding]::UTF8)
    } catch { Write-Step 'Could not collect the Android boot log.' }
    throw 'FAILED: Android/Home was not confirmed before the timeout. Inspect the phone and Logs. Do not repeat Format Data automatically.'
}

function Assert-TwrpCommand($Result, [string]$Name) {
    if ($Result.Code -ne 0 -or ($Result.Output + $Result.Error) -match '(?im)\b(error|failed|failure)\b') {
        throw "$Name reported an error. Leave the phone in TWRP and inspect Logs."
    }
}

try {
    Write-Step 'Elixir 2.0 + Pchanger EXP1 R4 Extended / Galaxy S9 Exynos starlte'
    Write-Step ('Mode: ' + $Mode + '. CleanInstall formats data; ResumeInstall requires a successful format checkpoint.')
    if ($Mode -eq 'Logs') {
        Select-OnlyDevice
        Assert-Twrp
        [void](Save-RecoveryLog)
        Write-Step "Done. Logs are in $LogRoot"
        exit 0
    }
    Verify-Bundle
    if ($Mode -eq 'Validate') { exit 0 }
    if ($Mode -in @('CleanInstall', 'ResumeInstall', 'English')) { Assert-AdbIsolation }
    Select-OnlyDevice
    if ($Mode -eq 'Home') {
        if (Get-TwrpVersion) { throw 'Home repair requires Android. Boot Android before running this command.' }
        Wait-AndroidHome
        Write-Step 'Done. Home verified; the repair log records the setup state.'
        exit 0
    }
    if ($Mode -eq 'English') {
        Assert-Twrp
        Set-TwrpEnglish
        [void](Save-RecoveryLog)
        Write-Step 'Done. Android ROM default is English (en-US); TWRP is configured for English.'
        exit 0
    }
    if (Get-TwrpVersion) {
        Assert-Twrp
    } else {
        Write-Step 'Android identity can be changed by Pchanger. Exact starlte verification will run in TWRP before ANY format or ROM write.'
        foreach ($Key in @('ro.product.device', 'ro.build.product', 'ro.product.vendor.device')) {
            $Value = (Invoke-Device -Arguments @('shell', 'getprop', $Key)).Output.Trim()
            Write-Step "Android reports $Key=$Value (informational only)"
        }
    }
    if ($Mode -eq 'CheckResume') { Assert-ResumeInstall; exit 0 }
    Write-Step 'Back up the current ROM and data in TWRP before proceeding.'
    $HostAdbPublicKey = Get-HostAdbPublicKey
    if ((Read-Host 'Type CAI-EXP1 to install the experimental ROM') -cne 'CAI-EXP1') { throw 'Cancelled. No flash performed.' }
    if ($Mode -eq 'ResumeInstall') {
        Assert-ResumeInstall
        $FormatBootId = (Invoke-Device -Arguments @('shell', 'cat', '/proc/sys/kernel/random/boot_id')).Output.Trim()
        if (-not $FormatBootId) { throw 'Cannot identify recovery before resuming.' }
        $NeedsRecoveryRestart = $script:ResumeRecoveryBootId -notmatch '^[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$' -or $script:ResumeRecoveryBootId -eq $FormatBootId
        Write-Step 'Resuming the formatted S9; skipping Format Data.'
    } else {
        Write-Step 'CLEAN INSTALL WILL ERASE /data, including apps and internal storage.'
        if ((Read-Host 'Type FORMAT-DATA to confirm data deletion') -cne 'FORMAT-DATA') { throw 'Cancelled. No flash or format performed.' }
        if (-not (Get-TwrpVersion)) {
            Write-Step 'Rebooting to recovery...'
            [void](Invoke-Device -Arguments @('reboot', 'recovery'))
            Wait-Twrp
        }
        Assert-Twrp
        Assert-RecoveryIdle
        $FormatBootId = (Invoke-Device -Arguments @('shell', 'cat', '/proc/sys/kernel/random/boot_id')).Output.Trim()
        if (-not $FormatBootId) { throw 'Cannot identify recovery before Format Data.' }
        Write-Step 'Formatting data using TWRP...'
        $Result = Invoke-Device -Arguments @('shell', 'twrp', 'format', 'data') -TimeoutSeconds 300 -AllowFailure
        Assert-TwrpCommand $Result 'Format Data'
        Save-InstallCheckpoint 'DataFormatted' $FormatBootId
        $NeedsRecoveryRestart = $true
    }
    # Format Data has already removed /data/dalvik-cache. Avoid another TWRP CLI
    # operation in this recovery session; wipe cache was never accepted on this S9.
    [void](Save-RecoveryLog)
    if ($NeedsRecoveryRestart) {
        Write-Step 'Restarting recovery after Format Data; no separate cache wipe.'
        [void](Invoke-Device -Arguments @('reboot', 'recovery') -AllowFailure)
        Wait-Twrp -PreviousBootId $FormatBootId
    } else {
        Write-Step 'Recovery has already restarted since Format Data; skipping another reboot.'
    }
    Assert-Twrp
    # Keep the existing TWRP language during installation.
    # Changing it requires an unnecessary second reboot and can lose USB/ADB.
    # Use the same internal-storage layout as the original S9 installer.
    # Refuse encrypted/unavailable media instead of accidentally filling recovery RAM.
    $Media = Invoke-Device -Arguments @('shell', 'test -d /data/media/0 && mkdir -p /sdcard/RomInstall && test -w /sdcard/RomInstall') -AllowFailure
    if ($Media.Code -ne 0) { throw 'Internal storage is encrypted, unmounted or unavailable. Unlock/mount it in TWRP, or install the ZIP from microSD/USB OTG manually.' }
    $Space = (Invoke-Device -Arguments @('shell', 'df -Pk /sdcard/RomInstall')).Output
    $Line = @($Space.Trim() -split '\r?\n')[-1].Trim() -split '\s+'
    $FreeKiB = 0L
    if ($Line.Count -lt 5 -or -not [long]::TryParse($Line[3], [ref]$FreeKiB)) { throw 'Cannot determine internal-storage free space.' }
    $NeededKiB = [long][Math]::Ceiling((Get-Item -LiteralPath $Rom).Length / 1024.0) + 65536
    if ($FreeKiB -lt $NeededKiB) { throw "Not enough internal storage: need $NeededKiB KiB, available $FreeKiB KiB. Use TWRP Install from a microSD/USB OTG instead." }
    Write-Step 'Pushing EXP1 to /sdcard/RomInstall/Pchanger.zip...'
    [void](Invoke-Device -Arguments @('push', $Rom, $RemoteRom) -TimeoutSeconds 600)
    $RemoteHash = (Invoke-Device -Arguments @('shell', 'sha256sum', $RemoteRom) -TimeoutSeconds 120).Output.Trim()
    if ($RemoteHash -notmatch ('^' + $ExpectedRomHash + '\s')) { throw 'Phone-side ZIP checksum mismatch; installation stopped.' }
    $PreviousLog = (Invoke-Device -Arguments @('shell', 'cat', '/tmp/recovery.log') -AllowFailure).Output
    $Marker = 'EXP1 Extended installed\. First boot recompiles ART\.'
    $PreviousSuccessCount = [regex]::Matches($PreviousLog, $Marker).Count
    Write-Step 'Installing EXP1. Keep USB connected and monitor the TWRP screen...'
    Save-InstallCheckpoint 'FlashStarted'
    $Result = Invoke-Device -Arguments @('shell', 'twrp', 'install', $RemoteRom) -TimeoutSeconds 1200 -AllowFailure
    Write-Step ($Result.Output + $Result.Error)
    Assert-TwrpCommand $Result 'ROM installation'
    $RecoveryLog = Save-RecoveryLog
    if (-not $RecoveryLog -or [regex]::Matches([IO.File]::ReadAllText($RecoveryLog), $Marker).Count -le $PreviousSuccessCount) {
        throw 'The recovery log has no NEW EXP1 completion marker. Installation is unconfirmed; leave the phone in TWRP and inspect the log.'
    }
    Save-InstallCheckpoint 'RomInstalled'
    Write-Step 'EXP1 completion marker confirmed in recovery.log.'
    Set-HostAdbAuthorization
    Write-Step 'ROM flash verified. Rebooting automatically to Android...'
    # A USB disconnect during reboot is normal; Wait-AndroidHome verifies the result.
    [void](Invoke-Device -Arguments @('reboot') -AllowFailure)
    Wait-AndroidHome
    Save-InstallCheckpoint 'Complete'
    Write-Step 'SUCCESS: Clean install completed and stable Android Home verified. Ready for Pchanger 4.4 Extended.'
    exit 0
} catch {
    Write-Step "STOP: $($_.Exception.Message)"
    if ($Serial) {
        try { if (Get-TwrpVersion) { [void](Save-RecoveryLog) } }
        catch { Write-Step 'Could not collect recovery.log.' }
    }
    Write-Step "Details: $LogFile"
    exit 1
}
