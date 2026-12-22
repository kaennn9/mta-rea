#!/usr/bin/env python3
"""
85-walkthrough.py — phase-by-phase, event-by-event walkthrough of trace launch01.

Reads trace/launch01/reduced/{processes,images,files,registry,network,handles}.csv
Writes walkthrough/WALKTHROUGH.md + walkthrough/walkthrough.json

Phases are derived from the process start times in the trace, not hand-typed:
  1. launcher boot      pid 5232 from Start until first child Start
  2. game start         gta_sa.exe pid 8484 until helper Start
  3. runtime + helper   until first child End
  4. teardown           remaining End events
"""
from __future__ import annotations

import csv
import json
from collections import OrderedDict
from pathlib import Path

ROOT = Path(r"C:\Users\Administrator\Desktop\855\mta-rea")
TRACE = ROOT / "trace" / "launch01"
RED = TRACE / "reduced"
OUT = ROOT / "walkthrough"

TREE_MARKERS = (
    "mta san andreas 1.6",
    "programdata\\mta san andreas all",
    "mta-rea\\target",
    "gta san andreas\\",
    "gta_sa\\",
)
MANAGED_DLLS = {
    "kernel32.dll", "user32.dll", "gdi32.dll", "ntdll.dll", "advapi32.dll", "ole32.dll", "oleaut32.dll",
    "shell32.dll", "shlwapi.dll", "msvcrt.dll", "ucrtbase.dll", "rpcrt4.dll", "combase.dll", "sechost.dll",
    "bcrypt.dll", "crypt32.dll", "winmm.dll", "ws2_32.dll", "imm32.dll", "setupapi.dll", "version.dll",
}


def norm(p: str) -> str:
    return (p or "").replace("\\Device\\HarddiskVolume3", "C:").replace("\\??\\", "")


def load(name):
    p = RED / name
    if not p.exists() or p.stat().st_size == 0:
        return []
    with p.open(encoding="utf-8", errors="replace", newline="") as f:
        return list(csv.DictReader(f))


def brief_path(p: str, keep_system=True) -> bool:
    q = p.lower()
    if not keep_system and ("\\windows\\" in q):
        return False
    if "\\device\\namedpipe\\" in q or q.startswith("\\device\\"):
        return False
    return True


