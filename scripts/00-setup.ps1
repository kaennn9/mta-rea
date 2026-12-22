# 00-setup.ps1 — build the analysis target: GTA:SA install + MTA:SA 1.6 install.
# Idempotent. Writes to $Root\target and logs to $Root\logs\setup.log.
param(
    [string]$Root = "C:\Users\Administrator\Desktop\855\mta-rea",
    [string]$Zip  = "C:\Users\Administrator\Desktop\mta-\GTA-San-Andreas.zip",
    [string]$MtaSetup = "C:\Users\Administrator\Desktop\mta-\mtasa-1.6.exe"
)

$ErrorActionPreference = 'Stop'
$log = Join-Path $Root 'logs\setup.log'
New-Item -ItemType Directory -Force -Path (Split-Path $log), (Join-Path $Root 'target'), (Join-Path $Root 'artifacts'), (Join-Path $Root 'trace'), (Join-Path $Root 'ghidra') | Out-Null

function Say([string]$m) {
    $line = "[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $m
    Write-Output $line
    Add-Content -Path $log -Value $line
}

# ---- 1. GTA:SA ------------------------------------------------------------
$gtaDir = Join-Path $Root 'target\GTA_San_Andreas'
$gtaExe = Join-Path $gtaDir 'GTA San Andreas\gta_sa.exe'
if (Test-Path $gtaExe) {
    Say "GTA:SA already extracted -> $gtaDir"
} else {
    Say "extracting $Zip -> $gtaDir"
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [System.IO.Compression.ZipFile]::ExtractToDirectory($Zip, $gtaDir)
    Say "GTA:SA extracted. gta_sa.exe present: $(Test-Path $gtaExe)"
}

# ---- 2. MTA:SA ------------------------------------------------------------
$mtaDir = Join-Path $Root 'target\MTA'
$mtaExe = Join-Path $mtaDir 'mta.exe'
if (Test-Path $mtaExe) {
    Say "MTA already installed -> $mtaDir"
} else {
    Say "installing $MtaSetup /S /D=$mtaDir"
    $p = Start-Process -FilePath $MtaSetup -ArgumentList "/S", "/D=$mtaDir" -Wait -PassThru
    Say "installer exit code: $($p.ExitCode)"
    # NSIS silently ignores /D if the path has no space issues; verify and report
    Say "mta.exe present: $(Test-Path $mtaExe)"
}

Say "setup complete"
