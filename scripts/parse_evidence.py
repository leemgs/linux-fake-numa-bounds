#!/usr/bin/env python3
"""Parse the archived NUMA-emulation evidence into derived CSV/JSON tables.

Inputs (all from the author's own 2012 study archive, copied verbatim into
``evidence/``):

  evidence/benchmark-notes/benchmark-numa-emu-sparse-model-32bit-test-*.txt
      Three dated boot-test notes (2012-03-06, 2012-03-07, 2012-04-02).
  evidence/config/config-3.3.rc2-32bit-numa-emulator-20120223
  evidence/config/config-3.3.rc2-64bit-numa-emulator-20120209
  evidence/config/config-jarong-3.0.22-folio13-i5.txt
  evidence/config/dmesg_*.txt              (boot-config greps, despite the name)
  evidence/notes/numa-32bit-test-config-summary-20120223.txt
      The 32-bit NUMA-emulation session on an Intel i7-2600 (dmesg | grep
      Faking, numactl --hardware, numastat, /proc/meminfo, uname).
  evidence/runtime/{numactl,numastat,proc_meminfo,uname}.txt
      The 32-bit 8-node session on an AMD 5600+ (Linux 3.2.9, numa=fake=8).

Outputs (data/derived/):
  boot_matrix.csv
  config_compare.csv
  layout_3.3rc2_32bit_i7_2600_fake4.json
  layout_3.3rc2_64bit_i7_2600_fake4.json
  layout_3.2.9_32bit_amd5600_fake8.json
  numastat_3.3rc2_32bit_i7_2600_fake4.csv
  numastat_3.2.9_32bit_amd5600_fake8.csv
  summary.json

No number is typed in by hand except the 64-bit screenshot transcription, which
is kept in SCREENSHOT_64BIT_TRANSCRIPTION together with the source image name
and hash (see data/derived/screenshot_transcripts.md).
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "evidence"
OUT = ROOT / "data" / "derived"
OUT.mkdir(parents=True, exist_ok=True)

MB = 1 << 20

# ---------------------------------------------------------------------------
# 0. Inventory of the evidence files (path, bytes, sha256, lines)
# ---------------------------------------------------------------------------
def inventory() -> list[dict]:
    rows = []
    for p in sorted(EV.rglob("*")):
        if p.is_file():
            b = p.read_bytes()
            rows.append(
                {
                    "path": str(p.relative_to(ROOT)),
                    "bytes": len(b),
                    "lines": b.count(b"\n") + (0 if b.endswith(b"\n") or not b else 1),
                    "sha256": hashlib.sha256(b).hexdigest(),
                }
            )
    return rows


# ---------------------------------------------------------------------------
# 1. Boot matrix from the three dated benchmark notes
# ---------------------------------------------------------------------------
BLOCK_RE = re.compile(
    r"tester\s+(?P<tester>[^\r\n]+?)\s*\r?\n"
    r"model\s+(?P<machine>[^\r\n]+?)\s*\r?\n"
    r"CPU\s+(?P<cpu>[^\r\n]+?)\s*\r?\n"
    r"MEM\s+(?P<mem>[^\r\n]+?)\s*\r?\n"
    r"kernel\s+(?P<kernel>[^\r\n]+?)\s*\r?\n"
    r"dist\s+(?P<distro>[^\r\n]+?)\s*\r?\n"
    r"model\s+(?P<model>[^\r\n]+?)\s*\r?\n"
    r"result\s+(?P<result>[^\r\n]+(?:\r?\n\([^\r\n]+)?)",
    re.IGNORECASE,
)


def classify(result: str) -> str:
    r = result.lower()
    if "fail" in r:
        return "fail"
    if "numa" in result and ("미지원" in result or "동작은 안됨" in result):
        return "boot_no_numa"
    if "devices" in r:
        return "success_device_issue"
    if "success" in r or "ok" in r:
        return "success"
    return "other"


def parse_boot_matrix() -> list[dict]:
    rows = []
    for note in sorted((EV / "benchmark-notes").glob("benchmark-*.txt")):
        m = re.search(r"(20\d{6})", note.name)
        date = f"{m.group(1)[:4]}-{m.group(1)[4:6]}-{m.group(1)[6:]}"
        text = note.read_text(encoding="utf-8-sig", errors="replace")
        for blk in BLOCK_RE.finditer(text):
            d = blk.groupdict()
            rows.append(
                {
                    "date": date,
                    "source_file": str(note.relative_to(ROOT)),
                    "tester": d["tester"].strip(),
                    "machine": re.sub(r"\s+", " ", d["machine"]).strip(),
                    "cpu": re.sub(r"\s+", " ", d["cpu"]).strip(),
                    "mem": d["mem"].strip(),
                    "kernel": re.sub(r"\s+", " ", d["kernel"]).strip(),
                    "distro": re.sub(r"\s+", " ", d["distro"]).strip(),
                    "model": d["model"].strip(),
                    "result_raw": re.sub(r"\s+", " ", d["result"]).strip(),
                    "outcome": classify(d["result"]),
                }
            )
    return rows


# ---------------------------------------------------------------------------
# 2. Config comparison (32-bit vs 64-bit, plus the 3.2.9 32-bit config)
# ---------------------------------------------------------------------------
def parse_kconfig(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        m = re.match(r"^(CONFIG_[A-Z0-9_]+)=(.*)$", line)
        if m:
            out[m.group(1)] = m.group(2)
            continue
        m = re.match(r"^# (CONFIG_[A-Z0-9_]+) is not set$", line)
        if m:
            out[m.group(1)] = "n"
    return out


CONFIG_KEYS = [
    "CONFIG_X86_64",
    "CONFIG_X86_32",
    "CONFIG_SMP",
    "CONFIG_NR_CPUS",
    "CONFIG_NUMA",
    "CONFIG_NUMA_EMU",
    "CONFIG_NODES_SHIFT",
    "CONFIG_ACPI_NUMA",
    "CONFIG_USE_PERCPU_NUMA_NODE_ID",
    "CONFIG_DISCONTIGMEM",
    "CONFIG_SPARSEMEM",
    "CONFIG_SPARSEMEM_STATIC",
    "CONFIG_HIGHMEM",
    "CONFIG_HIGHMEM64G",
    "CONFIG_X86_PAE",
    "CONFIG_PHYS_ADDR_T_64BIT",
    "CONFIG_MEMORY_HOTPLUG",
    "CONFIG_COMPACTION",
    "CONFIG_MIGRATION",
    "CONFIG_TRANSPARENT_HUGEPAGE",
    "CONFIG_KSM",
    "CONFIG_PAGE_OFFSET",
]


def config_compare() -> list[dict]:
    files = {
        "32bit_3.3rc2": EV / "config" / "config-3.3.rc2-32bit-numa-emulator-20120223",
        "64bit_3.3rc2": EV / "config" / "config-3.3.rc2-64bit-numa-emulator-20120209",
        "32bit_3.0.22_jarong": EV / "config" / "config-jarong-3.0.22-folio13-i5.txt",
    }
    parsed = {k: parse_kconfig(v) for k, v in files.items()}
    rows = []
    for key in CONFIG_KEYS:
        row = {"symbol": key}
        for k, cfg in parsed.items():
            row[k] = cfg.get(key, "--")
        rows.append(row)
    return rows


# ---------------------------------------------------------------------------
# 3. numactl / numastat / meminfo parsers
# ---------------------------------------------------------------------------
def parse_numactl(text: str) -> dict:
    hw = {"nodes": [], "distances": {}}
    nodes_by_id: dict[int, dict] = {}
    for line in text.splitlines():
        m = re.match(r"^node\s+(\d+)\s+cpus:\s*(.*)$", line)
        if m:
            cur = {"id": int(m.group(1)), "cpus": m.group(2).split()}
            hw["nodes"].append(cur)
            nodes_by_id[cur["id"]] = cur
            continue
        m = re.match(r"^node\s+(\d+)\s+size:\s*(\d+)\s*MB\s*$", line)
        if m:
            nodes_by_id[int(m.group(1))]["size_mb"] = int(m.group(2))
            continue
        m = re.match(r"^node\s+(\d+)\s+free:\s*(\d+)\s*MB\s*$", line)
        if m:
            nodes_by_id[int(m.group(1))]["free_mb"] = int(m.group(2))
            continue
        m = re.match(r"^\s*(\d+):\s+((?:\d+\s+)+)$", line)
        if m:
            hw["distances"][m.group(1)] = [int(x) for x in m.group(2).split()]
    return hw


def parse_numastat(text: str) -> dict:
    """Parse the two-table numastat dump (nodes 0..k, then a short table)."""
    rows: dict[str, dict[int, int]] = {}
    header_nodes: list[int] = []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        toks = s.split()
        if all(re.fullmatch(r"node\d+", t) for t in toks):
            header_nodes = [int(t.replace("node", "")) for t in toks]
            continue
        if toks[0] in {
            "numa_hit",
            "numa_miss",
            "numa_foreign",
            "interleave_hit",
            "local_node",
            "other_node",
        }:
            vals = [int(v) for v in toks[1:]]
            if len(vals) != len(header_nodes):
                raise ValueError(f"numastat header/value mismatch: {s!r}")
            for nid, v in zip(header_nodes, vals):
                rows.setdefault(toks[0], {})[nid] = v
    return rows


def parse_meminfo(text: str) -> dict[str, int]:
    out = {}
    for line in text.splitlines():
        m = re.match(r"^(\w+(?:\(\w+\))?):\s+(\d+)\s+kB", line)
        if m:
            out[m.group(1)] = int(m.group(2))
    return out


# ---------------------------------------------------------------------------
# 4. The 3.3-rc2 32-bit i7-2600 session lives inside the summary note
# ---------------------------------------------------------------------------
def parse_i7_session() -> dict:
    text = (EV / "notes" / "numa-32bit-test-config-summary-20120223.txt").read_text(
        encoding="utf-8", errors="replace"
    )
    faking = []
    for m in re.finditer(
        r"Faking node (\d+) at ([0-9a-fA-F]+)-([0-9a-fA-F]+) \((\d+)MB\)", text
    ):
        faking.append(
            {
                "node": int(m.group(1)),
                "start": int(m.group(2), 16),
                "end": int(m.group(3), 16),
                "printed_mb": int(m.group(4)),
            }
        )
    dummy = re.search(r"Faking a node at ([0-9a-fA-F]+)-([0-9a-fA-F]+)", text)
    uname = re.search(r"Linux (\S+) (\S+) .* (\S+) \S+ \S+ \S+ GNU/Linux", text)
    m = re.search(r"dmesg \| grep Faking(.*?)\[invain@dev ~\]\$ numactl --hardware", text, re.S)
    numactl_block = m.group(1) if m else ""
    m2 = re.search(r"numactl\s+--hardware(.*?)\[invain@dev", text, re.S)
    numactl_text = m2.group(1) if m2 else ""
    m3 = re.search(r"numastat\s*\n(.*?)\[invain@dev", text, re.S)
    numastat_text = m3.group(1) if m3 else ""
    m4 = re.search(r"cat /proc/meminfo\s*\n(.*?)\[invain@dev", text, re.S)
    meminfo_text = m4.group(1) if m4 else ""
    cpu = re.findall(r"model name\s*:\s*(.*)", text)

    hw = parse_numactl(numactl_text)
    ns = parse_numastat(numastat_text)
    mi = parse_meminfo(meminfo_text)

    return {
        "session": "3.3.0-rc2 32-bit NUMA emulation, Intel i7-2600",
        "kernel_string": uname.group(0) if uname else None,
        "kernel_release": uname.group(2) if uname else None,
        "arch": "x86_32 (i686)",
        "cpu_model": cpu[0].strip() if cpu else None,
        "cpu_count": len(cpu),
        "max_addr_hex": dummy.group(2) if dummy else None,
        "max_addr_mb": int(dummy.group(2), 16) // MB if dummy else None,
        "faking": faking,
        "numactl": hw,
        "numastat": ns,
        "meminfo": mi,
        "note_source": "evidence/notes/numa-32bit-test-config-summary-20120223.txt",
    }


# ---------------------------------------------------------------------------
# 5. The 3.2.9 32-bit AMD 5600+ session (numa=fake=8)
# ---------------------------------------------------------------------------
def parse_amd_session() -> dict:
    rt = EV / "runtime"
    numactl_text = (rt / "numactl.txt").read_text(encoding="utf-8", errors="replace")
    numastat_text = (rt / "numastat.txt").read_text(encoding="utf-8", errors="replace")
    meminfo_text = (rt / "proc_meminfo.txt").read_text(encoding="utf-8", errors="replace")
    uname = (rt / "uname.txt").read_text(encoding="utf-8", errors="replace").strip()
    dmesg_numa = (EV / "config" / "dmesg_NUMA.txt").read_text(encoding="utf-8", errors="replace")

    return {
        "session": "3.2.9 32-bit NUMA emulation, AMD 5600+",
        "kernel_string": uname,
        "kernel_release": uname.split()[2] if uname else None,
        "arch": "x86_32 (i686)",
        "cpu_model": "AMD 5600+ (2 logical CPUs visible in numactl)",
        "numactl": parse_numactl(numactl_text),
        "numastat": parse_numastat(numastat_text),
        "meminfo": parse_meminfo(meminfo_text),
        "config_grep_NUMA": dmesg_numa.strip().splitlines(),
        "note_source": "evidence/runtime/*.txt",
    }


# ---------------------------------------------------------------------------
# 6. 64-bit 3.3-rc2 layout: visual transcription of the archived photo
#    numa-screenshot/numa-64bit-success-node-4.jpg (sha256 recorded below).
# ---------------------------------------------------------------------------
SCREENSHOT_64BIT_TRANSCRIPTION = {
    "source_image": "numa-64bit-success-node-4.jpg",
    "source_image_sha256": None,  # filled below from the original archive if present
    "dummy_line": "Faking a node at 0000000000000000-000000022f800000",
    "faking": [
        {"node": 0, "start": "0000000000000000", "end": "0000000080000000", "printed_mb": 2048},
        {"node": 1, "start": "0000000080000000", "end": "0000000130000000", "printed_mb": 2816},
        {"node": 2, "start": "0000000130000000", "end": "00000001b0000000", "printed_mb": 2048},
        {"node": 3, "start": "00000001b0000000", "end": "000000022f800000", "printed_mb": 2040},
    ],
    "session": "3.3-rc2 64-bit numa=fake=4 (CentOS 6, /dev/sdb2 root, root prompt '[root@localhost /]# dmesg | grep Faking')",
    "transcription_note": (
        "Hex ranges and MB figures read from the photographed console; the "
        "last span 0x1b0000000-0x22f800000 equals 2040 MiB, matching the "
        "printed (2040MB) value in the photo."
    ),
}


def recorded_screenshot_hash(name: str, transcripts: Path) -> str | None:
    """Return the SHA-256 recorded for image `name` in screenshot_transcripts.md."""
    if not transcripts.exists():
        return None
    section = None
    for line in transcripts.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^##\s+\d+\.\s+`([^`]+)`", line)
        if m:
            section = m.group(1)
            continue
        m = re.match(r"^- SHA-256:\s+`([0-9a-f]{64})`", line)
        if m and section == name:
            return m.group(1)
    return None


def add_screenshot_hash() -> None:
    candidates = [
        Path("/workspace/downloads/esl-numa-src/numa-screenshot/numa-64bit-success-node-4.jpg"),
    ]
    for p in candidates:
        if p.exists():
            SCREENSHOT_64BIT_TRANSCRIPTION["source_image_sha256"] = hashlib.sha256(
                p.read_bytes()
            ).hexdigest()
            return
    # The image is not redistributed; keep the hash recorded in the committed
    # transcript instead of overwriting it with null on other machines.
    SCREENSHOT_64BIT_TRANSCRIPTION["source_image_sha256"] = recorded_screenshot_hash(
        SCREENSHOT_64BIT_TRANSCRIPTION["source_image"], OUT / "screenshot_transcripts.md"
    )


# ---------------------------------------------------------------------------
# 7. Summaries (skew, misses, span/usable)
# ---------------------------------------------------------------------------
def numastat_totals(ns: dict[str, dict[int, int]]) -> dict:
    nodes = sorted(ns["numa_hit"].keys())
    hit = {n: ns["numa_hit"].get(n, 0) for n in nodes}
    miss = {n: ns["numa_miss"].get(n, 0) for n in nodes}
    foreign = {n: ns["numa_foreign"].get(n, 0) for n in nodes}
    local = {n: ns["local_node"].get(n, 0) for n in nodes}
    other = {n: ns["other_node"].get(n, 0) for n in nodes}
    inter = {n: ns["interleave_hit"].get(n, 0) for n in nodes}
    total_hit = sum(hit.values())
    total_miss = sum(miss.values())
    total_alloc = sum(local.values()) + sum(other.values())
    return {
        "nodes": nodes,
        "numa_hit": hit,
        "numa_miss": miss,
        "numa_foreign": foreign,
        "local_node": local,
        "other_node": other,
        "interleave_hit": inter,
        "total_numa_hit": total_hit,
        "total_numa_miss": total_miss,
        "total_allocations_local_plus_other": total_alloc,
        "node0_hit_share_pct": round(100.0 * hit[nodes[0]] / total_hit, 3) if total_hit else None,
        "node0_alloc_share_pct": round(100.0 * (local[nodes[0]] + other[nodes[0]]) / total_alloc, 3) if total_alloc else None,
        "miss_rate_pct": round(100.0 * total_miss / (total_hit + total_miss), 3) if total_hit else None,
        "total_interleave_hit": sum(inter.values()),
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    # inventory
    inv = inventory()
    with (OUT / "evidence_inventory.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(inv[0].keys()))
        w.writeheader()
        w.writerows(inv)

    # boot matrix
    bm = parse_boot_matrix()
    with (OUT / "boot_matrix.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(bm[0].keys()))
        w.writeheader()
        w.writerows(bm)

    # config comparison
    cc = config_compare()
    with (OUT / "config_compare.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cc[0].keys()))
        w.writeheader()
        w.writerows(cc)

    # i7-2600 3.3-rc2 32-bit session
    i7 = parse_i7_session()
    i7["session_bits"] = 32
    i7["nr_nodes"] = len(i7["faking"])
    (OUT / "layout_3.3rc2_32bit_i7_2600_fake4.json").write_text(
        json.dumps(i7, indent=2, ensure_ascii=False) + "\n"
    )
    with (OUT / "numastat_3.3rc2_32bit_i7_2600_fake4.csv").open("w", newline="") as f:
        keys = ["numa_hit", "numa_miss", "numa_foreign", "interleave_hit", "local_node", "other_node"]
        w = csv.writer(f)
        w.writerow(["node"] + keys)
        for n in sorted(i7["numastat"]["numa_hit"].keys()):
            w.writerow([n] + [i7["numastat"][k].get(n, 0) for k in keys])

    # AMD 5600+ 3.2.9 session
    amd = parse_amd_session()
    amd["session_bits"] = 32
    amd["nr_nodes"] = len(amd["numactl"]["nodes"])
    (OUT / "layout_3.2.9_32bit_amd5600_fake8.json").write_text(
        json.dumps(amd, indent=2, ensure_ascii=False) + "\n"
    )
    with (OUT / "numastat_3.2.9_32bit_amd5600_fake8.csv").open("w", newline="") as f:
        keys = ["numa_hit", "numa_miss", "numa_foreign", "interleave_hit", "local_node", "other_node"]
        w = csv.writer(f)
        w.writerow(["node"] + keys)
        for n in sorted(amd["numastat"]["numa_hit"].keys()):
            w.writerow([n] + [amd["numastat"][k].get(n, 0) for k in keys])

    # 64-bit transcription
    add_screenshot_hash()
    t64 = dict(SCREENSHOT_64BIT_TRANSCRIPTION)
    t64["faking"] = [
        {
            "node": d["node"],
            "start": int(d["start"], 16),
            "end": int(d["end"], 16),
            "printed_mb": d["printed_mb"],
        }
        for d in t64["faking"]
    ]
    t64["max_addr_hex"] = "22f800000"
    t64["max_addr_mb"] = int("22f800000", 16) // MB
    (OUT / "layout_3.3rc2_64bit_i7_2600_fake4.json").write_text(
        json.dumps(t64, indent=2) + "\n"
    )

    # summary statistics
    summary = {
        "boot_matrix_rows": len(bm),
        "boot_matrix_dates": sorted({r["date"] for r in bm}),
        "boot_outcomes_by_date": {},
        "i7_2600_32bit": {
            "max_addr_mb": i7["max_addr_mb"],
            "node_spans_mb": [round((f["end"] - f["start"]) / MB) for f in i7["faking"]],
            "node_span_total_mb": round(sum(f["end"] - f["start"] for f in i7["faking"]) / MB),
            "numactl_sizes_mb": [n.get("size_mb") for n in i7["numactl"]["nodes"]],
            "numactl_sizes_total_mb": sum(n.get("size_mb", 0) for n in i7["numactl"]["nodes"]),
            "memtotal_kb": i7["meminfo"].get("MemTotal"),
            "hightotal_kb": i7["meminfo"].get("HighTotal"),
            "lowtotal_kb": i7["meminfo"].get("LowTotal"),
            "cpus_per_node": [len(n.get("cpus", [])) for n in i7["numactl"]["nodes"]],
            "distance_rows": i7["numactl"]["distances"],
            "numastat": numastat_totals(i7["numastat"]),
        },
        "amd5600_32bit": {
            "node_sizes_mb": [n.get("size_mb") for n in amd["numactl"]["nodes"]],
            "node_free_mb": [n.get("free_mb") for n in amd["numactl"]["nodes"]],
            "cpus_per_node": [len(n.get("cpus", [])) for n in amd["numactl"]["nodes"]],
            "distance_rows": amd["numactl"]["distances"],
            "memtotal_kb": amd["meminfo"].get("MemTotal"),
            "hightotal_kb": amd["meminfo"].get("HighTotal"),
            "lowtotal_kb": amd["meminfo"].get("LowTotal"),
            "numastat": numastat_totals(amd["numastat"]),
        },
        "i7_2600_64bit": {
            "max_addr_mb": t64["max_addr_mb"],
            "node_spans_mb": [(d["end"] - d["start"]) // MB for d in t64["faking"]],
            "node_span_total_mb": sum((d["end"] - d["start"]) // MB for d in t64["faking"]),
            "printed_mb": [d["printed_mb"] for d in t64["faking"]],
        },
    }
    for r in bm:
        summary["boot_outcomes_by_date"].setdefault(r["date"], []).append(
            {"machine": r["machine"], "cpu": r["cpu"], "outcome": r["outcome"], "result_raw": r["result_raw"]}
        )
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")

    print("boot matrix rows:", len(bm))
    for d in summary["boot_outcomes_by_date"]:
        print(" ", d, [r["outcome"] for r in summary["boot_outcomes_by_date"][d]])
    print("i7-2600 32-bit spans MB:", summary["i7_2600_32bit"]["node_spans_mb"])
    print("i7-2600 64-bit spans MB:", summary["i7_2600_64bit"]["node_spans_mb"])
    print("amd5600 sizes MB:", summary["amd5600_32bit"]["node_sizes_mb"])
    print("i7 numastat totals:", json.dumps(summary["i7_2600_32bit"]["numastat"], indent=None))
    print("amd numastat totals:", json.dumps(summary["amd5600_32bit"]["numastat"], indent=None))


if __name__ == "__main__":
    main()
