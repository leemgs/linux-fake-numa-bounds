#!/usr/bin/env python3
"""Host verification on the current Linux machine (2026).

This is NOT a NUMA/ARM measurement.  It records what the host that ran the
2026 re-analysis actually exposes (CPU, memory limit, NUMA node sysfs,
mems_allowed) and runs a small first-touch page-fault / streaming-read
baseline so that the same pipeline can be re-run unchanged on an embedded
board.  The result is used in the letter only to state the limits of
reproducing multi-node NUMA behaviour on this host.

Outputs: data/derived/host_probe.json
"""
from __future__ import annotations

import json
import mmap
import os
import platform
import statistics
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "derived"
OUT.mkdir(parents=True, exist_ok=True)

MB = 1 << 20
PAGE = 4096


def read_text(path: str) -> str | None:
    try:
        return Path(path).read_text().strip()
    except OSError:
        return None


def meminfo() -> dict[str, int]:
    out = {}
    t = read_text("/proc/meminfo") or ""
    for line in t.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1].isdigit():
            out[parts[0].rstrip(":")] = int(parts[1])
    return out


def host_facts() -> dict:
    status = read_text("/proc/self/status") or ""
    mems = None
    cpus_allowed = None
    for line in status.splitlines():
        if line.startswith("Mems_allowed_list:"):
            mems = line.split(":", 1)[1].strip()
        if line.startswith("Cpus_allowed_list:"):
            cpus_allowed = line.split(":", 1)[1].strip()
    cpuinfo = read_text("/proc/cpuinfo") or ""
    models = sorted({l.split(":", 1)[1].strip() for l in cpuinfo.splitlines() if l.startswith("model name")})
    return {
        "uname": platform.uname()._asdict(),
        "python": platform.python_version(),
        "os_cpu_count": os.cpu_count(),
        "sched_getaffinity": sorted(os.sched_getaffinity(0)),
        "cpus_allowed_list": cpus_allowed,
        "mems_allowed_list": mems,
        "cpu_models": models,
        "cpu_nproc_from_proc": cpuinfo.count("processor\t:"),
        "meminfo_kb": {k: meminfo().get(k) for k in ("MemTotal", "MemAvailable", "HighTotal", "LowTotal")},
        "sys_devices_system_node_exists": Path("/sys/devices/system/node").exists(),
        "sys_devices_system_node_online": read_text("/sys/devices/system/node/online"),
        "sys_devices_system_node_possible": read_text("/sys/devices/system/node/possible"),
        "proc_self_numa_maps_exists": Path("/proc/self/numa_maps").exists(),
        "numa_balancing": read_text("/proc/sys/kernel/numa_balancing"),
        "thp_enabled": read_text("/sys/kernel/mm/transparent_hugepage/enabled"),
        "cgroup_cpu_max": read_text("/sys/fs/cgroup/cpu.max"),
        "cgroup_memory_max": read_text("/sys/fs/cgroup/memory.max"),
        "cgroup_memory_current": read_text("/sys/fs/cgroup/memory.current"),
    }


def first_touch_and_read(size_mb: int, repeats: int = 5) -> dict:
    """First-touch (one write per 4 KiB page) and streaming-read timing.

    A fresh anonymous mmap is created for every repeat so that pages are
    guaranteed not to be resident; numpy performs the strided write and the
    streaming reduction in C (no Python loop overhead in the timed region).
    """
    nbytes = size_mb * MB
    npages = nbytes // PAGE
    fault_s, read_s = [], []
    for _ in range(repeats):
        m = mmap.mmap(-1, nbytes)                       # anonymous, never touched
        a = np.frombuffer(m, dtype=np.float64)
        t0 = time.perf_counter()
        a[::512] = 1.0                                  # one 8-byte write every 4096 B
        t1 = time.perf_counter()
        total = float(a.sum())                          # streaming read (C loop)
        t2 = time.perf_counter()
        fault_s.append(t1 - t0)
        read_s.append(t2 - t1)
        assert total != 0.0
        del a
        m.close()
    med_fault = statistics.median(fault_s)
    med_read = statistics.median(read_s)
    return {
        "size_mb": size_mb,
        "pages": npages,
        "repeats": repeats,
        "first_touch_median_ms": round(med_fault * 1e3, 2),
        "first_touch_us_per_page": round(med_fault * 1e6 / npages, 2),
        "first_touch_ns_per_page": round(med_fault * 1e9 / npages),
        "first_touch_mb_per_s": round(size_mb / med_fault, 1),
        "stream_read_median_ms": round(med_read * 1e3, 2),
        "stream_read_gb_per_s": round(size_mb / 1024.0 / med_read, 2),
    }


def main() -> None:
    facts = host_facts()
    numa_maps_sample = (read_text("/proc/self/numa_maps") or "").splitlines()[:3]
    bench = [first_touch_and_read(s, repeats=5) for s in (16, 64, 256)]
    result = {
        "label": "2026 host verification (single-node UMA container; NOT ARM, NOT a NUMA-system measurement)",
        "facts": facts,
        "numa_maps_sample": numa_maps_sample,
        "first_touch_and_stream": bench,
    }
    (OUT / "host_probe.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(facts, indent=2, ensure_ascii=False))
    print(json.dumps(bench, indent=2))


if __name__ == "__main__":
    main()
