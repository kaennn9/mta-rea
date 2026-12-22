#!/usr/bin/env python3
"""
60-pathmap.py — turn the reduced trace into the path map: who opened what, when, in what order.

Reads  trace/<tag>/reduced/{processes,images,files,registry,network,handles}.csv
       trace/<tag>/snapshots/*.jsonl
Writes trace/<tag>/analysis/pathmap.md   readable map
       trace/<tag>/analysis/pathmap.json machine copy
       trace/<tag>/analysis/timeline.csv one ordered event stream (ts, pid, proc, kind, action, detail)
       trace/<tag>/analysis/files_by_proc.md
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(r"C:\Users\Administrator\Desktop\855\mta-rea")


def load(path: Path):
    if not path.exists() or path.stat().st_size == 0:
        return []
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))


def norm(p: str) -> str:
    p = p.replace("\\Device\\HarddiskVolume3", "C:")
    p = p.replace("\\??\\", "").replace("\\SystemRoot", "C:\\Windows")
    return p


def category(p: str) -> str:
    q = p.lower()
    if not q:
        return "other"
    if "\\mta-rea\\target" in q or "mta san andreas 1.6" in q:
        if "\\gta_sa" in q or "\\gta_san_andreas" in q:
            return "GTA:SA install"
        return "MTA install"
    if q.startswith("c:\\windows"):
        return "Windows system"
    if q.startswith("c:\\users\\") and ("\\appdata\\local\\temp" in q or q.endswith("\\temp")):
        return "Temp"
    if q.startswith("c:\\users\\"):
        return "User profile"
    if q.startswith("c:\\program files"):
        return "Program Files"
    if q.startswith("\\device\\") or q.startswith("\\??\\"):
        return "device/pipe"
    return "other"


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "launch01"
    trace = ROOT / "trace" / tag
    red = trace / "reduced"
    out = trace / "analysis"
    out.mkdir(parents=True, exist_ok=True)

    procs = load(red / "processes.csv")
    images = load(red / "images.csv")
    files = load(red / "files.csv")
    reg = load(red / "registry.csv")
    net = load(red / "network.csv")
    handles = load(red / "handles.csv")

    # process identity: prefer the Start event with command line
    pmap = {}
    for r in procs:
        if r["event"] == "Start" and r["pid"]:
            pmap[r["pid"]] = r
    # snapshot processes as backup (includes Exe/CommandLine from WMI)
    snap = trace / "snapshots" / "processes.jsonl"
    if snap.exists():
        for line in snap.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                o = json.loads(line)
            except Exception:
                continue
            pid = str(o.get("pid", ""))
            if pid and pid not in pmap:
                pmap[pid] = {"pid": pid, "ppid": str(o.get("ppid", "")), "image": o.get("name", ""),
                             "cmdline": o.get("cmd", ""), "ts": o.get("t", ""), "event": "snapshot"}

    def pname(pid: str) -> str:
        r = pmap.get(str(pid))
        return r.get("image", "") if r else ""

    # ---- timeline -------------------------------------------------------
    timeline = []
    for r in procs:
        if r["event"] in ("Start", "End"):
            timeline.append((r["ts"], r["pid"], pname(r["pid"]), "process", r["event"],
                             f'{r.get("image","")} {r.get("cmdline","")}'.strip()))
    for r in images:
        if r["event"] == "Load":
            timeline.append((r["ts"], r["pid"], pname(r["pid"]), "image", "load", norm(r["file"])))
    for r in files:
        if r["event"] == "Create":
            timeline.append((r["ts"], r["pid"], pname(r["pid"]), "file", "open", norm(r["path"])))
    for r in reg:
        timeline.append((r["ts"], r["pid"], pname(r["pid"]), "registry", r["event"],
                         r["key"] + ("\\" + r["leaf"] if r["leaf"] else "")))
    for r in handles:
        timeline.append((r["ts"], r["pid"], pname(r["pid"]), "handle", "create",
                         f'{r.get("type","")}:{r.get("name","")}'))
    if net:
        for r in net:
            if r.get("src") == "etw":
                timeline.append((r["ts"], r["pid"], pname(r["pid"]), "network", r["event"],
                                 f'{r.get("a1","")}:{r.get("p1","")} -> {r.get("a2","")}:{r.get("p2","")} size={r.get("bytes","")}'))
            else:
                timeline.append((r["ts"], r["pid"], pname(r["pid"]), "socket", r["event"],
                                 f'{r.get("a1","")} -> {r.get("a2","")}'))
    timeline.sort(key=lambda x: x[0])
    with (out / "timeline.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ts", "pid", "process", "kind", "action", "detail"])
        w.writerows(timeline)

    # ---- files by process ----------------------------------------------
    by_proc_paths = defaultdict(lambda: defaultdict(int))
    path_procs = defaultdict(set)
    path_first = {}
    for r in files:
        if r["event"] != "Create":
            continue
        p = norm(r["path"])
        if not p:
            continue
        by_proc_paths[r["pid"]][p] += 1
        path_procs[p].add(r["pid"])
        path_first.setdefault(p, r["ts"])

    cat_counts = Counter(category(p) for p in path_procs)

    # ---- markdown ------------------------------------------------------
    L = []
    L.append(f"# Path map — trace `{tag}`")
    L.append("")
    L.append(f"events in timeline: {len(timeline):,}")
    L.append("")
    L.append("## Processes")
    L.append("")
    L.append("| pid | ppid | image | command line |")
    L.append("| ---: | ---: | --- | --- |")
    for pid, r in sorted(pmap.items(), key=lambda kv: int(kv[0]) if kv[0].isdigit() else 0):
        L.append(f"| {pid} | {r.get('ppid','')} | {r.get('image','')} | `{(r.get('cmdline') or '')[:220]}` |")
    L.append("")
    L.append("## Modules loaded per process (in load order)")
    L.append("")
    mods_by_pid = defaultdict(list)
    for r in images:
        if r["event"] == "Load":
            mods_by_pid[r["pid"]].append((r["ts"], norm(r["file"])))
    for pid in sorted(mods_by_pid, key=lambda x: int(x) if x.isdigit() else 0):
        seen = []
        for ts, f in mods_by_pid[pid]:
            b = f.split("\\")[-1].lower()
            if b and b not in seen:
                seen.append(b)
        L.append(f"### pid {pid} ({pname(pid)}) — {len(seen)} distinct images")
        L.append("")
        L.append(", ".join(seen))
        L.append("")
    L.append("## Files opened — summary by area")
    L.append("")
    for c, n in cat_counts.most_common():
        L.append(f"- {c}: {n}")
    L.append("")
    L.append("## Every file path opened (distinct, ordered by first open)")
    L.append("")
    L.append("| first seen | area | opens | process(es) | path |")
    L.append("| --- | --- | ---: | --- | --- |")
    order = sorted(path_first, key=lambda p: path_first[p])
    for p in order:
        procs_s = ", ".join(sorted({pname(x) or x for x in path_procs[p]}))
        opens = sum(by_proc_paths[x][p] for x in by_proc_paths)
        L.append(f"| {path_first[p]} | {category(p)} | {opens} | {procs_s} | `{p}` |")
    L.append("")
    L.append("## Registry")
    L.append("")
    kc = Counter((r["key"], r["event"]) for r in reg if r["key"])
    for (k, e), n in kc.most_common(200):
        L.append(f"- {e} x{n}: `{k}`")
    L.append("")
    L.append("## Network")
    L.append("")
    if net:
        nc = Counter()
        for r in net:
            if r.get("src") == "etw":
                nc[("etw", r["event"], r.get("a1", ""), r.get("a2", ""), r.get("p2", ""))] += 1
            else:
                nc[("poll", r["event"], r.get("a1", ""), r.get("a2", ""), "")] += 1
        for k, n in nc.most_common(60):
            L.append(f"- {k} x{n}")
    else:
        L.append("- none observed")
    L.append("")
    L.append("## Named handles (object types)")
    L.append("")
    hc = Counter((h["type"], h["name"].split("\\")[0] if h["name"] else "") for h in handles)
    for (t, pre), n in hc.most_common(40):
        L.append(f"- type {t} prefix `{pre}` x{n}")
    L.append("")

    (out / "pathmap.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    payload = {
        "tag": tag, "timeline_events": len(timeline),
        "processes": pmap,
        "modules_by_pid": {k: [f for _, f in v] for k, v in mods_by_pid.items()},
        "files_first_seen": path_first,
        "paths": sorted(path_procs),
        "areas": cat_counts.most_common(),
        "registry": [f"{r['event']} {r['key']}" for r in reg][:2000],
        "network_rows": len(net),
    }
    (out / "pathmap.json").write_text(json.dumps(payload, indent=1), encoding="utf-8")

    # files by proc (full, unfiltered)
    with (out / "files_by_proc.md").open("w", encoding="utf-8") as f:
        for pid in sorted(by_proc_paths, key=lambda x: int(x) if x.isdigit() else 0):
            f.write(f"## pid {pid} ({pname(pid)})\n\n")
            for p, n in sorted(by_proc_paths[pid].items()):
                f.write(f"- x{n} `{p}`\n")
            f.write("\n")

    print(f"timeline {len(timeline):,} events; processes {len(pmap)}; paths {len(path_procs)}; "
          f"modules {sum(1 for r in images if r['event']=='Load')}")
    print(f"wrote {out / 'pathmap.md'}")


if __name__ == "__main__":
    main()
