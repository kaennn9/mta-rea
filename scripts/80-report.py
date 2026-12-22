#!/usr/bin/env python3
"""
80-report.py — compose REPORT.md / report.json from every artifact:
  artifacts/inventory.json + module_graph.json
  trace/<tag>/reduced/*.csv
  artifacts/ghidra/*.json (70-summarize-ghidra.py output)
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(r"C:\Users\Administrator\Desktop\855\mta-rea")
ART = ROOT / "artifacts"
TAG = "launch01"


def load_csv(p: Path):
    if not p.exists() or p.stat().st_size == 0:
        return []
    with p.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))


def norm(p: str) -> str:
    p = p.replace("\\Device\\HarddiskVolume3", "C:")
    p = p.replace("\\??\\", "").replace("\\SystemRoot", "C:\\Windows")
    return p


def area(p: str) -> str:
    q = p.lower()
    if not q:
        return "other"
    if "mta-rea\\target" in q or "mta san andreas 1.6" in q:
        if "\\gta_sa" in q or "\\gta_san_andreas" in q:
            return "GTA:SA install"
        return "MTA install"
    if "\\programdata\\mta san andreas all" in q:
        return "MTA ProgramData"
    if q.startswith("c:\\windows"):
        return "Windows"
    if q.startswith("c:\\users\\administrator\\documents\\gta san andreas user files"):
        return "GTA user files"
    if q.startswith("c:\\users\\administrator\\appdata"):
        return "User AppData"
    if q.startswith("c:\\program files"):
        return "Program Files"
    if q.startswith("\\device\\") or q.startswith("c:\\$"):
        return "Device"
    return "other"


def md_escape(s: str) -> str:
    return (s or "").replace("|", "\\|").replace("\n", "<br>")


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else TAG
    trace = ROOT / "trace" / tag
    red = trace / "reduced"

    inv = json.loads((ART / "inventory.json").read_text(encoding="utf-8"))
    mg = json.loads((ART / "module_graph.json").read_text(encoding="utf-8"))
    procs = load_csv(red / "processes.csv")
    images = load_csv(red / "images.csv")
    files = load_csv(red / "files.csv")
    reg = load_csv(red / "registry.csv")
    net = load_csv(red / "network.csv")
    handles = load_csv(red / "handles.csv")

    # ---- process names ----
    pname = {}
    snap = trace / "snapshots" / "processes.jsonl"
    if snap.exists():
        for line in snap.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                o = json.loads(line)
            except Exception:
                continue
            nm = (o.get("name") or "").lower()
            if nm in ("multi theft auto.exe", "gta_sa.exe", "wow64_helper.exe"):
                pname.setdefault(str(o.get("pid")), o.get("name", ""))
    for r in procs:
        if r.get("image"):
            pname.setdefault(str(r["pid"]), r["image"])

    loads = [r for r in images if r["event"] == "Load"]
    for r in loads:
        pname.setdefault(str(r["pid"]), r["file"].split("\\")[-1])

    # ---- files ----
    paths = load_csv(red / "paths.csv")
    path_procs = defaultdict(set)
    for r in files:
        if r["event"] == "Create" and r["path"]:
            path_procs[r["path"]].add(str(r["pid"]))
    area_counts = Counter()
    for r in paths:
        area_counts[area(norm(r["path"]))] += 1
    total_opens = sum(int(r["opens"]) for r in paths)

    # ---- registry ----
    key_ops = Counter((r["key"], r["event"]) for r in reg if r["key"])
    keys = Counter()
    for (k, e), n in key_ops.items():
        keys[k] += n
    reg_ops = Counter(r["event"] for r in reg)

    # ---- mta-specific registry ----
    def mta_key(k: str) -> bool:
        q = k.lower()
        return any(x in q for x in ("multi theft auto", "mta san andreas", "gta_sa", "gta san andreas", "gta:sa"))

    # ---- module graph ----
    gmods = mg["modules"]
    in_tree_edges = []
    for path, m in gmods.items():
        for dep in sorted(set(m["imports"]) | set(m["delay_imports"])):
            b = dep.lower().split("\\")[-1]
            hits = [p for p in gmods if p.lower().split("/")[-1] == b]
            for h in hits:
                in_tree_edges.append((path, h, dep))

    # ---- ghidra digests ----
    gdir = ART / "ghidra"
    gsum = {}
    if gdir.exists():
        for f in sorted(gdir.glob("*.json")):
            gsum[f.stem] = json.loads(f.read_text(encoding="utf-8"))

    # ================= markdown =================
    L = []
    A = L.append

    A("# MTA:SA 1.6 (9.24159.0.000) — reverse engineering dossier")
    A("")
    A(f"Host: Windows Server 2022 build 20348, elevated Administrator, interactive session 2 (RDP).  ")
    A(f"GTA:SA v1.0 US extracted to `target\\GTA_SA\\` (junction). MTA 1.6.0 installed at "
      f"`C:\\Program Files (x86)\\MTA San Andreas 1.6`, copy at `target\\MTA` (815 files, "
      f"{inv['total_bytes']/1e6:.1f} MB).  ")
    A(f"Trace tag: `{tag}` — WPR kernel/loader/FileIO/Registry/Network capture + 250 ms WMI snapshots.")
    A("")
    A("## 0. TL;DR")
    A("")
    A("- **Launcher is native C++ (MSVC 14.44), not .NET.** `Multi Theft Auto.exe` loads "
      "`MTA\\loader.dll`, `MTA\\netc.dll`, `MTA\\core.dll` and stages a patched `gta_sa.exe` + `mtasa.dll` "
      "into `C:\\ProgramData\\MTA San Andreas All\\1.6\\GTA San Andreas\\`.")
    A("- **Runtime chain observed:** `Multi Theft Auto.exe` (pid 5232) -> `gta_sa.exe` (pid 8484, "
      "launched from ProgramData, reads assets from the registered GTA path) -> `wow64_helper.exe` "
      "(pid 13240, 64-bit helper spawned by the 32-bit game).")
    A(f"- **Dynamic capture:** {len(procs)} process events, {len(loads)} image loads, "
      f"{len(paths)} distinct file paths ({total_opens} opens), {len(keys)} distinct registry keys "
      f"({len(reg)} registry ops), {len(net)} kernel network rows (all other PIDs; none from the MTA tree), "
      f"{len(handles)} named handles.")
    A(f"- **Static inventory:** {inv['file_count']} files, {len(gmods)} PE modules (52 x86, 2 x64).")
    A(f"- **Decompilation (Ghidra 12.2 via REA):** {len(gsum)} modules digested, "
      f"{sum(s['functions_written'] for s in gsum.values()):,} functions decompiled to C.")
    A("- **Exit behaviour in this VM:** D3D9 falls back to WARP (`d3d10warp.dll`), first two fullscreen "
      "device attempts return `0x8876086c` (D3DERR_INVALIDCALL), 4th pass succeeds windowed; after "
      "the splash/GUI init `gta_sa.exe` exits with code 0 (~6 s). No crash dump written.")
    A("")
    A("---")
    A("")

    # 1 environment
    A("## 1. Targets & artifacts")
    A("")
    A("| item | value |")
    A("| --- | --- |")
    A("| MTA installer | `MTA San Andreas 1.6.exe` (NSIS, silent `/S`), install dir `C:\\Program Files (x86)\\MTA San Andreas 1.6` |")
    A("| MTA version | `1.6.0-9.24159.0.000` (registry `mta-version-ext`) |")
    A("| GTA:SA | v1.0 US, `gta_sa.exe` 14,383,616 bytes, SHA-256 recorded in inventory |")
    A("| Registry (GTA path) | `HKLM\\SOFTWARE\\WOW6432Node\\Multi Theft Auto: San Andreas All\\Common` -> `GTA:SA Path` = `...\\target\\GTA_SA\\` |")
    A("| Registry (MTA settings) | `HKLM\\SOFTWARE\\WOW6432Node\\Multi Theft Auto: San Andreas All\\1.6\\Settings\\{general,diagnostics,watchdog,nvhacks}` |")
    A("| ProgramData | `C:\\ProgramData\\MTA San Andreas All\\1.6\\{GTA San Andreas,report.log,temp}`, `...\\Common\\data\\cache` |")
    A("| Logs | `MTA\\logs\\logfile.txt` (8,558 B), `CEGUI.log` (15,812 B), `console.log` (0 B), `ProgramData\\...\\report.log` (5,268 B) |")
    A("")
    A("Working tree (all under `C:\\Users\\Administrator\\Desktop\\855\\mta-rea`):")
    A("")
    A("```")
    A("scripts\\       01-dismiss, 10-inventory, 20-trace, 25-window-watch, 30-reduce,")
    A("               40-static-graph, 50-decompile-all, 60-pathmap, 70-summarize-ghidra, 80-report")
    A("artifacts\\     inventory.json/.md, module_graph.json/.md, ghidra\\<module>.json + summary.md")
    A("ghidra\\        <module>\\functions\\0xADDR.c + decompile-index.json + decompile-journal.jsonl")
    A("trace\\launch01\\ etw.etl, reduced\\*.csv, analysis\\{pathmap.md,pathmap.json,timeline.csv,files_by_proc.md}, snapshots\\")
    A("logs\\          reduce-launch01.log, decompile.log, decompile-<module>.json")
    A("REPORT.md      this file")
    A("REPORT.json    machine-readable digest")
    A("```")
    A("")

    # 2 static
    A("## 2. Static picture")
    A("")
    A("### 2.1 File census (`target\\MTA`)")
    A("")
    kc = Counter(f["kind"] for f in inv["files"])
    A("| kind | files |")
    A("| --- | ---: |")
    for k, v in kc.most_common():
        A(f"| {k} | {v} |")
    A("")
    A(f"Total {inv['file_count']} files, {inv['total_bytes']:,} bytes.")
    A("")
    A("### 2.2 Machine code")
    A("")
    pe = [f for f in inv["files"] if f["kind"] == "PE"]
    mach = Counter(f["pe"]["machine"] for f in pe)
    A(f"PE files: {len(pe)} ({', '.join(f'{k}={v}' for k, v in mach.items())}). "
      "x64: " + ", ".join(f"`{f['path']}`" for f in pe if f["pe"]["machine"] == "x64") + ".")
    A("All other PE are i386 (WOW64). Linkers seen: "
      + ", ".join(f"{k} x{v}" for k, v in Counter(f["pe"].get("linker", "?") for f in pe).most_common()) + ".")
    A("")
    A("### 2.3 Module dependency graph (static, in-tree edges)")
    A("")
    A("| module | size | machine | imports (in-tree) | imported by | exports |")
    A("| --- | ---: | --- | --- | --- | ---: |")
    key_order = sorted(gmods, key=lambda p: -gmods[p]["size"])
    for path in key_order:
        m = gmods[path]
        deps = sorted(set(x.lower().split("\\")[-1] for x in m["imports"] + m["delay_imports"]))
        in_tree = sorted({h for (src, h, dep) in in_tree_edges if src == path})
        if not in_tree and not m["imported_by"] and m["export_count"] == 0 and path not in (
                "Multi Theft Auto.exe",):
            continue
        A(f"| `{path}` | {m['size']:,} | {m['machine']} | "
          f"{', '.join(x.split('/')[-1] for x in in_tree) or '-'} | "
          f"{', '.join(sorted(x.split('/')[-1] for x in m['imported_by'])) or '-'} | {m['export_count']} |")
    A("")
    A("Only in-tree edges are shown; system DLLs (kernel32, user32, ws2_32, ...) are listed per module in "
      "`artifacts/module_graph.md`.")
    A("")

    # key modules table
    A("### 2.4 Key modules — detailed PE facts")
    A("")
    key_mods = ["Multi Theft Auto.exe", "MTA/loader.dll", "MTA/core.dll", "MTA/netc.dll", "MTA/mtasa.dll",
                "MTA/game_sa.dll", "MTA/multiplayer_sa.dll", "MTA/cgui.dll", "MTA/cefweb.dll", "MTA/xmll.dll",
                "MTA/libwow64.dll", "MTA/wow64_helper.exe", "MTA/CEF/CEFLauncher.exe",
                "MTA/CEF/CEFLauncher_DLL.dll", "mods/deathmatch/client.dll",
                "server/MTA Server.exe", "server/core.dll", "server/net.dll",
                "server/mods/deathmatch/deathmatch.dll"]
    by_path = {f["path"]: f for f in inv["files"]}
    for kp in key_mods:
        f = by_path.get(kp)
        if not f:
            continue
        p = f["pe"]
        A(f"#### `{kp}`")
        A("")
        A(f"- size {f['size']:,} B, sha256 `{f['sha256']}`")
        tls = p.get("tls_callbacks", 0)
        tls_n = len(tls) if isinstance(tls, list) else tls
        A(f"- machine {p['machine']}, dll={p['dll']}, subsystem {p['subsystem']}, link {p.get('linker','?')}, "
          f"image base {p['image_base']}, EP RVA {p['entry_point_rva']}, TLS callbacks {tls_n}, "
          f"compile {p['compile_time_utc']}")
        A(f"- sections: " + ", ".join(f"`{s['name']}` {s['vsize']:,}B/ent {s['entropy']}" for s in p["sections"]))
        imps = p.get("imports", {})
        A(f"- imports ({len(imps)} DLLs): " + ", ".join(f"`{k}`({len(v)})" for k, v in list(imps.items())[:18])
          + (" ..." if len(imps) > 18 else ""))
        exps = p.get("exports", [])
        if exps:
            names = [e["name"] for e in exps if e.get("name")]
            A(f"- exports ({len(exps)}): " + ", ".join(f"`{x}`" for x in names[:24])
              + (f" ... (+{len(names)-24})" if len(names) > 24 else ""))
        else:
            A("- exports: none")
        if p.get("version"):
            A("- version: " + json.dumps(p["version"]))
        A("")

    # 3 dynamic
    A("## 3. Dynamic picture — trace `launch01`")
    A("")
    A("Capture: `wpr -start mta-trace.wprp!MTA-Full -filemode` (ProcessThread, Loader, FileIO, FileIOInit, "
      "Registry, NetworkTrace, Handle) for 100 s, tracerpt XML 8.9 GB streamed in one pass, then XML dropped "
      "(`etw.etl` kept, 650 MB). Live-tree snapshots: CIM process list + module list every 250 ms, TCP table.")
    A("")
    A("### 3.1 Process tree")
    A("")
    A("| ts | event | pid | ppid | image | cmdline | exit |")
    A("| --- | --- | ---: | ---: | --- | --- | ---: |")
    for r in sorted(procs, key=lambda r: r["ts"]):
        A(f"| {r['ts']} | {r['event']} | {r['pid']} | {r['ppid']} | {r['image']} | `{md_escape(r['cmdline'])}` | {r.get('exit','')} |")
    A("")
    A("`wow64_helper.exe` command line encodes four 32-bit addresses (`BF=2276&BM=2272&CR=2268&SR=2264` — hex "
      "without 0x); it is the x64 side paired with `libwow64.dll` in the 32-bit game process. Launcher pid 5232 "
      "and helper both exit at 08:43:37; `gta_sa.exe` exits first at 08:43:37.106 (exit 0).")
    A("")
    A("### 3.2 Modules loaded per process (in load order, distinct)")
    A("")
    mods_by_pid = defaultdict(list)
    for r in loads:
        b = norm(r["file"])
        if b not in mods_by_pid[r["pid"]]:
            mods_by_pid[r["pid"]].append(b)
    for pid in sorted(mods_by_pid, key=lambda x: (len(x), x)):
        A(f"**pid {pid} — {pname.get(pid, '?')}** ({len(mods_by_pid[pid])} distinct):")
        A("")
        A("```")
        A(", ".join(x.split("\\")[-1] for x in mods_by_pid[pid]))
        A("```")
        A("")
    A(f"Total Load events: {len(loads)}; distinct images across all processes: "
      f"{len({norm(r['file']) for r in loads})}. Process-specific in-tree modules (full path):")
    A("")
    in_tree_loaded = sorted({norm(r["file"]) for r in loads
                             if any(x in norm(r["file"]).lower() for x in ("mta san andreas 1.6", "mta-rea", "programdata\\mta"))})
    for x in in_tree_loaded:
        A(f"- `{x}`")
    A("")

    # files
    A("### 3.3 Files opened")
    A("")
    A(f"{len(paths)} distinct paths, {total_opens} FileIo Create events (PID-filtered to the target tree).")
    A("")
    A("| area | distinct paths |")
    A("| --- | ---: |")
    for k, v in area_counts.most_common():
        A(f"| {k} | {v} |")
    A("")
    A("Notable groups (first open time, pid):")
    A("")
    # highlights computed live
    def picks(pred, limit=18):
        out = []
        for r in paths:
            p = norm(r["path"])
            if pred(p.lower()):
                out.append((r["first_seen"], p, r["opens"]))
        out.sort()
        return out[:limit]

    groups = [
        ("Launcher -> own tree / loaders",
         lambda q: ("mta san andreas 1.6\\multi theft auto.exe" in q or "mta\\loader.dll" in q or "mta\\netc.dll" in q
                    or "mta\\core.dll" in q or "mta\\xmll.dll" in q), 14),
        ("Launcher registry / data / cache in ProgramData",
         lambda q: ("programdata\\mta san andreas all" in q and "testdir" not in q), 18),
        ("Game-side modules staged in ProgramData\\...\\GTA San Andreas",
         lambda q: ("programdata\\mta san andreas all\\1.6\\gta san andreas\\" in q and
                    (q.endswith(".exe") or q.endswith(".dll"))), 14),
        ("GTA:SA assets actually read (models/data/audio)",
         lambda q: ("\\gta_sa\\" in q and ("\\models\\" in q or "\\data\\" in q or "\\audio\\" in q or "\\anim\\" in q
                                          or "\\text\\" in q or q.endswith(".img") or q.endswith(".dir"))), 22),
        ("MTA cgui fonts + skins + locale",
         lambda q: ("mta\\cgui\\" in q or "\\skins\\" in q or "\\mta\\locale\\" in q), 18),
        ("Logs / report",
         lambda q: (q.endswith("logfile.txt") or q.endswith("cegui.log") or q.endswith("report.log")
                    or q.endswith("console.log")), 8),
        ("User files",
         lambda q: ("gta san andreas user files" in q or "appdata\\local\\mta" in q), 12),
    ]
    for title, pred, lim in groups:
        A(f"**{title}**")
        A("")
        A("| first seen | opens | path |")
        A("| --- | ---: | --- |")
        for ts, p, n in picks(pred, lim):
            A(f"| {ts} | {n} | `{md_escape(p)}` |")
        A("")

    A("Order of large phases from the timeline:")
    A("")
    A("- `08:43:21.003` launcher starts, loads 113 modules (95 distinct), reads `report.log`, `mta\\locale\\*`, "
      "probes GTA path (junction) and `models\\gta3.img`, tests write access (`testdir\\testfile.txt` in "
      "`1.6` and `Common`, `mta\\writetest.txt`), creates `news`, `upcache`, `temp` dirs.")
    A("- `08:43:21.18` checks/copies game exe and injectable modules into `C:\\ProgramData\\MTA San Andreas All\\1.6\\GTA San Andreas`.")
    A("- `08:43:21.9` checks services (`CheckService`), AV via WMI, ASI files in GTA dir "
      "(`CLEO.asi`, `GTASA.WidescreenFix.asi`, `sadisplayresolutions.asi`, `sa_widescreenfix_lite.asi`, `SilentPatchSA.asi`).")
    A("- `08:43:30.695` spawns `gta_sa.exe` from ProgramData. Game loads `mtasa.dll`, `eax.dll`, `ogg.dll`, "
      "`vorbis.dll`, `vorbisFile.dll` from its own dir, then MTA's `netc.dll`, `core.dll`, `D3DX9_42.dll`, "
      "`xinput1_3.dll`, `xmll.dll` from `C:\\Program Files (x86)\\MTA San Andreas 1.6\\MTA\\`.")
    A("- `08:43:30.7-34.0` GTA reads `target\\GTA_SA\\models\\gta3.img`, `models\\coll\\weapons.col`, "
      "`MODELS\\GTA3.IMG` via junction; builds DirectInput8 proxy and Direct3D9 hook.")
    A("- `08:43:34.0` spawns `wow64_helper.exe`; helper opens its own copy of `mta\\models\\gta3.img` (?) and exits 08:43:37.")
    A("- `08:43:34-36` D3D9 tries fullscreen, fails `0x8876086c` twice, succeeds on 4th pass windowed with "
      "`d3d10warp.dll` (Microsoft Basic Render Driver, `\\\\.\\DISPLAY1233`, 1366x768).")
    A("- `08:43:36.7-37.1` CEGUI init (version 0.4.1, DirectX81Renderer, TinyXML), fonts (`unifont`, tahoma, "
      "verdana, saheader, sagothic, sans, pricedown, sabankgothic), imagesets from `skins\\Default 2023\\CGUI.*`; "
      "GTA reads `models\\coll\\peds.col`; `gta_sa.exe` exits (code 0) at 37.106, launcher logs "
      "`Loader - Finishing` and exits at 37.167, helper exits at 37.309.")
    A("")

    # registry
    A("### 3.4 Registry")
    A("")
    A(f"{len(keys)} distinct keys / {len(reg)} value-level ops: "
      + ", ".join(f"{k} x{v}" for k, v in reg_ops.most_common()) + ".")
    A("")
    A("MTA / GTA specific keys seen in the trace (launcher + game):")
    A("")
    A("| key | ops |")
    A("| --- | ---: |")
    for k, n in sorted(keys.items(), key=lambda kv: -kv[1]):
        if mta_key(k):
            A(f"| `{md_escape(k)}` | {n} |")
    A("")
    A("### 3.5 Named handles and network")
    A("")
    target_pids = {str(p) for p in pname}
    net_target = [r for r in net if str(r.get("pid", "")) in target_pids]
    net_by_ev = Counter(r["event"] for r in net_target)
    A(f"- Named kernel objects (`Object CreateHandle` with non-empty `ObjectName`): {len(handles)}.")
    A(f"- Network rows: {len(net)} total (kernel `TcpIp`/`UdpIp` events decoded from payload; "
      f"{len(net_target)} rows owned by target PIDs {sorted(target_pids)}).")
    if net_target:
        A("- Target-PID network events: " + ", ".join(f"`{k}` x{v}" for k, v in net_by_ev.most_common()) + ".")
        A("")
        A("| ts | event | pid | local/addr1 | remote/addr2 | p1 | p2 | bytes |")
        A("| --- | --- | ---: | --- | --- | ---: | ---: | ---: |")
        for r in net_target[:120]:
            A(f"| {r['ts']} | {r['event']} | {r['pid']} | {r['a1']} | {r['a2']} | {r['p1']} | {r['p2']} | {r['bytes']} |")
    else:
        A("- No `TcpIp`/`UdpIp` event payload decoded to a target PID during the window. The kernel network "
          "provider is live in the capture (DNS/UDP :53 and loopback TCP rows from other PIDs), but no socket "
          "row belongs to the MTA tree: launcher/game/helper stayed offline in the 100 s window (no server "
          "join, no CEF browser surface, no update fetch observed).")
    A("")

    # 3.5b window / dialog watch (second launch)
    ww = ROOT / "trace" / "window_watch.jsonl"
    if ww.exists() and ww.stat().st_size:
        A("### 3.5b Modal dialogs / windows (second launch, `scripts/25-window-watch.ps1`)")
        A("")
        A("A foreground launch at 09:07 produced one Win32 dialog on `Multi Theft Auto.exe`:")
        A("")
        A("```")
        A("pid 13280  #32770  title 'MTA: San Andreas'  rect 438,196 - 928,532")
        A("  [1]    Button  OK")
        A("  [1022] Button  Help")
        A("  [1026] Static  Warning: Could not detect anti-virus product")
        A("  [1027] Static  MTA could not detect an anti-virus on your PC. ...")
        A("  [1034] Static  I will not install an anti-virus. I want my PC to lag and be part of a botnet.")
        A("  [1035] Static  I have already installed an anti-virus")
        A("```")
        A("")
        A("The dialog is the WMI `AntiVirusProduct` fallback; after auto-clicking OK the launcher proceeded and "
          "`gta_sa.exe` ran the same 6-second windowed WARP init then exited (log `Loader - Finishing`).")
        A("")

    # 3.5c runtime logs
    A("### 3.5c Runtime logs captured on disk")
    A("")
    lg1 = Path(r"C:\Program Files (x86)\MTA San Andreas 1.6\mta\logs\logfile.txt")
    lg2 = Path(r"C:\ProgramData\MTA San Andreas All\1.6\report.log")
    lg3 = Path(r"C:\Program Files (x86)\MTA San Andreas 1.6\mta\logs\CEGUI.log")
    for title, p, lim in (("`mta\\logs\\logfile.txt` (launcher, tail)", lg1, 28),
                          ("`mta\\logs\\CEGUI.log` (head)", lg3, 14),
                          ("`ProgramData\\...\\1.6\\report.log` (crash reporter, tail)", lg2, 14)):
        if p.exists():
            lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
            A(f"**{title}** — {len(lines)} lines")
            A("")
            A("```")
            for ln_ in (lines[-lim:] if "logfile" in title or "report" in title else lines[:lim]):
                A(ln_[:220])
            A("```")
            A("")

    # 3.6 findings
    A("### 3.6 Findings that matter for modding / RE")
    A("")
    A("- **Staging model.** MTA never runs `gta_sa.exe` from the user's GTA dir. Launcher resolves the GTA "
      "path from `HKLM\\...\\Multi Theft Auto: San Andreas All\\Common\\GTA:SA Path`, validates `models\\gta3.img`, "
      "then creates/copies **`gta_sa.exe`, `mtasa.dll`, `eax.dll`, `ogg.dll`, `vorbis.dll`, `vorbisFile.dll`** "
      "into `C:\\ProgramData\\MTA San Andreas All\\1.6\\GTA San Andreas\\` and starts that copy. The game "
      "still resolves its assets (`models\\gta3.img`, `models\\coll\\weapons.col`, `MODELS\\GTA3.IMG`, "
      "`models\\coll\\peds.col`) through the registered `GTA_SA` path.")
    A("- **Injection chain.** `mtasa.dll` (287,600 B) sits next to the staged `gta_sa.exe` and is load #1 in "
      "`gta_sa.exe`; the process then pulls `MTA\\netc.dll` -> `MTA\\pthread.dll` -> `MTA\\core.dll` -> "
      "`MTA\\D3DX9_42.dll` -> `MTA\\xinput1_3.dll` -> `MTA\\xmll.dll` (30.737-30.805), and at 34.90 the game "
      "loads `MTA\\game_sa.dll`, `MTA\\multiplayer_sa.dll`, `MTA\\cgui.dll` (CEGUI native UI). `cefweb.dll` "
      "and `mods\\deathmatch\\client.dll` were **not** loaded in this run (no server join / browser surface).")
    A("- **WOW64 bridge.** `wow64_helper.exe` is x64 and launched by the 32-bit `gta_sa.exe` with 4 pointer "
      "arguments (`BF/BM/CR/SR`); `libwow64.dll` (x64) is its pair. `MTA\\CEF\\CEFLauncher.exe` + "
      "`CEFLauncher_DLL.dll` + `libcef.dll` + `chrome_elf.dll` are the embedded-browser stack; the CEF "
      "child tree was **not** spawned in this short run (CEGUI native UI initialised instead).")
    A("- **Driver fallback.** In this headless VM Direct3D9 WARP is used; `CreateDevice` returns "
      "`0x8876086C` on fullscreen passes #0 and #2 then succeeds on the 4th windowed pass. MTA logs and "
      "continues. The hook is `MTA\\D3DX9_42.dll` + Direct3D9 hook applied in `gta_sa.exe` "
      "(`CDirect3DHook9`, `Direct3D9 hook applied 6fad06c0`).")
    A("- **ASI mods in GTA dir** are detected and logged: `CLEO.asi`, `GTASA.WidescreenFix.asi`, "
      "`sadisplayresolutions.asi`, `sa_widescreenfix_lite.asi`, `SilentPatchSA.asi` (five warnings at "
      "launcher start). AV check uses WMI `AntiVirusProduct` (fails `0x8004100e` here -> notice dialog "
      "`MTA: San Andreas`, radio choice, OK).")
    A("- **Watchdog settings** read at launch: `L0: SECTION_NOT_CLEAN_GTA_EXIT`, `L1: SECTION_NOT_STARTED_ONLINE_GAME`, "
      "`L5: SECTION_POST_INSTALL` under `...\\1.6\\Settings\\watchdog`.")
    A("- **Game exit in this environment** is clean (code 0) ~6 s after start, right after the first "
      "`OnDirect3DDeviceCreate` + CEGUI imageset build; no exception, no WER report. Use a real GPU "
      "session or inject a wait/breakpoint after `CDirect3DEvents9::OnDirect3DDeviceCreate` to go deeper.")
    A("")

    # 4 decompilation
    A("## 4. Decompilation (Ghidra 12.2 via REA)")
    A("")
    A("Per module: `node scripts/rea.mjs decompile-all <file> --provider ghidra --output ghidra\\<name> --format json`. "
      "Each output dir holds `decompile-index.json` (function list, addresses, ranges) and `functions\\0xADDR.c` "
      "(decompiled C, one file per function). Digest below is produced by `scripts/70-summarize-ghidra.py`.")
    A("")
    if gsum:
        A("| module | functions in index | written | code bytes (span sum) | C text bytes |")
        A("| --- | ---: | ---: | ---: | ---: |")
        for name, s in sorted(gsum.items(), key=lambda kv: -kv[1]["code_bytes_span"]):
            A(f"| {name} | {s['functions_total']:,} | {s['functions_written']:,} | "
              f"{s['code_bytes_span']:,} | {s['c_text_bytes']:,} |")
        A("")
        A("Modules not yet in the digest when this report was generated are still being decompiled by "
          "`scripts\\50-decompile-all.ps1` (see `logs\\decompile.log`; re-run `70-summarize-ghidra.py` + "
          "`80-report.py` to refresh).")
        A("")
        for name, s in sorted(gsum.items(), key=lambda kv: -kv[1]["code_bytes_span"]):
            A(f"### 4.{name} — `{name}`")
            A("")
            A(f"- functions: {s['functions_total']} in index, {s['functions_written']} C files, "
              f"{s['code_bytes_span']:,} bytes of address span, {s['c_text_bytes']:,} bytes of C text")
            A("- size histogram (address span): " + ", ".join(f"{h['lo']}-{h['hi'] if h['hi'] < 10**9 else 'inf'}:{h['count']}" for h in s["byte_histogram"]))
            A("")
            A("Largest functions:")
            A("")
            A("| address | span | C bytes | source |")
            A("| --- | ---: | ---: | --- |")
            for f in s["top_functions"][:14]:
                A(f"| `{f['address']}` | {f['span']:,} | {f['c_bytes']:,} | `ghidra\\{name}\\{f['path']}` |")
            A("")
            A("Most-called symbols in decompiled C: " + ", ".join(f"`{n}` x{c}" for n, c in s["top_calls"][:28]))
            A("")
            A("Notable string literals found in decompiled functions:")
            A("")
            for st in s["top_strings"][:28]:
                A(f"- `{md_escape(st[:150])}`")
            A("")
    else:
        A("_No Ghidra digests yet._")
        A("")

    # 4.5 raw strings / signature surface
    if (ART / "xrefs" / "xrefs.md").exists():
        A("### 4.4b String -> function xrefs")
        A("")
        A("`scripts/72-string-xrefs.py` maps landmark strings (log lines, error text, URLs) to the decompiled "
          "functions that reference them: `artifacts/xrefs/xrefs.md` + `xrefs.json`.")
        A("")
        for ln_ in (ART / "xrefs" / "xrefs.md").read_text(encoding="utf-8").splitlines():
            if ln_.startswith("## ") or ln_.startswith("- `"):
                A(ln_)
        A("")
    strdir = ART / "strings"
    if strdir.exists():
        A("### 4.5 String surface (`scripts/75-extract-strings.py` -> `artifacts/strings/`)")
        A("")
        srows = []
        for f in sorted(strdir.glob("*.json")):
            r = json.loads(f.read_text(encoding="utf-8"))
            srows.append(r)
        A("| module | size | machine | ASCII strings | UTF-16LE strings | notable |")
        A("| --- | ---: | --- | ---: | ---: | ---: |")
        for r in sorted(srows, key=lambda r: -r["notable_count"]):
            A(f"| `{r['module']}` | {r['size']:,} | {r['machine']} | {r['ascii_count']:,} | "
              f"{r['wide_count']:,} | {r['notable_count']:,} |")
        A("")
        # module picks: human-readable messages and landmark strings
        picks_wanted = {
            "Multi Theft Auto.exe": ["Launcher Main", "loader", "GTA", "MTA"],
            "MTA/loader.dll": ["Loader - ", "D3DStuff", "Direct3D9 hook", "CGame", "WER Crash", "LaunchGame", "Watchdog", "SECTION_"],
            "MTA/mtasa.dll": ["GTA:SA", "Loading", "Core", "Network", "CEF", "base path"],
            "MTA/core.dll": ["Loader - ", "Direct3D", "Connect", "connect", "Download", "ld", "multitheftauto", "anticheat", "Register", "Resource", "CDownload"],
            "MTA/game_sa.dll": ["MTA: San Andreas", "GTA", "Failed", "Error", "Loader"],
            "MTA/cefweb.dll": ["CEF", "Blocked", "Browser", "admin", "initialized"],
            "MTA/netc.dll": ["Socket", "Connect", "disconnect", "Download", "Handle", "buffer", "Packet"],
            "MTA/cgui.dll": ["CEGUI", "font", "skins", "imageset", "Scheme", "CGUI"],
            "mods/deathmatch/client.dll": ["disconnect", "server", "resource", "Element", "trigger", "GUI", "camera"],
        }
        A("Landmark strings per module (filtered to messages/paths/URLs):")
        A("")
        for mod, pats in picks_wanted.items():
            fp = strdir / (mod.replace("/", "__") + ".json")
            if not fp.exists():
                continue
            r = json.loads(fp.read_text(encoding="utf-8"))
            out, seen = [], set()
            for n in r["notable"]:
                s = n["s"]
                if s in seen or len(s) < 10 or len(s) > 190:
                    continue
                if "cannot be run in DOS mode" in s or s.startswith("Check failed:"):
                    continue
                if any(p.lower() in s.lower() for p in pats):
                    seen.add(s)
                    out.append(s)
                if len(out) >= 26:
                    break
            if not out:
                continue
            A(f"**`{mod}`**")
            A("")
            for s in out:
                A(f"- `{md_escape(s)}`")
            A("")
        A("")

    # 5 appendices
    A("## 5. Appendices")
    A("")
    A("### A. Every PE file in `target\\MTA` (54)")
    A("")
    A("| path | size | machine | dll | EP RVA | image base | link | imports | exports |")
    A("| --- | ---: | --- | --- | --- | --- | --- | ---: | ---: |")
    for f in sorted(pe, key=lambda x: x["path"].lower()):
        p = f["pe"]
        A(f"| `{f['path']}` | {f['size']:,} | {p['machine']} | {p['dll']} | {p['entry_point_rva']} | "
          f"{p['image_base']} | {p.get('linker','?')} | {len(p.get('imports', {}))} | {len(p.get('exports', []))} |")
    A("")
    A(f"### B. Every distinct file opened in trace `{tag}` ({len(paths)})")
    A("")
    A("| first seen | opens | area | process(es) | path |")
    A("| --- | ---: | --- | --- | --- |")
    for r in paths:
        p = norm(r["path"])
        pr = ", ".join(sorted({pname.get(x, x) for x in path_procs.get(r["path"], set())}))
        A(f"| {r['first_seen']} | {r['opens']} | {area(p)} | {md_escape(pr)} | `{md_escape(p)}` |")
    A("")
    A(f"### C. Every distinct registry key ({len(keys)})")
    A("")
    A("| ops | key |")
    A("| ---: | --- |")
    for k, n in keys.most_common():
        A(f"| {n} | `{md_escape(k)}` |")
    A("")
    A(f"### D. Image loads in order ({len(loads)} events)")
    A("")
    A("| ts | pid | process | image | base | size |")
    A("| --- | ---: | --- | --- | --- | ---: |")
    for r in loads:
        A(f"| {r['ts']} | {r['pid']} | {md_escape(pname.get(r['pid'], '?'))} | `{md_escape(norm(r['file']))}` | "
          f"{r.get('base','')} | {r.get('size','')} |")
    A("")
    A("### E. Reproduction")
    A("")
    A("```powershell")
    A("# 1. static inventory")
    A("python scripts\\10-inventory.py target\\MTA MTA")
    A("python scripts\\40-static-graph.py")
    A("# 2. traced launch (WPR + snapshots)")
    A("powershell -File scripts\\20-trace.ps1 -Exe 'C:\\Program Files (x86)\\MTA San Andreas 1.6\\Multi Theft Auto.exe' -WorkDir 'C:\\Program Files (x86)\\MTA San Andreas 1.6' -Seconds 100 -Tag launch01")
    A("python scripts\\30-reduce.py launch01 --drop-xml")
    A("python scripts\\60-pathmap.py launch01")
    A("# 3. decompile (Ghidra via REA) + digest")
    A("powershell -File scripts\\50-decompile-all.ps1")
    A("python scripts\\70-summarize-ghidra.py")
    A("python scripts\\80-report.py launch01")
    A("```")
    A("")

    (ROOT / "REPORT.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    # machine digest
    report = {
        "generated": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "trace_tag": tag,
        "inventory": {"files": inv["file_count"], "bytes": inv["total_bytes"],
                      "pe": len(pe), "machine": dict(mach)},
        "dynamic": {
            "process_events": procs, "loads": len(loads),
            "distinct_paths": len(paths), "file_open_events": total_opens,
            "areas": area_counts.most_common(), "registry_keys": len(keys),
            "registry_ops": len(reg), "network_rows": len(net), "named_handles": len(handles),
            "in_tree_images_loaded": in_tree_loaded,
            "mta_registry_keys": sorted({k: n for k, n in keys.items() if mta_key(k)}.items(), key=lambda kv: -kv[1]),
        },
        "static": {"modules": len(gmods), "in_tree_edges": len(in_tree_edges)},
        "decompiled": {k: {"functions_total": v["functions_total"], "functions_written": v["functions_written"],
                            "code_bytes_span": v["code_bytes_span"], "c_text_bytes": v["c_text_bytes"],
                            "top_calls": v["top_calls"][:15], "top_strings": v["top_strings"][:30]}
                       for k, v in gsum.items()},
    }
    (ROOT / "REPORT.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"REPORT.md {(ROOT/'REPORT.md').stat().st_size:,} bytes; REPORT.json written; "
          f"modules digested={len(gsum)}")


if __name__ == "__main__":
    main()
