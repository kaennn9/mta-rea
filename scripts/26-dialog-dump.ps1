param(
    [string]$Exe = "C:\Program Files (x86)\MTA San Andreas 1.6\Multi Theft Auto.exe",
    [string]$WorkDir = "C:\Program Files (x86)\MTA San Andreas 1.6",
    [int]$Seconds = 30
)
Add-Type @"
using System;using System.Text;using System.Collections.Generic;using System.Runtime.InteropServices;
public class WinDump2 {
 [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc cb, IntPtr l);
 public delegate bool EnumWindowsProc(IntPtr h, IntPtr l);
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowTextW(IntPtr h, StringBuilder s, int n);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassNameW(IntPtr h, StringBuilder s, int n);
 [DllImport("user32.dll")] public static extern bool EnumChildWindows(IntPtr h, EnumWindowsProc cb, IntPtr l);
 [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
 [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint msg, IntPtr w, IntPtr l);
 public static string Text(IntPtr h) { var sb = new StringBuilder(1024); GetWindowTextW(h, sb, 1024); return sb.ToString(); }
 public static string Cls(IntPtr h) { var sb = new StringBuilder(128); GetClassNameW(h, sb, 128); return sb.ToString(); }
 public static List<IntPtr> Buttons(IntPtr h) {
   var r = new List<IntPtr>();
   EnumChildWindows(h, (c,l) => { if (Cls(c) == "Button") r.Add(c); return true; }, IntPtr.Zero);
   return r;
 }
 public static IntPtr ClickButton(IntPtr h, string[] prefs) {
   var bs = Buttons(h);
   foreach (var pref in prefs) foreach (var b in bs) if (Text(b) == pref) { PostMessage(b, 0x00F5, IntPtr.Zero, IntPtr.Zero); return b; }
   return IntPtr.Zero;
 }
}
"@
$output = "C:\Users\Administrator\Desktop\855\mta-rea\trace\dialog_dump.txt"
Remove-Item $output -ErrorAction SilentlyContinue
$p = Start-Process -FilePath $Exe -WorkingDirectory $WorkDir -PassThru
$t0 = Get-Date
$dumped = @{}
$end = $t0.AddSeconds($Seconds)
while ((Get-Date) -lt $end) {
    $pids = @(Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'Multi Theft Auto|gta_sa|wow64' }).ForEach({ $_.Id })
    if ($pids -notcontains $p.Id) { $pids += $p.Id }
    [WinDump2]::EnumWindows([WinDump2+EnumWindowsProc]{
        param($h, $l)
        $wp = 0
        [void][WinDump2]::GetWindowThreadProcessId($h, [ref]$wp)
        if ($pids -contains [int]$wp -and [WinDump2]::IsWindowVisible($h)) {
            $title = [WinDump2]::Text($h); $cls = [WinDump2]::Cls($h)
            if ($title -ne '') {
                $key = "$wp|$cls|$title"
                if (-not $dumped.ContainsKey($key)) {
                    $dumped[$key] = 1
                    Add-Content -Path $output -Value "WIN pid=$wp cls=$cls title=[$title]"
                    [WinDump2]::EnumChildWindows($h, [WinDump2+EnumWindowsProc]{
                        param($c, $l2)
                        $ct = [WinDump2]::Text($c); $cc = [WinDump2]::Cls($c)
                        if ($ct -ne '') { Add-Content -Path $output -Value "   CHILD cls=$cc text=[$ct]" }
                        return $true
                    }, [IntPtr]::Zero)
                    if ($cls -eq '#32770') {
                        $b = [WinDump2]::ClickButton($h, @('&No','OK','Close','&Cancel'))
                        if ($b -ne [IntPtr]::Zero) { Add-Content -Path $output -Value "   CLICKED [$([WinDump2]::Text($b))]" }
                    }
                }
            }
        }
        return $true
    }, [IntPtr]::Zero) | Out-Null
    Start-Sleep -Milliseconds 250
}
Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.Name -match 'Multi Theft Auto|gta_sa|wow64' } | ForEach-Object { try { $_.Kill() } catch {} }
Get-Content $output -ErrorAction SilentlyContinue
