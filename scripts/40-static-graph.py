#!/usr/bin/env python3
"""
40-static-graph.py — module dependency graph of the MTA:SA client tree from PE tables.

Reads  artifacts/inventory.json
Writes artifacts/module_graph.json   {module: {imports, imported_by, exports, delay_imports}}
       artifacts/module_graph.md     readable map (who loads whom, who exports what)

This is static structure only. Runtime order comes from the trace reducer.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"C:\Users\Administrator\Desktop\855\mta-rea")
ART = ROOT / "artifacts"


def base(name: str) -> str:
    return name.lower().replace("\\", "/").split("/")[-1]


def main() -> int:
    inv = json.loads((ART / "inventory.json").read_text(encoding="utf-8"))
    pese = [r for r in inv["files"] if r["kind"] == "PE" and "pe" in r and "parse_error" not in r["pe"]]

    modules = {}
    for r in pese:
        pe = r["pe"]
        modules[r["path"]] = {
            "size": r["size"],
            "sha256": r["sha256"],
            "dll": pe["dll"],
            "machine": pe["machine"],
            "imports": sorted(pe.get("imports", {}).keys()),
            "delay_imports": sorted(pe.get("delay_imports", {}).keys()),
            "export_count": len(pe.get("exports", [])),
            "exports": [e["name"] for e in pe.get("exports", []) if e["name"]][:400],
            "version": pe.get("version", {}).get("FileVersion", ""),
            "imported_by": [],
            "import_detail": pe.get("imports", {}),
        }

    # index by basename to link imports to modules in the tree
    by_base = defaultdict(list)
    for path in modules:
        by_base[base(path)].append(path)

    unresolved = defaultdict(set)
    for path, m in modules.items():
        for dep in set(m["imports"]) | set(m["delay_imports"]):
            b = base(dep)
            if b.endswith(".dll") is False:
                b = b + ".dll"
            hits = by_base.get(b, [])
            if hits:
                for h in hits:
                    if path not in modules[h]["imported_by"]:
                        modules[h]["imported_by"].append(path)
            else:
                unresolved[dep].add(path)

    graph = {
        "modules": modules,
        "external_imports": {k: sorted(v) for k, v in sorted(unresolved.items())},
    }
    (ART / "module_graph.json").write_text(json.dumps(graph, indent=1), encoding="utf-8")

    # readable
    L = [
        "# Static module graph — MTA:SA client tree",
        "",
        f"modules: {len(modules)}",
        "",
        "## Who loads whom (tree-internal edges)",
        "",
    ]
    for path in sorted(modules):
        m = modules[path]
        deps = [base(d) for d in m["imports"] + m["delay_imports"]]
        internal = [d for d in deps if base(d) in by_base or d.lower() in by_base]
        ext = [d for d in deps if d not in internal]
        L.append(f"### {path}")
        L.append(f"- size {m['size']:,}  dll={m['dll']}  {m['machine']}  version {m['version']}")
        if m["imported_by"]:
            L.append("- loaded by: " + ", ".join(sorted(m["imported_by"])))
        if internal:
            L.append("- imports (in tree): " + ", ".join(sorted(set(internal))))
        if ext:
            L.append("- imports (external): " + ", ".join(sorted(set(ext))[:40]) + (" ..." if len(set(ext)) > 40 else ""))
        if m["exports"]:
            L.append(f"- exports ({m['export_count']}): " + ", ".join(m["exports"][:40]) + (" ..." if m["export_count"] > 40 else ""))
        L.append("")

    (ART / "module_graph.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"modules={len(modules)} external_imports={len(unresolved)}")
    print("wrote module_graph.json / module_graph.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
