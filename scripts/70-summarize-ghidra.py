#!/usr/bin/env python3
"""
70-summarize-ghidra.py — roll the per-function Ghidra decompile trees into a digest.

Reads  ghidra/<module>/decompile-index.json + ghidra/<module>/functions/*.c
Writes artifacts/ghidra/<module>.json   stats, functions ranked by size,
                                         API calls seen in the decompiled C (header comment stripped)
       artifacts/ghidra/summary.md      table across all modules + per-module top functions

Skips modules whose decompile is still in flight (no index yet).
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(r"C:\Users\Administrator\Desktop\855\mta-rea")
GH = ROOT / "ghidra"
OUT = ROOT / "artifacts" / "ghidra"

CALL_RE = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]{2,})\s*\(")
STR_RE = re.compile(r'"((?:[^"\\\n]|\\.){4,})"')
# decompiler-generated names / C keywords: not API calls we care to rank
NOISE = re.compile(
    r"^(?:if|for|while|return|switch|case|sizeof|defined|FUN_|thunk_FUN_|SUB|CONCAT|SEXT|ZEXT|UNK|"
    r"undefined|int|char|uint|byte|undefined[0-9]|code|long|float|double|bool|void|do|else)$"
)


def strip_header(text: str) -> str:
    lines = text.split("\n")
    i = 0
    while i < len(lines) and (lines[i].startswith("//") or lines[i].strip() == ""):
        i += 1
    return "\n".join(lines[i:])


def summarize(name: str):
    d = GH / name
    idx_p = d / "decompile-index.json"
    if not idx_p.exists():
        return None
    idx = json.loads(idx_p.read_text(encoding="utf-8"))
    fns = idx.get("functions", [])
    written = [f for f in fns if f.get("status") == "written" and f.get("relative_path")]
    total_bytes = 0
    calls = Counter()
    strings = Counter()
    functions = []
    for f in written:
        fp = d / f["relative_path"]
        try:
            text = fp.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        total_bytes += len(text)
        body = strip_header(text)
        for m in CALL_RE.finditer(body):
            nm = m.group(1)
            if not NOISE.match(nm):
                calls[nm] += 1
        for m in STR_RE.finditer(body):
            s = m.group(1)
            if len(s) >= 5 and "\\n" not in s[:40]:
                strings[s[:200]] += 1
        span = 0
        for r in (f.get("body", {}) or {}).get("ranges", []) or []:
            try:
                span += int(r["end"], 16) - int(r["start"], 16)
            except (KeyError, ValueError, TypeError):
                pass
        functions.append({
            "address": f.get("address"), "name": f.get("name"),
            "span": span, "c_bytes": len(text), "path": f["relative_path"],
        })
    functions.sort(key=lambda x: -x["span"])
    return {
        "module": name,
        "functions_total": len(fns),
        "functions_written": len(written),
        "code_bytes_span": sum(x["span"] for x in functions),
        "c_text_bytes": total_bytes,
        "top_functions": functions[:60],
        "byte_histogram": _hist(functions),
        "top_calls": calls.most_common(100),
        "top_strings": [s for s, _ in strings.most_common(140)],
    }


def _hist(functions):
    buckets = [(0, 64), (64, 256), (256, 1024), (1024, 4096), (4096, 16384), (16384, 1 << 30)]
    out = []
    for lo, hi in buckets:
        out.append({"lo": lo, "hi": hi, "count": sum(1 for f in functions if lo <= f["span"] < hi)})
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for d in sorted(GH.iterdir()):
        if not d.is_dir():
            continue
        s = summarize(d.name)
        if not s:
            continue
        (OUT / f"{d.name}.json").write_text(json.dumps(s, indent=1), encoding="utf-8")
        rows.append(s)

    L = ["# Ghidra decompile digest — MTA:SA modules", ""]
    L.append("| module | functions (in index) | written | code bytes covered | C text bytes |")
    L.append("| --- | ---: | ---: | ---: | ---: |")
    for s in rows:
        L.append(f"| {s['module']} | {s['functions_total']:,} | {s['functions_written']:,} | "
                 f"{s['code_bytes_span']:,} | {s['c_text_bytes']:,} |")
    L.append("")
    for s in rows:
        L.append(f"## {s['module']}")
        L.append("")
        L.append("### Largest functions by address span")
        L.append("")
        L.append("| address | span (bytes) | C bytes | file |")
        L.append("| --- | ---: | ---: | --- |")
        for f in s["top_functions"][:20]:
            L.append(f"| {f['address']} | {f['span']:,} | {f['c_bytes']:,} | `{f['path']}` |")
        L.append("")
        L.append("### Most-called symbols in decompiled C")
        L.append("")
        L.append(", ".join(f"`{n}` x{c}" for n, c in s["top_calls"][:50]))
        L.append("")
        L.append("### Notable string literals")
        L.append("")
        for st in s["top_strings"][:45]:
            L.append(f"- `{st[:160]}`")
        L.append("")
    (OUT / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"summarized {len(rows)} modules -> {OUT / 'summary.md'}")
    for s in rows:
        print(f"  {s['module']:18s} fns={s['functions_written']:5d} code={s['code_bytes_span']/1024:8.0f} KB")


if __name__ == "__main__":
    main()
