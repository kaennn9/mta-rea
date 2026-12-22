#!/usr/bin/env python3
"""
30-reduce.py — reduce one WPR/ETW capture + polled snapshots into a queryable timeline.

Input : trace/<tag>/etw.xml   (tracerpt -of XML of etw.etl)
        trace/<tag>/snapshots/*.jsonl  (WMI poll of the live tree, ground truth for seeds)
Output: trace/<tag>/reduced/
          processes.csv   Process Start/End for the target tree
          images.csv      image (EXE/DLL) load/unload in order, base + size
          files.csv       FileIo Create (every open, full NT path) and Close
          registry.csv    registry open/query/set with resolved key path
          network.csv     kernel TCP/UDP events + polled TCP table
          handles.csv     named kernel objects created by the target
          paths.csv       distinct file paths: opens, first/last seen
          keys.csv        distinct registry keys: op counts
          summary.json    counts + top tables

Single pass. The target PID set starts from the polled snapshots and grows as
Process-Start events link children (parent always starts before child).
"""
from __future__ import annotations

import csv
import ipaddress
import json
import struct
import sys
import time
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(r"C:\Users\Administrator\Desktop\855\mta-rea")


def ln(tag: str) -> str:
    return tag.split("}")[-1]


def seed_pids(trace: Path):
    seeds = set()
    for fn in ("processes.jsonl", "modules.jsonl"):
        p = trace / "snapshots" / fn
        if not p.exists():
            continue
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                o = json.loads(line)
            except json.JSONDecodeError:
                continue
            if o.get("pid"):
                try:
                    pid = int(o["pid"])
                except (TypeError, ValueError):
                    continue
                nm = (o.get("name") or "").lower()
                # snapshot was a regex sweep of the process list; keep only the MTA family
                if nm in ("multi theft auto.exe", "gta_sa.exe", "wow64_helper.exe", "gta_sa")\
                        or (o.get("exe") and ("mta san andreas" in o["exe"].lower() or "mta-rea" in o["exe"].lower())):
                    seeds.add(pid)
    return seeds


def decode_net(payload_hex: str):
    try:
        b = bytes.fromhex(payload_hex)
    except ValueError:
        return {}
    if len(b) < 12:
        return {}
    pid, size = struct.unpack_from("<II", b, 0)
    out = {"pid": pid, "bytes": size}
    if len(b) >= 20:
        # kernel network payloads carry addresses and ports in network byte order:
        # daddr[4] saddr[4] dport[2] sport[2] at offsets 8..20
        out["a1"] = ipaddress.IPv4Address(bytes(b[8:12])).compressed
        out["a2"] = ipaddress.IPv4Address(bytes(b[12:16])).compressed
        out["p1"] = struct.unpack_from(">H", b, 16)[0]
        out["p2"] = struct.unpack_from(">H", b, 18)[0]
    return out


