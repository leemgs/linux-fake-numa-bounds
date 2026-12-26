#!/usr/bin/env python3
"""Side-by-side Python replay of the TWO real Linux ``numa=fake`` splitters.

Models, line-for-line against the upstream C sources committed verbatim under
``upstream/`` (see ``scripts/verify_upstream.py`` for the anchors):

  1. Legacy splitter -- Linux v3.3-rc2, ``arch/x86/mm/numa_emulation.c``
     (``split_nodes_interleave``).  ``dummy_numa_init()`` builds one physical
     node spanning ``[0, PFN_PHYS(max_pfn))`` and the DMA32 anchor is the
     constant ``PFN_PHYS(MAX_DMA32_PFN)`` = 4 GiB absolute.

  2. Modern generic splitter -- Linux v6.12 / v7.4, ``mm/numa_emulation.c``
     (same function body moved by commit b0c4e27c6871).  On x86 the anchor is
     still ``numa_emu_dma_end() = PFN_PHYS(MAX_DMA32_PFN)``; on arch_numa
     (arm64 / RISC-V, ``drivers/base/arch_numa.c`` in v6.12, ``mm/arch_numa.c``
     in v7.4) it is ``numa_emu_dma_end() = memblock_start_of_DRAM() + SZ_4G``
     and ``dummy_numa_init()`` yields ``[memblock_start_of_DRAM(),
     memblock_end_of_DRAM())``.  Since v3.5 (commit 94c0dd3278dd) the distance
     transform also accepts ``numa=fake=N:d1,d2,...`` values.

Everything emitted here is produced by those two models on explicit memory
maps (no archived number is overwritten).  Outputs:

  data/derived/dualsplit_validation.json
  data/derived/dualsplit_pathology_matrix.csv
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "derived"
sys.path.insert(0, str(Path(__file__).resolve().parent))

from numa_emulation_model import (  # noqa: E402
    DMA32_END,
    FAKE_NODE_MIN_HASH_MASK,
    FAKE_NODE_MIN_SIZE,
    MB,
    PAGE_SHIFT,
    distance_matrix,
    mem_hole_size,
)

GIB = 1 << 30
ARM_DRAM_BASE = 0x4000_0000  # QEMU aarch64 'virt' RAM base (documented)


def _aligned_size(usable: int, nr_nodes: int) -> tuple[int, int]:
    size = (usable >> PAGE_SHIFT) // nr_nodes << PAGE_SHIFT
    big = ((size & ~FAKE_NODE_MIN_HASH_MASK) * nr_nodes) // FAKE_NODE_MIN_SIZE
    return size & FAKE_NODE_MIN_HASH_MASK, big


def _split_core(
    present: list[tuple[int, int]],
    start: int,
    limit: int,
    max_addr: int,
    nr_nodes: int,
    max_numnodes: int,
    dma32_end: int,
) -> tuple[list[dict], dict]:
    """One physical node: the shared body of split_nodes_interleave().

    ``size`` is computed over ``[0, max_addr)`` because both callers pass
    ``addr=0`` (v3.3-rc2 and v6.12/v7.4 pass ``0, PFN_PHYS(max_pfn)``).
    The single physical block is ``[start, limit)``: ``dummy_numa_init()``
    gives ``[0, max_pfn)`` on x86 and ``[start_of_DRAM, end_of_DRAM)`` in
    arch_numa.
    """
    usable = max_addr - mem_hole_size(present, 0, max_addr)
    size, big = _aligned_size(usable, nr_nodes)
    meta = {"usable_mib": usable // MB, "target_mib": size // MB, "big_nodes": big}
    if size == 0:
        meta["error"] = "Not enough memory for each node. NUMA emulation disabled."
        return [], meta

    nodes: list[dict] = []
    cur = start
    nid = 0
    while cur < limit:
        s = cur
        end = s + size
        if nid < big:
            end += FAKE_NODE_MIN_SIZE
        while (end - s) - mem_hole_size(present, s, end) < size:
            end += FAKE_NODE_MIN_SIZE
            if end > limit:
                end = limit
                break
        pre_snap = end
        snap_branch = False
        if end < dma32_end and dma32_end - end - mem_hole_size(present, end, dma32_end) < FAKE_NODE_MIN_SIZE:
            snap_branch = True
            end = dma32_end
        absorb = False
        if limit - end - mem_hole_size(present, end, limit) < size:
            end = limit
            absorb = True
        end = min(end, limit)
        snap_applied = snap_branch and end == dma32_end and dma32_end <= limit and pre_snap != dma32_end
        nodes.append(
            {
                "node": nid,
                "start_mib": s // MB,
                "end_mib": end // MB,
                "span_mib": (end - s) // MB,
                "usable_mib": ((end - s) - mem_hole_size(present, s, end)) // MB,
                "snap_branch": snap_branch,
                "snap_applied": snap_applied,
                "absorb": absorb,
            }
        )
        if end <= s:
            break
        cur = end
        nid += 1
    return nodes, meta


# --------------------------------------------------------------------------
# The two real splitters
# --------------------------------------------------------------------------
def split_legacy_v33_x86(present, max_addr: int, nr_nodes: int, max_numnodes: int = 16):
    """Linux v3.3-rc2 arch/x86/mm/numa_emulation.c: dummy [0,max_pfn), anchor 4 GiB."""
    return _split_core(present, 0, max_addr, max_addr, nr_nodes, max_numnodes, DMA32_END)


def split_modern_x86(present, max_addr: int, nr_nodes: int, max_numnodes: int = 16):
    """Linux v6.12/v7.4 with the x86 arch hook (same anchor as v3.3-rc2)."""
    return _split_core(present, 0, max_addr, max_addr, nr_nodes, max_numnodes, DMA32_END)


def split_modern_arch_numa(
    present, nr_nodes: int, max_numnodes: int = 16, anchor_mode: str = "generic"
):
    """Linux v6.12/v7.4 generic path (arch_numa, arm64/RISC-V).

    dummy_numa_init() spans [start_of_DRAM, end_of_DRAM).  ``anchor_mode``
    selects ``numa_emu_dma_end()``: "generic" = start_of_DRAM + 4 GiB (the
    arch_numa hook), "x86abs" = absolute 4 GiB (what the x86 hook would do on
    the same map; used only to show the anchor's effect).
    """
    base = min(a for a, _ in present)
    top = max(b for _, b in present)
    dma32_end = base + 4 * GIB if anchor_mode == "generic" else 4 * GIB
    return _split_core(present, base, top, top, nr_nodes, max_numnodes, dma32_end)


def _stats(nodes: list[dict], meta: dict, anchor: int, present) -> dict:
    us = [n["usable_mib"] for n in nodes]
    sp = [n["span_mib"] for n in nodes]
    total_present = sum(b - a for a, b in present) // MB
    return {
        "anchor_hex": hex(anchor),
        "target_mib": meta.get("target_mib"),
        "big_nodes": meta.get("big_nodes"),
        "total_present_mib": total_present,
        "spans_mib": sp,
        "usable_mib": us,
        "usable_max_min": round(max(us) / min(us), 4) if min(us) else None,
        "span_max_min": round(max(sp) / min(sp), 4) if min(sp) else None,
        "snap_applied": any(n["snap_applied"] for n in nodes),
        "boundary_at_anchor": any(n["end_mib"] * MB == anchor for n in nodes[:-1]),
    }


# --------------------------------------------------------------------------
# Reference memory maps and pathologies
# --------------------------------------------------------------------------
def reference_maps() -> dict:
    return {
        "x86_flat_4g": {
            "present": [(0, 4 * GIB)],
            "max_addr": 4 * GIB,
            "base": 0,
            "splitter": "legacy_or_modern_x86",
            "desc": "x86-64, DRAM base 0, 4 GiB flat",
        },
        "x86_flat_8g": {
            "present": [(0, 8 * GIB)],
            "max_addr": 8 * GIB,
            "base": 0,
            "splitter": "legacy_or_modern_x86",
            "desc": "x86-64, DRAM base 0, 8 GiB flat",
        },
        "x86_8g_pci_hole": {
            "present": [(0, 3 * GIB), (4 * GIB, 8 * GIB)],
            "max_addr": 8 * GIB,
            "base": 0,
            "splitter": "legacy_or_modern_x86",
            "desc": "x86-64 8 GiB PC: present [0,3) and [4,8) GiB (PCI MMIO hole [3,4) GiB)",
        },
        "arm64_qemu_virt_4g": {
            "present": [(ARM_DRAM_BASE, ARM_DRAM_BASE + 4 * GIB)],
            "max_addr": ARM_DRAM_BASE + 4 * GIB,
            "base": ARM_DRAM_BASE,
            "splitter": "modern_arch_numa",
            "desc": "arm64 QEMU virt, 4 GiB DRAM at 0x4000_0000 (arch_numa anchor = base+4 GiB)",
        },
        "arm64_qemu_virt_8g": {
            "present": [(ARM_DRAM_BASE, ARM_DRAM_BASE + 8 * GIB)],
            "max_addr": ARM_DRAM_BASE + 8 * GIB,
            "base": ARM_DRAM_BASE,
            "splitter": "modern_arch_numa",
            "desc": "arm64 QEMU virt, 8 GiB DRAM at 0x4000_0000 (arch_numa anchor = base+4 GiB)",
        },
    }


def run_split(spec: dict, nr_nodes: int, anchor_mode: str = "default"):
    present = spec["present"]
    if spec["splitter"] == "legacy_or_modern_x86":
        nodes, meta = split_legacy_v33_x86(present, spec["max_addr"], nr_nodes)
        anchor = DMA32_END
    else:
        mode = "generic" if anchor_mode == "default" else anchor_mode
        nodes, meta = split_modern_arch_numa(present, nr_nodes, anchor_mode=mode)
        anchor = spec["base"] + 4 * GIB if mode == "generic" else 4 * GIB
    return nodes, meta, anchor


def _node_of(nodes: list[dict], addr_mib: int):
    for n in nodes:
        if n["start_mib"] <= addr_mib < n["end_mib"]:
            return n["node"]
    return None


def cma_straddle_default(nodes: list[dict], cma_mib: int = 256) -> dict:
    """Default ``cma=<size>`` placement of v6.12 (mm/cma.c).

    When memblock_end >= SZ_4G + size, cma_declare_contiguous_nid() allocates
    bottom-up from absolute SZ_4G.  We model the window as [4 GiB, 4 GiB+size)
    (the first free 4 GiB-aligned block) and report which fake nodes it spans.
    If DRAM ends below 4 GiB+size the default lands below 4 GiB (top-down);
    that case is reported as "below_4g_not_modeled".
    """
    top_mib = max(n["end_mib"] for n in nodes)
    if top_mib >= 4096 + cma_mib:
        a0, a1 = 4096, 4096 + cma_mib - 1
        first, last = _node_of(nodes, a0), _node_of(nodes, a1)
        if first is None or last is None:
            return {"window_mib": [a0, a0 + cma_mib], "nodes": None, "straddle": None, "note": "outside DRAM"}
        return {
            "window_mib": [a0, a0 + cma_mib],
            "nodes": sorted({first, last}),
            "straddle": first != last,
        }
    return {"window_mib": None, "nodes": None, "straddle": None, "note": "DRAM top < 4 GiB + 256 MiB; default cma lands below 4 GiB (not modeled)"}


def flat_sweep_metrics() -> dict:
    """Flat-map grid (same 3,974-point x 4-N grid as sweep_analysis.py)."""
    grid = list(range(2048, 65536 + 1, 16))
    extra = [3327, 8183, 8952, 12289, 16385]
    Ls = sorted(set(grid + extra))
    out = {
        "grid_points_per_N": len(Ls),
        "grid_base_16mib_points": len(grid),
        "extra_L_mib": extra,
        "node_counts": [2, 4, 8, 16],
        "by_N": {},
        "legacy_vs_modern_x86_identical": True,
        "generic_arm64_rel_identical": True,
        "anchor_abs_vs_rel_differences": 0,
    }
    base = ARM_DRAM_BASE
    for N in (2, 4, 8, 16):
        max_ratio = 0.0
        max_at = None
        snap_runs = 0
        boundary_runs = 0
        big_runs = 0
        exceed = 0
        for L in Ls:
            pres0 = [(0, L * MB)]
            n_leg, meta = split_legacy_v33_x86(pres0, L * MB, N)
            n_mod, _ = split_modern_x86(pres0, L * MB, N)
            if [(x["span_mib"], x["usable_mib"]) for x in n_leg] != [(x["span_mib"], x["usable_mib"]) for x in n_mod]:
                out["legacy_vs_modern_x86_identical"] = False
            pres_arm = [(base, base + L * MB)]
            n_gen, _ = split_modern_arch_numa(pres_arm, N, anchor_mode="generic")
            n_abs, _ = split_modern_arch_numa(pres_arm, N, anchor_mode="x86abs")
            if [x["span_mib"] for x in n_leg] != [x["span_mib"] for x in n_gen]:
                out["generic_arm64_rel_identical"] = False
            if [x["usable_mib"] for x in n_abs] != [x["usable_mib"] for x in n_gen]:
                out["anchor_abs_vs_rel_differences"] += 1
            us = [x["usable_mib"] for x in n_leg]
            ratio = max(us) / min(us)
            if ratio > max_ratio:
                max_ratio, max_at = ratio, L
            S = meta["target_mib"]
            if ratio > 1.0 + 32.0 / S + 1e-12:
                exceed += 1
            if any(x["snap_applied"] for x in n_leg):
                snap_runs += 1
            if any(x["end_mib"] * MB == DMA32_END for x in n_leg[:-1]):
                boundary_runs += 1
            if meta["big_nodes"] > 0:
                big_runs += 1
        out["by_N"][str(N)] = {
            "max_usable_ratio": round(max_ratio, 4),
            "max_ratio_at_L_mib": max_at,
            "runs_exceeding_1_plus_32_over_S": exceed,
            "snap_applied_runs": snap_runs,
            "boundary_at_4g_runs": boundary_runs,
            "big_node_runs": big_runs,
        }
    return out


def holey_sweep_metrics() -> dict:
    """x86 PCI-hole family: present [0,3 GiB) + [4 GiB, 4 GiB + X), X=16..32768 MiB."""
    xs = list(range(16, 32 * 1024 + 1, 16))
    out = {"X_grid_mib": [16, 32768, 16], "n_X": len(xs), "by_N": {}}
    for N in (2, 4, 8, 16):
        snap_runs = 0
        max_ratio = 0.0
        max_at = None
        max_span_ratio = 0.0
        max_span_at = None
        ex = None
        for X in xs:
            present = [(0, 3 * GIB), (4 * GIB, 4 * GIB + X * MB)]
            top = 4 * GIB + X * MB
            nodes, meta = split_legacy_v33_x86(present, top, N)
            if not nodes:
                continue
            us = [n["usable_mib"] for n in nodes]
            sp = [n["span_mib"] for n in nodes]
            r = max(us) / min(us)
            sr = max(sp) / min(sp)
            if r > max_ratio:
                max_ratio, max_at = r, X
            if sr > max_span_ratio:
                max_span_ratio, max_span_at = sr, X
            if any(n["snap_applied"] for n in nodes):
                snap_runs += 1
                if ex is None:
                    ex = {"X_mib": X, "spans_mib": sp, "usable_mib": us, **meta}
        out["by_N"][str(N)] = {
            "snap_applied_runs": snap_runs,
            "max_usable_ratio": round(max_ratio, 4),
            "max_usable_ratio_at_X_mib": max_at,
            "max_span_ratio": round(max_span_ratio, 4),
            "max_span_ratio_at_X_mib": max_span_at,
            "first_snap_example": ex,
        }
    return out


def cma_straddle_probability() -> dict:
    """Flat-map straddle fraction for a CMA window of size s (< S) at random 1 MiB offset."""
    out = {}
    for total_gib in (4, 8):
        P = total_gib * 1024
        out[f"flat_{total_gib}g"] = {}
        for N in (2, 4, 8, 16):
            S = P // N
            S_al = (S // 32) * 32
            out[f"flat_{total_gib}g"][str(N)] = {
                "node_stride_mib": S_al,
                "p_straddle_64mib": round(min(64.0, S_al) / S_al, 4),
                "p_straddle_128mib": round(min(128.0, S_al) / S_al, 4),
                "p_straddle_256mib": round(min(256.0, S_al) / S_al, 4),
            }
    return out


def threshold_table() -> dict:
    """N limits for a flat-map usable bound <= 5% (1 + 32 MiB / S <= 1.05)."""
    out = {}
    for total_gib in (2, 4, 8, 16, 32, 64):
        P = total_gib * 1024
        best = 0
        for N in range(2, 17):
            S = (P // N) // 32 * 32
            if S and 32.0 / S <= 0.05:
                best = N
        out[f"{total_gib}g"] = {"max_N_for_5pct": best}
    return out


def main() -> None:
    present_maps = reference_maps()
    scenarios = []

    def add_scenario(name: str, map_key: str, N: int, anchor_mode: str = "default"):
        spec = present_maps[map_key]
        nodes, meta, anchor = run_split(spec, N, anchor_mode)
        st = _stats(nodes, meta, anchor, spec["present"])
        st.update(
            {
                "scenario": name,
                "map": map_key,
                "map_desc": spec["desc"],
                "dram_base_hex": hex(spec["base"]),
                "N": N,
                "anchor_mode": anchor_mode,
                "nodes": nodes,
                "cma_default_256m": cma_straddle_default(nodes, 256),
            }
        )
        scenarios.append(st)
        return st

    # --- Table-IV style pathology scenarios ---------------------------------
    add_scenario("x86 8G PCI hole, N=4", "x86_8g_pci_hole", 4)
    add_scenario("x86 8G PCI hole, N=8", "x86_8g_pci_hole", 8)
    add_scenario("x86 8G PCI hole, N=7 (snap fires)", "x86_8g_pci_hole", 7)
    add_scenario("x86 8G PCI hole, N=16", "x86_8g_pci_hole", 16)
    add_scenario("arm64 QEMU virt 4G, N=4", "arm64_qemu_virt_4g", 4)
    add_scenario("arm64 QEMU virt 8G, N=4", "arm64_qemu_virt_8g", 4)
    add_scenario("arm64 QEMU virt 4G, N=5", "arm64_qemu_virt_4g", 5)
    add_scenario("arm64 QEMU virt 8G, N=4 with x86-absolute anchor", "arm64_qemu_virt_8g", 4, "x86abs")
    add_scenario("x86 flat 4G, N=16", "x86_flat_4g", 16)
    add_scenario("x86 flat 4G, N=4", "x86_flat_4g", 4)

    # explicit L=2080 MiB case (flat, worst flat skew 1.25)
    nodes, meta = split_legacy_v33_x86([(0, 2080 * MB)], 2080 * MB, 16)
    st = _stats(nodes, meta, DMA32_END, [(0, 2080 * MB)])
    st.update(
        {
            "scenario": "x86 flat 2080 MiB, N=16 (worst flat skew)",
            "map": "x86_flat_2080m",
            "map_desc": "x86-64 flat 2080 MiB",
            "dram_base_hex": "0x0",
            "N": 16,
            "anchor_mode": "default",
            "nodes": nodes,
            "cma_default_256m": cma_straddle_default(nodes, 256),
        }
    )
    scenarios.append(st)

    # archived-like flat 8952 MiB N=4 replay sanity (same model)
    nodes, meta = split_legacy_v33_x86([(0, 8952 * MB)], 8952 * MB, 4)
    st = _stats(nodes, meta, DMA32_END, [(0, 8952 * MB)])
    st.update(
        {
            "scenario": "x86 flat 8952 MiB, N=4",
            "map": "x86_flat_8952m",
            "map_desc": "x86-64 flat 8952 MiB (fully present 2012 span)",
            "dram_base_hex": "0x0",
            "N": 4,
            "anchor_mode": "default",
            "nodes": nodes,
            "cma_default_256m": cma_straddle_default(nodes, 256),
        }
    )
    scenarios.append(st)

    flat = flat_sweep_metrics()
    holey = holey_sweep_metrics()
    cma_p = cma_straddle_probability()
    thresholds = threshold_table()

    out = {
        "models": {
            "legacy": "Linux v3.3-rc2 arch/x86/mm/numa_emulation.c split_nodes_interleave(); dummy [0,max_pfn); anchor PFN_PHYS(MAX_DMA32_PFN)=4 GiB",
            "modern_x86": "Linux v6.12/v7.4 mm/numa_emulation.c + arch/x86/mm/numa.c numa_emu_dma_end()=PFN_PHYS(MAX_DMA32_PFN)=4 GiB",
            "modern_arch_numa": "Linux v6.12/v7.4 mm/numa_emulation.c + arch_numa numa_emu_dma_end()=memblock_start_of_DRAM()+SZ_4G; dummy [start_of_DRAM,end_of_DRAM)",
        },
        "flat_sweep": flat,
        "holey_sweep_x86_pci_hole": holey,
        "cma_straddle_probability": cma_p,
        "thresholds_for_5pct_flat_bound": thresholds,
        "scenarios": scenarios,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "dualsplit_validation.json").write_text(json.dumps(out, indent=2) + "\n")

    # flat CSV for the paper's pathology table
    fields = [
        "scenario",
        "map",
        "dram_base_hex",
        "N",
        "anchor_hex",
        "target_mib",
        "big_nodes",
        "spans_mib",
        "usable_mib",
        "usable_max_min",
        "span_max_min",
        "snap_applied",
        "boundary_at_anchor",
        "cma_window_mib",
        "cma_nodes",
        "cma_straddle",
    ]
    with (OUT / "dualsplit_pathology_matrix.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for s in scenarios:
            c = s["cma_default_256m"]
            w.writerow(
                {
                    "scenario": s["scenario"],
                    "map": s["map"],
                    "dram_base_hex": s["dram_base_hex"],
                    "N": s["N"],
                    "anchor_hex": s["anchor_hex"],
                    "target_mib": s["target_mib"],
                    "big_nodes": s["big_nodes"],
                    "spans_mib": "/".join(str(x) for x in s["spans_mib"]),
                    "usable_mib": "/".join(str(x) for x in s["usable_mib"]),
                    "usable_max_min": s["usable_max_min"],
                    "span_max_min": s["span_max_min"],
                    "snap_applied": int(s["snap_applied"]),
                    "boundary_at_anchor": int(s["boundary_at_anchor"]),
                    "cma_window_mib": c.get("window_mib"),
                    "cma_nodes": c.get("nodes"),
                    "cma_straddle": c.get("straddle"),
                }
            )

    # console summary
    print("flat sweep: legacy==modern-x86:", flat["legacy_vs_modern_x86_identical"],
          "| arm64 generic rel==legacy:", flat["generic_arm64_rel_identical"],
          "| abs-vs-rel anchor diffs:", flat["anchor_abs_vs_rel_differences"])
    for n, v in flat["by_N"].items():
        print(f"  flat N={n}: max_ratio={v['max_usable_ratio']} at L={v['max_ratio_at_L_mib']} "
              f"exceed_bound={v['runs_exceeding_1_plus_32_over_S']} snap_applied={v['snap_applied_runs']} "
              f"boundary_at_4g={v['boundary_at_4g_runs']} big_runs={v['big_node_runs']}")
    for n, v in holey["by_N"].items():
        print(f"  holey N={n}: snap_runs={v['snap_applied_runs']}/{holey['n_X']} "
              f"max_usable={v['max_usable_ratio']}@{v['max_usable_ratio_at_X_mib']} "
              f"max_span={v['max_span_ratio']}@{v['max_span_ratio_at_X_mib']}")
    for s in scenarios:
        print(f"  {s['scenario']}: spans={s['spans_mib']} usable={s['usable_mib']} "
              f"ratio_u={s['usable_max_min']} ratio_s={s['span_max_min']} snap={s['snap_applied']} "
              f"cma256={s['cma_default_256m'].get('nodes')} straddle={s['cma_default_256m'].get('straddle')}")


if __name__ == "__main__":
    main()
