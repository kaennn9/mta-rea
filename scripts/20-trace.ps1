# 20-trace.ps1 — dynamic observation of one target launch.
#
# Recording engine: WPR (Windows Performance Recorder) with the custom
# profile mta-trace.wprp (Kernel ProcessThread, Loader, FileIO, Registry,
# NetworkTrace, Handle).  Around it, a poller snapshots the live process
# tree, per-process module list and TCP table so nothing depends on ETW alone.
#
# Usage:
#   .\20-trace.ps1 -Exe <path> [-ArgList "<args>"] [-Seconds 90] [-Tag launch01]
param(
    [string]$Root    = "C:\Users\Administrator\Desktop\855\mta-rea",
    [Parameter(Mandatory = $true)][string]$Exe,
    [string]$ArgList = "",
    [string]$WorkDir = "",
    [int]$Seconds    = 90,
    [string]$Tag     = "launch01",
    [string]$Profile = "C:\Users\Administrator\Desktop\855\mta-rea\scripts\mta-trace.wprp!MTA-Full"
)

$ErrorActionPreference = 'Continue'
$trace = Join-Path $Root "trace\$Tag"
New-Item -ItemType Directory -Force -Path $trace, (Join-Path $trace "snapshots") | Out-Null
$etl = Join-Path $trace "etw.etl"
$log = Join-Path $trace "trace.log"

function Say([string]$m) {
    $line = "[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss.fff'), $m
    Write-Output $line
    Add-Content -Path $log -Value $line
}

Say "target: $Exe $ArgList"
Say "trace:  $trace"

# kill a session left over from a crashed run
& wpr -cancel 2>$null | Out-Null
Start-Sleep -Milliseconds 500

Say "starting WPR: $Profile"
$wprOut = & wpr -start $Profile -filemode 2>&1
if ($LASTEXITCODE -ne 0) {
    Say "WPR start failed: $($wprOut -join ' ')"
    exit 3
}
Say "WPR started"

Start-Sleep -Milliseconds 700

# ---- launch ----------------------------------------------------------------
$psi = @{ FilePath = $Exe }
if ($ArgList -ne "") { $psi.ArgumentList = $ArgList }
if ($WorkDir -ne "") { $psi.WorkingDirectory = $WorkDir }
$proc = Start-Process @psi -PassThru
Say "launched pid $($proc.Id) $([IO.Path]::GetFileName($Exe))"

# ---- snapshots -------------------------------------------------------------
$snapDir = Join-Path $trace "snapshots"
$seen = New-Object 'System.Collections.Generic.HashSet[int]'
$modSeen = New-Object 'System.Collections.Generic.HashSet[string]'
$deadline = (Get-Date).AddSeconds($Seconds)
$tick = 0
# names worth snapshotting: anything launched from the target tree or MTA/GTA named
$nameRe = 'mta|gta|Multi|CEF|launcher|updater|core|installer|wow64'

while ((Get-Date) -lt $deadline) {
    $tick++
    $now = Get-Date -Format 'o'

    $procs = Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -match $nameRe -or $_.ExecutablePath -match 'mta-rea\\target' }
    foreach ($p in $procs) {
        $id = [int]$p.ProcessId
        if ($seen.Add($id)) {
            [pscustomobject]@{
                t = $now; pid = $id; ppid = $p.ParentProcessId; name = $p.Name
                exe = $p.ExecutablePath; cmd = $p.CommandLine; start = "$($p.CreationDate)"
            } | ConvertTo-Json -Compress | Add-Content (Join-Path $snapDir "processes.jsonl")
            Say "  proc+ $id $($p.Name) <- ppid $($p.ParentProcessId)"
        }
        try {
            $gm = Get-Process -Id $id -Module -ErrorAction Stop
            foreach ($m in $gm.Modules) {
                if ($modSeen.Add("$id|$($m.ModuleName)")) {
                    [pscustomobject]@{
                        t = $now; pid = $id; module = $m.ModuleName; path = $m.FileName
                        base = ("0x{0:X}" -f $m.BaseAddress); size = $m.ModuleMemorySize
                    } | ConvertTo-Json -Compress | Add-Content (Join-Path $snapDir "modules.jsonl")
                }
            }
        } catch { }
    }

    if ($tick % 4 -eq 0 -and $seen.Count -gt 0) {
        try {
            Get-NetTCPConnection -ErrorAction SilentlyContinue |
                Where-Object { $seen.Contains([int]$_.OwningProcess) } |
                ForEach-Object {
                    [pscustomobject]@{
                        t = $now; pid = $_.OwningProcess; local = "$($_.LocalAddress):$($_.LocalPort)"
                        remote = "$($_.RemoteAddress):$($_.RemotePort)"; state = "$($_.State)"
                    } | ConvertTo-Json -Compress
                } | Add-Content (Join-Path $snapDir "tcp.jsonl")
        } catch { }
    }
    Start-Sleep -Milliseconds 250
}

# ---- stop ------------------------------------------------------------------
Say "stopping WPR"
$stopOut = & wpr -stop $etl 2>&1
Say "wpr stop: $($stopOut -join ' | ')"
Start-Sleep -Seconds 1

if (Test-Path $etl) {
    Say "etl: $((Get-Item $etl).Length) bytes"
    Say "converting ETL -> XML (streamed parse later)"
    & tracerpt $etl -o (Join-Path $trace "etw.xml") -of XML -y 2>&1 | Out-Null
    if (Test-Path (Join-Path $trace "etw.xml")) {
        Say "xml: $((Get-Item (Join-Path $trace 'etw.xml')).Length) bytes"
    }
}

# leave a census of anything still running
Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Name -match $nameRe } | ForEach-Object {
    [pscustomobject]@{ t = (Get-Date -Format 'o'); pid = $_.Id; name = $_.ProcessName; path = $_.Path } |
        ConvertTo-Json -Compress
} | Add-Content (Join-Path $snapDir "still_running.jsonl")

Say "trace complete"