def reduce(trace: Path, drop_xml: bool = False):
    out = trace / "reduced"
    out.mkdir(parents=True, exist_ok=True)
    xmlp = trace / "etw.xml"
    if not xmlp.exists():
        raise SystemExit(f"missing {xmlp}")
    size_mb = xmlp.stat().st_size / (1 << 20)
    print(f"etw.xml {size_mb:,.0f} MB")

    target = seed_pids(trace)
    print(f"seed pids from snapshots: {sorted(target)}")
    known = {}  # pid -> (image, cmdline, ppid, ts)

    processes, images, files, registry, network, handles = [], [], [], [], [], []
    key_handle_to_path = {}
    file_obj_to_path = {}
    n = 0
    t0 = time.time()

    for _, el in ET.iterparse(xmlp, events=("end",)):
        if ln(el.tag) != "Event":
            continue
        n += 1
        if n % 400000 == 0:
            print(f"  {n:,} events  {time.time()-t0:,.0f}s  target_pids={len(target)} files={len(files):,}", flush=True)

        name = op = prov = None
        ts = ""
        ep = et = ""
        data = {}
        payload = None
        for ch in el:
            t = ln(ch.tag)
            if t == "RenderingInfo":
                for x in ch:
                    k = ln(x.tag)
                    if k == "EventName":
                        name = x.text
                    elif k == "Opcode":
                        op = x.text
                    elif k == "Provider":
                        prov = x.text
            elif t == "EventData":
                for x in ch:
                    data[x.get("Name")] = (x.text or "").strip()
            elif t == "ProcessingErrorData":
                for x in ch:
                    if ln(x.tag) == "EventPayload":
                        payload = (x.text or "").strip()
            elif t == "System":
                for x in ch:
                    k = ln(x.tag)
                    if k == "Execution":
                        ep, et = x.get("ProcessID", "0"), x.get("ThreadID", "0")
                    elif k == "TimeCreated":
                        st = x.get("SystemTime", "")
                        ts = st[11:23] if len(st) >= 23 else st
        el.clear()

        if prov != "MSNT_SystemTrace" or not name:
            continue

        if name == "Process":
            if op == "Start":
                try:
                    pid = int(data.get("ProcessId", "0"), 16)
                    ppid = int(data.get("ParentId", "0"), 16)
                except ValueError:
                    continue
                img = data.get("ImageFileName", "")
                cmd = data.get("CommandLine", "")
                known[pid] = (img, cmd, ppid, ts)
                if ppid in target or pid in target:
                    target.add(pid)
                    processes.append({"ts": ts, "event": "Start", "pid": pid, "ppid": ppid,
                                      "image": img, "cmdline": cmd})
            elif op == "End" and ep.isdigit() and int(ep) in target:
                processes.append({"ts": ts, "event": "End", "pid": ep,
                                  "ppid": -(1), "image": data.get("ImageFileName", ""),
                                  "cmdline": data.get("CommandLine", ""),
                                  "exit": data.get("ExitStatus", "")})
            continue

        # TcpIp/UdpIp events carry Execution.ProcessID = 0xFFFFFFFF; the owning pid sits in the
        # ProcessingErrorData.EventPayload (offset 0, little-endian u32). Decode before the pid gate.
        if name in ("TcpIp", "UdpIp") and payload:
            d = decode_net(payload)
            network.append({"ts": ts, "src": "etw", "event": f"{name}.{op}",
                            "pid": d.get("pid", ""),
                            "a1": d.get("a1", ""), "a2": d.get("a2", ""),
                            "p1": d.get("p1", ""), "p2": d.get("p2", ""),
                            "bytes": d.get("bytes", "")})
            continue

        try:
            pid = int(ep)
        except ValueError:
            pid = -1
        if pid not in target:
            continue

        if name == "Image":
            if op in ("Load", "UnLoad"):
                images.append({"ts": ts, "event": op, "pid": ep,
                               "file": data.get("FileName", ""),
                               "base": data.get("ImageBase", ""), "size": data.get("ImageSize", ""),
                               "timestamp": data.get("TimeDateStamp", "")})
            continue

        if name == "FileIo":
            if op == "Create":
                p = data.get("OpenPath", "")
                fo = data.get("FileObject", "")
                if fo:
                    file_obj_to_path[fo] = p
                files.append({"ts": ts, "event": "Create", "pid": ep, "path": p,
                              "file_object": fo,
                              "create_options": data.get("CreateOptions", ""),
                              "attributes": data.get("FileAttributes", ""),
                              "share": data.get("ShareAccess", "")})
            elif op == "Close":
                fo = data.get("FileObject", "")
                files.append({"ts": ts, "event": "Close", "pid": ep,
                              "path": file_obj_to_path.pop(fo, ""), "file_object": fo,
                              "create_options": "", "attributes": "", "share": ""})
            continue

        if name == "Registry":
            kh = data.get("KeyHandle", "")
            if op == "Open":
                if kh:
                    key_handle_to_path[kh] = data.get("KeyName", "")
                continue
            if op == "Close":
                continue
            registry.append({"ts": ts, "event": op, "pid": ep,
                             "key": key_handle_to_path.get(kh, ""), "leaf": data.get("KeyName", ""),
                             "status": data.get("Status", ""), "data": data.get("Data", "")})
            continue

        if name == "Object" and op == "CreateHandle":
            on = data.get("ObjectName", "")
            if on:
                handles.append({"ts": ts, "pid": ep, "type": data.get("ObjectType", ""),
                                "name": on, "handle": data.get("Handle", "")})
            continue

    tcpf = trace / "snapshots" / "tcp.jsonl"
    if tcpf.exists():
        for line in tcpf.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                o = json.loads(line)
            except json.JSONDecodeError:
                continue
            network.append({"ts": o.get("t", "")[11:23], "src": "poll", "event": o.get("state", ""),
                            "pid": o.get("pid", ""), "a1": o.get("local", ""), "a2": o.get("remote", ""),
                            "p1": "", "p2": "", "bytes": ""})

    def dump(rows, fn, cols):
        p = out / fn
        with p.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        print(f"  {fn}: {len(rows):,}")

    dump(processes, "processes.csv", ["ts", "event", "pid", "ppid", "image", "cmdline", "exit"])
    dump(images, "images.csv", ["ts", "event", "pid", "file", "base", "size", "timestamp"])
    dump(files, "files.csv", ["ts", "event", "pid", "path", "file_object", "create_options", "attributes", "share"])
    dump(registry, "registry.csv", ["ts", "event", "pid", "key", "leaf", "status", "data"])
    dump(network, "network.csv", ["ts", "src", "event", "pid", "a1", "a2", "p1", "p2", "bytes"])
    dump(handles, "handles.csv", ["ts", "pid", "type", "name", "handle"])

    pc = Counter()
    first, last = {}, {}
    for r in files:
        if r["event"] != "Create" or not r["path"]:
            continue
        p = r["path"]
        pc[p] += 1
        first.setdefault(p, r["ts"])
        last[p] = r["ts"]
    with (out / "paths.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["path", "opens", "first_seen", "last_seen"])
        for p, k in pc.most_common():
            w.writerow([p, k, first.get(p, ""), last.get(p, "")])

    kc = Counter()
    for r in registry:
        if r["key"]:
            kc[r["key"]] += 1
    with (out / "keys.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["key", "ops"])
        for k, v in kc.most_common():
            w.writerow([k, v])

    summary = {
        "events_scanned": n,
        "elapsed_s": round(time.time() - t0),
        "target_pids": sorted(target),
        "known_processes": {str(k): v for k, v in known.items() if k in target},
        "process_rows": len(processes),
        "image_loads": len([r for r in images if r["event"] == "Load"]),
        "distinct_images": len({r["file"] for r in images}),
        "file_paths": len(pc),
        "file_open_events": sum(pc.values()),
        "registry_keys": len(kc),
        "registry_ops": len(registry),
        "named_handles": len(handles),
        "network_rows": len(network),
        "top_paths": pc.most_common(80),
        "top_keys": kc.most_common(50),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(f"  summary.json  pids={len(target)} images={summary['image_loads']} "
          f"paths={len(pc)} keys={len(kc)} net={len(network)}")

    if drop_xml:
        xmlp.unlink()
        print("  dropped etw.xml (kept etw.etl)")
    return summary


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "launch01"
    drop = "--drop-xml" in sys.argv
    trace = ROOT / "trace" / tag
    print(f"reducing {trace}")
    reduce(trace, drop_xml=drop)


if __name__ == "__main__":
    main()
