#!/usr/bin/env python3
"""
10-inventory.py — static inventory of the MTA:SA client tree.

Emits artifacts/inventory.json (machine ledger) and artifacts/inventory.md (readable table).
Every field is read from the file itself; nothing is inferred from a filename.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import struct
import sys
from datetime import datetime, timezone
from pathlib import Path

import pefile

ROOT = Path(r"C:\Users\Administrator\Desktop\855\mta-rea")
ART = ROOT / "artifacts"
ART.mkdir(parents=True, exist_ok=True)

# target dir = argv[1], label = argv[2] (used for output filenames)
TARGET = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "target"
LABEL = sys.argv[2] if len(sys.argv) > 2 else "target"

TEXT_EXT = {
    ".lua", ".txt", ".xml", ".cfg", ".ini", ".json", ".html", ".css", ".js",
    ".md", ".log", ".bat", ".cmd", ".ps1", ".yml", ".yaml", ".toml", ".csv",
}


def sha256_of(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def md5_of(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def entropy(data: bytes) -> float:
    if not data:
        return 0.0
    counts = [0] * 256
    for b in data:
        counts[b] += 1
    n = len(data)
    acc = 0.0
    for c in counts:
        if c:
            p = c / n
            acc -= p * math.log2(p)
    return round(acc, 3)


MACHINE = {
    0x014C: "i386", 0x8664: "x64", 0x01C0: "arm", 0x01C4: "armv7",
    0xAA64: "arm64", 0x0200: "ia64",
}
SUBSYSTEM = {
    1: "native", 2: "gui", 3: "cui", 9: "win-ce", 10: "efi",
}


def pe_report(path: Path) -> dict | None:
    try:
        pe = pefile.PE(str(path), fast_load=False)
    except Exception as exc:  # noqa: BLE001 - any parse failure is data
        return {"parse_error": f"{type(exc).__name__}: {exc}"}

    info: dict = {
        "machine": MACHINE.get(pe.FILE_HEADER.Machine, hex(pe.FILE_HEADER.Machine)),
        "characteristics": hex(pe.FILE_HEADER.Characteristics),
        "subsystem": SUBSYSTEM.get(
            pe.OPTIONAL_HEADER.Subsystem, str(pe.OPTIONAL_HEADER.Subsystem)
        ),
        "image_base": hex(pe.OPTIONAL_HEADER.ImageBase),
        "entry_point_rva": hex(pe.OPTIONAL_HEADER.AddressOfEntryPoint),
        "dll": bool(pe.FILE_HEADER.Characteristics & 0x2000),
        "compile_time_utc": datetime.fromtimestamp(
            pe.FILE_HEADER.TimeDateStamp, tz=timezone.utc
        ).isoformat(),
        "linker": "%d.%d" % (pe.OPTIONAL_HEADER.MajorLinkerVersion,
                             pe.OPTIONAL_HEADER.MinorLinkerVersion),
        "dll_characteristics": hex(pe.OPTIONAL_HEADER.DllCharacteristics),
        "is_dotnet": False,
        "sections": [],
        "imports": {},
        "delay_imports": {},
        "exports": [],
        "tls_callbacks": 0,
    }

    for s in pe.sections:
        raw = s.get_data()
        info["sections"].append({
            "name": s.Name.rstrip(b"\x00").decode("latin-1"),
            "vaddr": hex(s.VirtualAddress),
            "vsize": s.Misc_VirtualSize,
            "rawsize": s.SizeOfRawData,
            "entropy": entropy(raw),
            "md5": md5_of(raw),
            "characteristics": hex(s.Characteristics),
        })

    if hasattr(pe, "DIRECTORY_ENTRY_IMPORT"):
        for entry in pe.DIRECTORY_ENTRY_IMPORT:
            name = entry.dll.decode("latin-1", "replace")
            funcs = []
            for imp in entry.imports:
                funcs.append(imp.name.decode("latin-1", "replace")
                             if imp.name else f"ord#{imp.ordinal}")
            info["imports"][name] = funcs

    if hasattr(pe, "DIRECTORY_ENTRY_DELAY_IMPORT"):
        for entry in pe.DIRECTORY_ENTRY_DELAY_IMPORT:
            name = entry.dll.decode("latin-1", "replace")
            info["delay_imports"][name] = [
                (i.name.decode("latin-1", "replace") if i.name else f"ord#{i.ordinal}")
                for i in entry.imports
            ]

    if hasattr(pe, "DIRECTORY_ENTRY_EXPORT") and pe.DIRECTORY_ENTRY_EXPORT:
        for exp in pe.DIRECTORY_ENTRY_EXPORT.symbols:
            info["exports"].append({
                "ordinal": exp.ordinal,
                "rva": hex(exp.address),
                "name": exp.name.decode("latin-1", "replace") if exp.name else None,
                "forwarder": exp.forwarder.decode("latin-1", "replace") if exp.forwarder else None,
            })

    if hasattr(pe, "DIRECTORY_ENTRY_TLS") and pe.DIRECTORY_ENTRY_TLS:
        cbs = pe.DIRECTORY_ENTRY_TLS.struct.AddressOfCallBacks
        count = 0
        if cbs:
            va = cbs - pe.OPTIONAL_HEADER.ImageBase
            try:
                while True:
                    ptr = struct.unpack("<I", pe.get_data(va + count * 4, 4))[0]
                    if not ptr:
                        break
                    count += 1
                    if count > 64:
                        break
            except Exception:  # noqa: BLE001
                pass
        info["tls_callbacks"] = count

    try:
        info["is_dotnet"] = bool(pe.OPTIONAL_HEADER.DATA_DIRECTORY[14].VirtualAddress)
    except Exception:  # noqa: BLE001
        pass

    try:
        info["version"] = {
            "FileVersion": pe.FileInfo[0][0].StringTable[0].entries.get(b"FileVersion", b"").decode("latin-1", "replace"),
            "ProductName": pe.FileInfo[0][0].StringTable[0].entries.get(b"ProductName", b"").decode("latin-1", "replace"),
            "OriginalFilename": pe.FileInfo[0][0].StringTable[0].entries.get(b"OriginalFilename", b"").decode("latin-1", "replace"),
            "CompanyName": pe.FileInfo[0][0].StringTable[0].entries.get(b"CompanyName", b"").decode("latin-1", "replace"),
        }
    except Exception:  # noqa: BLE001
        info["version"] = {}

    pe.close()
    return info


def kind_of(path: Path) -> str:
    with path.open("rb") as f:
        head = f.read(16)
    if head[:2] == b"MZ":
        return "PE"
    if head[:4] == b"\x7fELF":
        return "ELF"
    if head[:4] == b"PK\x03\x04":
        return "ZIP"
    if head[:5] == b"<?xml" or head[:1] == b"<":
        return "XML/HTML"
    if path.suffix.lower() in TEXT_EXT:
        return "text"
    printable = sum(1 for b in head if 32 <= b < 127 or b in (9, 10, 13))
    return "text" if printable >= len(head) - 1 else "binary"


def main() -> int:
    if not TARGET.exists():
        print(f"target missing: {TARGET}", file=sys.stderr)
        return 2

    records = []
    files = sorted(p for p in TARGET.rglob("*") if p.is_file())
    print(f"inventorying {len(files)} files under {TARGET}")

    for i, path in enumerate(files, 1):
        rel = str(path.relative_to(TARGET)).replace("\\", "/")
        rec = {
            "path": rel,
            "size": path.stat().st_size,
            "sha256": sha256_of(path),
            "kind": kind_of(path),
        }
        if rec["kind"] == "PE":
            rec["pe"] = pe_report(path)
        records.append(rec)
        if i % 50 == 0 or i == len(files):
            print(f"  {i}/{len(files)}")

    out = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "target_root": str(TARGET),
        "file_count": len(records),
        "total_bytes": sum(r["size"] for r in records),
        "files": records,
    }
    (ART / "inventory.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

    # readable digest
    lines = [
        "# Static inventory — MTA:SA client tree",
        "",
        f"generated: {out['generated_utc']}",
        f"files: {out['file_count']}  bytes: {out['total_bytes']:,}",
        "",
        "| path | size | kind | machine | subsystem | dll | imports | exports | sha256[:16] |",
        "| --- | ---: | --- | --- | --- | --- | ---: | ---: | --- |",
    ]
    for r in records:
        pe = r.get("pe") or {}
        lines.append(
            "| {path} | {size:,} | {kind} | {machine} | {subsystem} | {dll} | {imp} | {exp} | {sha} |".format(
                path=r["path"],
                size=r["size"],
                kind=r["kind"],
                machine=pe.get("machine", ""),
                subsystem=pe.get("subsystem", ""),
                dll="yes" if pe.get("dll") else ("no" if pe else ""),
                imp=len(pe.get("imports", {})) if pe else "",
                exp=len(pe.get("exports", [])) if pe else "",
                sha=r["sha256"][:16],
            )
        )
    (ART / "inventory.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"wrote {ART / 'inventory.json'}")
    print(f"wrote {ART / 'inventory.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
