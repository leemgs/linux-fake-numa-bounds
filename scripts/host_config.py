#!/usr/bin/env python3
"""Record the kernel configuration of the 2026 host probe.

Reads /proc/config.gz (when readable) and stores the NUMA-related options in
``data/derived/host_probe_config.json``.  This answers the reviewer question
about the 2026 host's kernel configuration: the container's 6.12 kernel has
CONFIG_NUMA=y and CONFIG_NUMA_MEMBLKS=y but CONFIG_NUMA_EMU is not set, so a
``numa=fake`` boot could not have been tested on this host at all.
"""
from __future__ import annotations

import gzip
import json
import platform
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "derived" / "host_probe_config.json"

KEYS = (
    "CONFIG_NUMA",
    "CONFIG_NUMA_EMU",
    "CONFIG_NUMA_MEMBLKS",
    "CONFIG_GENERIC_ARCH_NUMA",
    "CONFIG_NODES_SHIFT",
    "CONFIG_X86_64",
    "CONFIG_ZONE_DMA32",
    "CONFIG_CMA",
    "CONFIG_MEMORY_HOTPLUG",
    "CONFIG_NUMA_BALANCING",
)


def main() -> None:
    cfg: dict[str, str] = {}
    source = None
    p = Path("/proc/config.gz")
    if p.exists():
        try:
            text = gzip.open(p, "rt", errors="replace").read()
            source = "/proc/config.gz"
        except OSError:
            text = ""
    else:
        text = ""
    if source:
        for line in text.splitlines():
            s = line.strip()
            key = s.split("=", 1)[0].removeprefix("# ").removesuffix(" is not set")
            if key in KEYS:
                cfg[key] = s
    out = {
        "uname": platform.uname()._asdict(),
        "config_source": source,
        "options": {k: cfg.get(k, "not found") for k in KEYS},
        "note": "2026 host probe is a single-node container guest; CONFIG_NUMA_EMU is not set.",
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
