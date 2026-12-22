#!/usr/bin/env python3
"""
90-module-table.py — one table of every PE module in target/MTA + decompile status.

Reads  artifacts/inventory.json
       artifacts/ghidra/<name>.json (from 70-summarize-ghidra.py)
Writes MODULES.md + MODULES.csv
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(r"C:\Users\Administrator\Desktop\855\mta-rea")
ART = ROOT / "artifacts"

# path (relative to target/MTA) -> ghidra output dir name, matches scripts/50-decompile-all.ps1
DECOMP_MAP = {
    "Multi Theft Auto.exe": "launcher",
    "MTA/mtasa.dll": "mtasa",
    "MTA/game_sa.dll": "game_sa",
    "MTA/multiplayer_sa.dll": "multiplayer_sa",
    "MTA/xmll.dll": "xmll",
    "MTA/libwow64.dll": "libwow64",
    "MTA/wow64_helper.exe": "wow64_helper",
    "MTA/core.dll": "core",
    "MTA/cgui.dll": "cgui",
    "MTA/cefweb.dll": "cefweb",
    "MTA/CEF/CEFLauncher.exe": "ceflauncher",
    "MTA/CEF/CEFLauncher_DLL.dll": "ceflauncher_dll",
    "mods/deathmatch/client.dll": "client",
    "MTA/loader.dll": "loader",
    "MTA/netc.dll": "netc",
    "server/core.dll": "server_core",
    "server/net.dll": "server_net",
    "server/MTA Server.exe": "server_main",
    "server/mods/deathmatch/deathmatch.dll": "server_deathmatch",
}
# order used in the batch for pending modules
PENDING_ORDER = ["loader", "netc", "server_core", "server_net", "server_main", "server_deathmatch"]


def main():
    inv = json.loads((ART / "inventory.json").read_text(encoding="utf-8"))
    pe = [f for f in inv["files"] if f["kind"] == "PE"]
    pe.sort(key=lambda f: f["path"].lower())

    gsum = {}
    for name in DECOMP_MAP.values():
        p = ART / "ghidra" / f"{name}.json"
        if p.exists():
            gsum[name] = json.loads(p.read_text(encoding="utf-8"))

    rows = []
    for f in pe:
        p = f["pe"]
        name = DECOMP_MAP.get(f["path"])
        d = gsum.get(name) if name else None
        if d:
            status = "decompiled"
        elif name:
            status = "queued"
        else:
            status = "-"
        rows.append({
            "module": f["path"],
            "type": "DLL" if p["dll"] else "EXE",
            "arch": p["machine"],
            "size_bytes": f["size"],
            "size_mb": round(f["size"] / 1e6, 2),
            "exports": len(p.get("exports", [])),
            "imports_dlls": len(p.get("imports", {})),
            "linker": p.get("linker", ""),
            "decompile_name": name or "",
            "status": status,
            "functions": d["functions_written"] if d else "",
            "c_bytes": d["c_text_bytes"] if d else "",
            "code_bytes": d["code_bytes_span"] if d else "",
        })

    with (ROOT / "MODULES.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    n_done = sum(1 for r in rows if r["status"] == "decompiled")
    L = []
    A = L.append
    A("# MTA:SA 1.6 — module table (every PE in `target/MTA`)")
    A("")
    A(f"{len(rows)} PE modules: {n_done} decompiled to C with Ghidra 12.2, "
      f"{sum(1 for r in rows if r['status'] == 'queued')} queued, "
      f"{sum(1 for r in rows if r['status'] == '-')} third-party / vendor DLLs not queued.")
    A("")
    A("| # | module | type | arch | size (MB) | exports | decompiled functions | C text (KB) | code span (KB) | status |")
    A("| ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |")
    for i, r in enumerate(rows, 1):
        fn = f"{r['functions']:,}" if r["functions"] else ""
        cb = f"{r['c_bytes']/1024:,.0f}" if r["c_bytes"] else ""
        kb = f"{r['code_bytes']/1024:,.0f}" if r["code_bytes"] else ""
        A(f"| {i} | `{r['module']}` | {r['type']} | {r['arch']} | {r['size_mb']} | {r['exports']} | "
          f"{fn} | {cb} | {kb} | {r['status']} |")
    A("")
    A("Queued decompile order (batch `scripts/50-decompile-all.ps1`, resumable): "
      + ", ".join(f"`{n}`" for n in PENDING_ORDER if (ROOT / "ghidra" / n / "decompile-index.json").exists() is False))
    A("")
    A("Decompile map (`scripts/50-decompile-all.ps1`):")
    A("")
    A("| module | ghidra dir |")
    A("| --- | --- |")
    for k, v in DECOMP_MAP.items():
        A(f"| `{k}` | `ghidra\\{v}` |")
    A("")
    (ROOT / "MODULES.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote MODULES.md + MODULES.csv: {len(rows)} PE, {n_done} decompiled")
    for r in rows:
        if r["status"] != "-":
            print(f"  {r['status']:10s} {r['module']:45s} fns={r['functions']}")


if __name__ == "__main__":
    main()
