# 01-dismiss.ps1 — auto-dismiss NSIS message boxes for a given process id.
# The MTA installer runs in /S but still raises a modal notice; BM_CLICK it.
param([int]$ProcId, [int]$Rounds = 20, [int]$SleepMs = 1500)

Add-Type @"
using System;using System.Text;using System.Runtime.InteropServices;
public class Dlg {
 [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc cb, IntPtr l);
 public delegate bool EnumWindowsProc(IntPtr h, IntPtr l);
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowTextW(IntPtr h, StringBuilder s, int n);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassNameW(IntPtr h, StringBuilder s, int n);
 [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr h, EnumWindowsProc cb, IntPtr l);
 [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr SendMessageW(IntPtr h, uint msg, IntPtr w, IntPtr l);
 [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint msg, IntPtr w, IntPtr l);
}
"@

$BM_CLICK = 0x00F5
$WM_COMMAND = 0x0111

for ($round = 0; $round -lt $Rounds; $round++) {
    $alive = Get-Process -Id $ProcId -ErrorAction SilentlyContinue
    if (-not $alive) { Write-Output "process $ProcId gone"; break }

    $clicked = $false
    $cb = [Dlg+EnumWindowsProc]{
        param($h, $l)
        $p = 0
        [void][Dlg]::GetWindowThreadProcessId($h, [ref]$p)
        if ($p -ne $ProcId) { return $true }
        if (-not [Dlg]::IsWindowVisible($h)) { return $true }
        $cn = New-Object System.Text.StringBuilder 128
        [void][Dlg]::GetClassNameW($h, $cn, 128)
        if ($cn.ToString() -ne '#32770') { return $true }

        $txt = New-Object System.Text.StringBuilder 1024
        [void][Dlg]::GetWindowTextW($h, $txt, 1024)
        Write-Output ("dialog: " + $txt.ToString())

        $inner = [Dlg+EnumWindowsProc]{
            param($c, $l2)
            $cc = New-Object System.Text.StringBuilder 128
            [void][Dlg]::GetClassNameW($c, $cc, 128)
            if ($cc.ToString() -eq 'Button') {
                $bt = New-Object System.Text.StringBuilder 256
                [void][Dlg]::GetWindowTextW($c, $bt, 256)
                Write-Output ("  click button: " + $bt.ToString())
                [void][Dlg]::SendMessageW($c, $BM_CLICK, [IntPtr]::Zero, [IntPtr]::Zero)
                $script:clicked = $true
            }
            return $true
        }
        [void][Dlg]::EnumChildWindows($h, $inner, [IntPtr]::Zero)
        return $true
    }
    [void][Dlg]::EnumWindows($cb, [IntPtr]::Zero)
    Start-Sleep -Milliseconds $SleepMs
}
Write-Output "dismiss loop done"
