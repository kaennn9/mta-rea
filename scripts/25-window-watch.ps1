# 25-window-watch.ps1 — launch MTA and log every visible window the launcher/game creates.
# Optionally clicks the first button on any #32770 dialog (pass -ClickDialogs).
param(
    [string]$Exe = "C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe",
    [string]$WorkDir = "C:\Program Files (x86)\MTA San Andreas 1.6",
    [int]$Seconds = 35,
    [switch]$ClickDialogs,
    [string]$Out = "C:\Users\Administrator\Desktop\855\mta-rea\trace\window_watch.jsonl"
)

Add-Type @"
using System;using System.Text;using System.Runtime.InteropServices;
public class WinWatch {
 [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc cb, IntPtr l);
 public delegate bool EnumWindowsProc(IntPtr h, IntPtr l);
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowTextW(IntPtr h, StringBuilder s, int n);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassNameW(IntPtr h, StringBuilder s, int n);
 [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr h, EnumWindowsProc cb, IntPtr l);
 [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
 [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
 [DllImport("user32.dll")] public static extern IntPtr SendMessageW(IntPtr h, uint msg, IntPtr w, IntPtr l);
 [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint msg, IntPtr w, IntPtr l);
 [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
}
"@

$names = 'Multi Theft Auto.exe|gta_sa.exe|wow64_helper.exe|CEFLauncher|CEF|crash'
$p = Start-Process -FilePath $Exe -WorkingDirectory $WorkDir -PassThru
$t0 = Get-Date
$seen = @{}
$end = (Get-Date).AddSeconds($Seconds)
while ((Get-Date) -lt $end) {
    $pids = @(Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Name -match $names -or ($_.Modules | Where-Object { $_.FileName -match 'MTA San Andreas|mta-rea' }) }).ForEach({ $_.Id })
    if ($pids -notcontains $p.Id) { $pids += $p.Id }
    $now = (Get-Date).ToString('HH:mm:ss.fff')
    $cb = [WinWatch+EnumWindowsProc]{
        param($h, $l)
        $wp = 0
        [void][WinWatch]::GetWindowThreadProcessId($h, [ref]$wp)
        if ($pids -contains [int]$wp) {
            $vis = [WinWatch]::IsWindowVisible($h)
            $txt = New-Object System.Text.StringBuilder 512
            [void][WinWatch]::GetWindowTextW($h, $txt, 512)
            $cn = New-Object System.Text.StringBuilder 128
            [void][WinWatch]::GetClassNameW($h, $cn, 128)
            $r = New-Object WinWatch+RECT
            [void][WinWatch]::GetWindowRect($h, [ref]$r)
            $title = $txt.ToString(); $cls = $cn.ToString()
            if ($vis -or $title -ne '') {
                $key = "$wp|$cls|$title"
                if (-not $seen.ContainsKey($key)) {
                    $seen[$key] = $now
                    $proc = (Get-Process -Id ([int]$wp) -ErrorAction SilentlyContinue).Name
                    [pscustomobject]@{ t = $now; pid = [int]$wp; proc = $proc; cls = $cls; title = $title; visible = $vis; rect = "$($r.L),$($r.T),$($r.R),$($r.B)" } |
                        ConvertTo-Json -Compress | Add-Content $Out
                }
            }
            if ($script:ClickDialogs -and $cls -eq '#32770' -and $vis) {
                $script:ClickDialogsFired = $true
                [void][WinWatch]::EnumChildWindows($h, [WinWatch+EnumWindowsProc]{
                    param($c, $l2)
                    $cc = New-Object System.Text.StringBuilder 64
                    [void][WinWatch]::GetClassNameW($c, $cc, 64)
                    if ($cc.ToString() -eq 'Button') {
                        $bt = New-Object System.Text.StringBuilder 128
                        [void][WinWatch]::GetWindowTextW($c, $bt, 128)
                        [pscustomobject]@{ t = (Get-Date).ToString('HH:mm:ss.fff'); pid = [int]$wp; click = $bt.ToString() } |
                            ConvertTo-Json -Compress | Add-Content $Out
                        [void][WinWatch]::PostMessage($c, 0x00F5, [IntPtr]::Zero, [IntPtr]::Zero)
                    }
                    return $true
                }, [IntPtr]::Zero)
            }
        }
        return $true
    }
    [void][WinWatch]::EnumWindows($cb, [IntPtr]::Zero)
    $alive = Get-Process -Id $p.Id -ErrorAction SilentlyContinue
    if (-not $alive) { break }
    Start-Sleep -Milliseconds 300
}
"done in $([int]((Get-Date)-$t0).TotalSeconds)s; windows logged: $($seen.Count); launcherAlive=$([bool](Get-Process -Id $p.Id -ErrorAction SilentlyContinue))"
Get-Content $Out -ErrorAction SilentlyContinue