def main():
    OUT.mkdir(exist_ok=True)
    procs = load("processes.csv")
    images = [r for r in load("images.csv") if r["event"] == "Load"]
    files = [r for r in load("files.csv") if r["event"] == "Create"]
    reg = [r for r in load("registry.csv") if r["event"] and r["event"] not in ("Close",)]
    net = load("network.csv")
    handles = load("handles.csv")

    # timeline (chronological, float seconds since 08:43:00)
    def sec(ts: str) -> float:
        try:
            h, m, s = ts.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
        except Exception:
            return 0.0

    starts = sorted([r for r in procs if r["event"] == "Start"], key=lambda r: sec(r["ts"]))
    ends = sorted([r for r in procs if r["event"] == "End"], key=lambda r: sec(r["ts"]))
    t1 = sec(starts[1]["ts"]) if len(starts) > 1 else 1e18
    t2 = sec(starts[2]["ts"]) if len(starts) > 2 else 1e18
    t3 = sec(ends[0]["ts"]) if ends else 1e18
    t4 = sec(ends[-1]["ts"]) if ends else 1e18
    phases = [
        ("1", f"Launcher boot — {starts[0]['image']} (pid {starts[0]['pid']})", sec(starts[0]["ts"]), t1),
        ("2", f"Game start — {starts[1]['image']} (pid {starts[1]['pid']})", t1, t2),
        ("3", f"Runtime + helper — {starts[2]['image']} (pid {starts[2]['pid']})", t2, t3),
        ("4", "Teardown", t3, t4 + 1),
    ]

    def in_phase(ts, ph):
        return ph[2] <= sec(ts) < ph[3]

    L = []
    A = L.append
    A("# Path-by-path walkthrough — MTA:SA 1.6 launch trace `launch01`")
    A("")
    A("Every row here comes from `trace/launch01/reduced/*.csv` (ETW kernel events, PIDs filtered to the "
      "MTA process tree). Source CSVs: `images.csv`, `files.csv`, `registry.csv`, `network.csv`, `processes.csv`.")
    A("")
    A("## Process tree")
    A("")
    A("| time | event | pid | ppid | image | command line | exit |")
    A("| --- | --- | ---: | ---: | --- | --- | ---: |")
    for r in sorted(procs, key=lambda r: (sec(r["ts"]), r["pid"])):
        A(f"| {r['ts']} | {r['event']} | {r['pid']} | {r['ppid']} | `{r['image']}` | `{r['cmdline']}` | {r.get('exit','')} |")
    A("")

    data = {"phases": [], "processes": procs}
    for num, title, lo, hi in phases:
        A(f"## Phase {num} — {title}")
        A(f"")
        A(f"Window: `{lo:.3f}` .. `{hi:.3f}` s (from process event timestamps)")
        A("")

        ph_imgs = [r for r in images if in_phase(r["ts"], (num, title, lo, hi))]
        # split system vs application
        def is_sys(p: str) -> bool:
            q = p.lower()
            return q.startswith("c:\\windows\\") or "\\microsoft\\windows defender\\" in q

        app_imgs = [r for r in ph_imgs if not is_sys(norm(r["file"]))]
        sys_imgs = [r for r in ph_imgs if is_sys(norm(r["file"]))]
        A(f"### {num}.1 Image loads ({len(ph_imgs)} total, {len(app_imgs)} non-Windows, {len(sys_imgs)} Windows)")
        A("")
        A("Non-Windows images in load order:")
        A("")
        A("```")
        for r in app_imgs:
            A(f"{r['ts']}  pid={r['pid']}  {norm(r['file'])}  base={r.get('base','')} size={r.get('size','')}")
        A("```")
        A("")
        # notable system images: network / graphics / input / wmi
        notable_sys = [r for r in sys_imgs if any(k in r["file"].lower() for k in (
            "ws2_32", "wininet", "dnsapi", "mswsock", "d3d9", "d3d10warp", "dxgi", "dinput8", "dsound",
            "xinput", "wbem", "wbemprox", "aml", "amsi", "dbghelp", "wer.dll", "dxcore", "dwrite"))]
        if notable_sys:
            A("Notable Windows modules (network / D3D / input / WMI / crash):")
            A("")
            A("```")
            for r in notable_sys:
                A(f"{r['ts']}  pid={r['pid']}  {r['file'].split(chr(92))[-1]}")
            A("```")
            A("")

        ph_files = [r for r in files if in_phase(r["ts"], (num, title, lo, hi))]
        A(f"### {num}.2 File opens ({len(ph_files)} Create events)")
        A("")
        if ph_files:
            # order-preserving dedupe
            seen = OrderedDict()
            for r in ph_files:
                p = norm(r["path"])
                if p not in seen:
                    seen[p] = r
            A("| time | pid | path |")
            A("| --- | ---: | --- |")
            for p, r in seen.items():
                A(f"| {r['ts']} | {r['pid']} | `{p}` |")
            A("")

        ph_reg = [r for r in reg if in_phase(r["ts"], (num, title, lo, hi))]
        # interesting keys: MTA / GTA specific + Software keys set/queried, skip noise from HKLM\\SYSTEM
        interesting = []
        seenk = OrderedDict()
        for r in ph_reg:
            k = r["key"] or ""
            q = k.lower()
            if any(x in q for x in ("multi theft auto", "mta san andreas", "gta_sa", "gta san andreas",
                                    "gta:sa", "rockstar games", "take-two", "cegui", "mta-rea")):
                key = (k, r["event"])
                if key not in seenk:
                    seenk[key] = r
                    interesting.append(r)
        A(f"### {num}.3 Registry ops ({len(ph_reg)} total, {len(interesting)} on MTA/GTA/CEGUI keys)")
        A("")
        if interesting:
            A("| time | pid | op | key | leaf/value | data |")
            A("| --- | ---: | --- | --- | --- | --- |")
            for r in interesting[:200]:
                A(f"| {r['ts']} | {r['pid']} | {r['event']} | `{r['key']}` | `{r.get('leaf','')}` | {r.get('data','')[:80]} |")
            A("")

        ph_net = [r for r in net if in_phase(r["ts"], (num, title, lo, hi))
                  and str(r.get("pid", "")) in {starts[0]["pid"], starts[1]["pid"], starts[2]["pid"]}]
        A(f"### {num}.4 Network events for tree PIDs ({len(ph_net)})")
        A("")
        if ph_net:
            A("| time | event | pid | a1 | a2 | p1 | p2 | bytes |")
            A("| --- | --- | ---: | --- | --- | ---: | ---: | ---: |")
            for r in ph_net[:200]:
                A(f"| {r['ts']} | {r['event']} | {r['pid']} | {r['a1']} | {r['a2']} | {r['p1']} | {r['p2']} | {r['bytes']} |")
            A("")

        data["phases"].append({
            "phase": num, "title": title, "window": [round(lo, 3), round(hi, 3)],
            "image_loads": len(ph_imgs), "app_images": [norm(r["file"]) for r in app_imgs],
            "file_creates": len(ph_files),
            "registry_ops": len(ph_reg), "interesting_keys": len(interesting),
            "network_rows": len(ph_net),
        })
        if num == "3":
            A("### 3.5 Named kernel objects created in this phase")
            A("")
            hp = [r for r in handles if in_phase(r["ts"], (num, title, lo, hi))]
            A(f"{len(hp)} named handles.")
            A("")
            for r in hp[:80]:
                A(f"- {r['ts']} pid={r['pid']} type={r['type']} name=`{r['name']}`")
            A("")

    (OUT / "WALKTHROUGH.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (OUT / "walkthrough.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    print(f"wrote WALKTHROUGH.md ({len(L):,} lines) and walkthrough.json")
    for p in data["phases"]:
        print(f"  phase {p['phase']}: loads={p['image_loads']} app={len(p['app_images'])} "
              f"files={p['file_creates']} reg={p['registry_ops']} keys={p['interesting_keys']} net={p['network_rows']}")


if __name__ == "__main__":
    main()
