#!/usr/bin/env python3
"""
72-string-xrefs.py — tie landmark string literals back to the decompiled functions that reference them.

Scans ghidra/<module>/functions/*.c for trigger phrases per module and emits
artifacts/xrefs/xrefs.json + xrefs.md:
  phrase -> [ {address, c_file} ... ]

Use it to go from a log line/error message to the exact function to open.
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"C:\Users\Administrator\Desktop\855\mta-rea")
GH = ROOT / "ghidra"
OUT = ROOT / "artifacts" / "xrefs"

TRIGGERS = {
    "mtasa": [
        "GTA:SA directory not found", "GTA:SA executable not found", "gta3.img not found",
        "MTA root directory is empty", "MTA subdirectory not found", "Network library not found",
        "Core library not found", "Loading network library has failed", "Network procedure",
        "Loading core library has failed", "Core procedure", "Core initialization failed",
        "Unable to determine MTA base path", "Unable to determine launcher executable",
        "Detected CEF subprocess mode", "Using MTA base path from CEF",
    ],
    "launcher": [
        "Launcher Main", "loader_d.dll", "DoWinMain", "Invalid launch path", "MTA directory not found",
        "COM initialization failed", "Failed to load",
    ],
    "loader": [
        "Loader - ", "Watchdog", "SECTION_NOT_CLEAN_GTA_EXIT", "SECTION_NOT_STARTED_ONLINE_GAME",
        "SECTION_POST_INSTALL", "EnableAllHandlersAfterInitialization", "Direct3D9 hook",
        "CDirect3DHook9", "d3d9.bak", "nvd3d9wrap", "WER Crash", "FindAndRenameWerDump",
        "Direct3DCreate9 failed", "Wait for game to exit", "Finishing",
    ],
    "core": [
        "Network is not ready", "connect: Connecting to", "connect: could not connect",
        "Downloading", "mta_client_firewall_probe", "help.multitheftauto.com",
        "anticheat", "AntiCheat", "Direct3D9 hook applied", "Loader - ", "Crash averted stats",
        "multiplayer_sa.dll", "cgui.dll", "cefweb.dll", "mods/deathmatch", "client.dll",
    ],
    "game_sa": [
        "Failed initialization game_sa", "Memory allocations failed", "Blocking load fail",
        "MTA: San Andreas", "CTRL+C to copy", "url.dll", "Model no anim",
    ],
    "multiplayer_sa": [
        "GTA:SA Path", "No frame for vehicle", "Model info missing", "Corrupt model",
        "No RwObject for model", "Model not loaded",
    ],
    "xmll": ["Failed to open file", "Error parsing Element", "Could not save temporary file"],
    "cgui": ["Error loading fonts", "Error loading font", "CEGUI Exception", "CGUI_Impl::Cleanup"],
    "cefweb": ["CEF initialization skipped", "IFEO redirect detected", "CefInitialize failed",
               "Blocked page", "browser event queue size limit", "Running as Administrator"],
    "client": ["GetMTASABaseDir", "transmits voice", "shows the chatbox", "player-map"],
}


def main():
    out = {}
    L = ["# String -> function xrefs (decompiled C)", ""]
    for mod, phrases in TRIGGERS.items():
        d = GH / mod
        idxp = d / "decompile-index.json"
        if not idxp.exists():
            L.append(f"- `{mod}`: decompile not finished / no index yet")
            continue
        idx = json.loads(idxp.read_text(encoding="utf-8"))
        written = [f for f in idx.get("functions", []) if f.get("status") == "written" and f.get("relative_path")]
        hits = defaultdict(list)
        for f in written:
            fp = d / f["relative_path"]
            try:
                txt = fp.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for ph in phrases:
                if ph in txt:
                    hits[ph].append({"address": f.get("address"), "name": f.get("name"),
                                     "c_file": "ghidra/" + mod + "/" + f["relative_path"]})
        out[mod] = {k: v for k, v in hits.items()}
        L.append(f"## {mod}")
        L.append("")
        L.append(f"functions scanned: {len(written):,}")
        L.append("")
        for ph in phrases:
            v = hits.get(ph, [])
            if not v:
                continue
            addrs = ", ".join(f"`{x['address']}`" for x in v[:12])
            more = f" (+{len(v)-12})" if len(v) > 12 else ""
            L.append(f"- `{ph}` -> {addrs}{more}")
        L.append("")
    (OUT / "xrefs.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    (OUT / "xrefs.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote", OUT / "xrefs.md")
    for mod, d in out.items():
        n = sum(len(v) for v in d.values())
        print(f"  {mod:12s} phrases matched: {len(d):2d}  references: {n}")


if __name__ == "__main__":
    main()
