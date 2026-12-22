# 50-decompile-all.ps1 — decompile every MTA-owned module with REA + Ghidra.
#
# One output directory per module under ghidra\<name>\. Each run writes
# decompile-index.json + functions\*.c (see rea decompile-all). Already-done
# modules (index present) are skipped, so this script is resumable.
param(
    [string]$Root = "C:\Users\Administrator\Desktop\855\mta-rea",
    [string]$Rea  = "C:\Users\Administrator\Desktop\rea\scripts\rea.mjs",
    [string[]]$Only = @()
)

$ErrorActionPreference = 'Continue'
$log = Join-Path $Root "logs\decompile.log"
New-Item -ItemType Directory -Force -Path (Split-Path $log) | Out-Null

# module path (relative to target\MTA) -> output name
$modules = [ordered]@{
    'Multi Theft Auto.exe'                    = 'launcher'
    'MTA\mtasa.dll'                           = 'mtasa'
    'MTA\game_sa.dll'                         = 'game_sa'
    'MTA\multiplayer_sa.dll'                  = 'multiplayer_sa'
    'MTA\xmll.dll'                            = 'xmll'
    'MTA\libwow64.dll'                        = 'libwow64'
    'MTA\wow64_helper.exe'                    = 'wow64_helper'
    'MTA\core.dll'                            = 'core'
    'MTA\cgui.dll'                            = 'cgui'
    'MTA\cefweb.dll'                          = 'cefweb'
    'MTA\CEF\CEFLauncher.exe'                 = 'ceflauncher'
    'MTA\CEF\CEFLauncher_DLL.dll'             = 'ceflauncher_dll'
    'mods\deathmatch\client.dll'              = 'client'
    'MTA\loader.dll'                          = 'loader'
    'MTA\netc.dll'                            = 'netc'
    'server\core.dll'                         = 'server_core'
    'server\net.dll'                          = 'server_net'
    'server\MTA Server.exe'                   = 'server_main'
    'server\mods\deathmatch\deathmatch.dll'   = 'server_deathmatch'
}

function Say([string]$m) {
    $line = "[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $m
    Write-Output $line
    Add-Content -Path $log -Value $line
}

foreach ($rel in $modules.Keys) {
    $name = $modules[$rel]
    if ($Only.Count -gt 0 -and ($Only -notcontains $name)) { continue }
    $src = Join-Path $Root "target\MTA\$rel"
    $out = Join-Path $Root "ghidra\$name"
    if (-not (Test-Path $src)) { Say "SKIP $name (missing $rel)"; continue }
    if (Test-Path (Join-Path $out "decompile-index.json")) { Say "SKIP $name (done)"; continue }

    Say "START $name <- $rel ($([math]::Round((Get-Item $src).Length/1KB)) KB)"
    $t = Get-Date
    # 120 s per-function decompiler ceiling so one pathological function cannot stall the batch
    $env:REA_GHIDRA_DECOMPILE_TIMEOUT_SECONDS = '120'
    $resume = @()
    if (Test-Path (Join-Path $out "decompile-journal.jsonl")) { $resume = @('--resume') }
    Push-Location (Split-Path $Rea)
    & node $Rea decompile-all $src --provider ghidra --output $out --format json @resume 2>&1 |
        Set-Content -Path (Join-Path $Root "logs\decompile-$name.json") -Encoding UTF8
    $code = $LASTEXITCODE
    Pop-Location
    $secs = [math]::Round(((Get-Date) - $t).TotalSeconds)
    $count = (Get-ChildItem $out -Recurse -File -ErrorAction SilentlyContinue).Count
    Say "DONE  $name rc=$code ${secs}s files=$count"
}

Say "batch complete"
