#!/usr/bin/env python3
"""
75-extract-strings.py — pull printable ASCII + UTF-16LE strings out of every PE in target/MTA.

Writes artifacts/strings/<module>.json  {module, path, ascii_count, wide_count, notable: [...]}
       artifacts/strings/summary.md      per-module counts + top notable strings

"Notable" = strings carrying identifiers a reverse engineer cares about:
URLs, paths, file extensions, registry keys, log/error text, module names, product names.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(r"C:\Users\Administrator\Desktop\855\mta-rea")
INV = ROOT / "artifacts" / "inventory.json"
OUT = ROOT / "artifacts" / "strings"

ASCII_RE = re.compile(rb"[\x20-\x7e]{5,}")
WIDE_RE = re.compile(rb"(?:[\x20-\x7e]\x00){5,}")
NOTABLE_RE = re.compile(
    rb"(?i)(https?://|www\.|\.dll\b|\.exe\b|\.asi\b|\.com\b|\.net\b|\.org\b|\.png\b|\.jpg\b|\.xml\b|"
    rb"\.ttf\b|\.img\b|\.col\b|\.dat\b|\.zip\b|\.lua\b|\.json\b|\.log\b|registry|software\\|hk(lm|cu)|"
    rb"programdata|appdata|mta|gta|san andreas|loader|direct3d|d3d|cegui|cheat|anticheat|anti-cheat|"
    rb"http|socket|connect|wow64|inject|hook|wine|version|error|fail|could not|cannot|unable|"
    rb"warning|invalid|missing|not found|crash|dump|update|download|masterlist|server|packet|"
    rb"serial|licen[cs]e|auth|token|password|steam|rockstar|multiplayer|deathmatch|client|"
    rb"cef|chromium|webkit|browser|audio|render|shader|texture|model|vehicle|ped\b|world|"
    rb"player|element|event|resource|trigger|admin|ban\b|kick\b|mute|chat|console|command|"
    rb"option|config|setting|cvar|profile|account|login|register|serial|nick|name\b)"
)
MAX_PER_BIN = 40000
MAX_NOTABLE = 2500


def scan(data: bytes):
    out = []
    for rx, is_wide in ((ASCII_RE, False), (WIDE_RE, True)):
        for m in rx.finditer(data):
            raw = m.group(0)
            s = raw.decode("utf-16-le", "ignore") if is_wide else raw.decode("latin-1")
            if len(s) < 5:
                continue
            out.append((s, m.start(), is_wide))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    inv = json.loads(INV.read_text(encoding="utf-8"))
    target = Path(inv["target_root"])
    rows = []
    for f in inv["files"]:
        if f["kind"] != "PE":
            continue
        fp = target / f["path"]
        rel = f["path"]
        data = fp.read_bytes()
        found = scan(data)
        ascii_n = sum(1 for s, _, w in found if not w)
        wide_n = sum(1 for s, _, w in found if w)
        # dedupe notable by text, keep first offset
        seen = set()
        notable = []
        for s, off, w in found:
            b = s.encode("utf-16-le" if w else "latin-1", "ignore")
            if not NOTABLE_RE.search(b):
                continue
            key = (s, w)
            if key in seen:
                continue
            seen.add(key)
            notable.append({"s": s[:300], "off": off, "wide": w})
            if len(notable) >= MAX_NOTABLE:
                break
        mod = rel.replace("/", "__")
        rec = {
            "module": rel, "size": f["size"], "machine": f["pe"]["machine"],
            "ascii_count": ascii_n, "wide_count": wide_n,
            "ascii_total": sum(len(s) for s, _, w in found if not w),
            "notable_count": len(notable), "notable": notable,
        }
        (OUT / f"{mod}.json").write_text(json.dumps(rec), encoding="utf-8")
        rows.append(rec)
        print(f"{rel:55s} ascii={ascii_n:6d} wide={wide_n:5d} notable={len(notable):5d}")

    L = ["# String inventory — MTA:SA 1.6 PEs", "",
         "| module | size | machine | ASCII strings | UTF-16 strings | notable |",
         "| --- | ---: | --- | ---: | ---: | ---: |"]
    for r in sorted(rows, key=lambda r: -r["notable_count"]):
        L.append(f"| `{r['module']}` | {r['size']:,} | {r['machine']} | {r['ascii_count']:,} | "
                 f"{r['wide_count']:,} | {r['notable_count']:,} |")
    L.append("")
    for r in sorted(rows, key=lambda r: -r["size"])[:24]:
        L.append(f"## {r['module']}")
        L.append("")
        picks = [n for n in r["notable"] if len(n["s"]) >= 8][:60]
        for n in picks:
            L.append(f"- `{n['s'][:180]}`")
        L.append("")
    (OUT / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {len(rows)} module string dumps -> {OUT}")


if __name__ == "__main__":
    main()
