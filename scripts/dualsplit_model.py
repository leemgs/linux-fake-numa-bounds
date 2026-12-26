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
import random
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
                "pre_snap_mib": pre_snap // MB,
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
            if r >= max_ratio - 1e-12:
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


# --------------------------------------------------------------------------
# R4: closed-form usable-size theorem checks (Theorem 1 in the letter)
#   q = 32 MiB, P present, S = q*floor(floor(P/N)/q), b = floor(N*(floor(P/N)-S)/q),
#   rho = P - N*S - b*q < q.  t_i = S+q for i<b else S; Lambda = sum_{i<N-1}(t_i-u_i).
#   For maps with exactly N nodes:  u_{N-1} = S + rho + Lambda.
# --------------------------------------------------------------------------
def _theorem_terms(P_mib: int, N: int) -> tuple[int, int, int]:
    raw = P_mib // N
    S = (raw // 32) * 32
    b = ((raw - S) * N) // 32
    rho = P_mib - N * S - b * 32
    return S, b, rho


def uniform_split_modern_x86(present, max_addr: int, nr_nodes: int) -> list[dict]:
    """Port of the *uniform* branch of split_nodes_size_interleave_uniform()
    (``numa=fake=<N>U``, v6.12 and v7.4).

    ``uniform_size(max_addr, addr, 0, nr_nodes)`` ignores holes (hole=0), each
    node is ``size`` bytes, the snap has the same hole-blind predicate and the
    absorb branch is skipped (``&& !uniform``).
    """
    top = max_addr
    size = ((top >> PAGE_SHIFT) // nr_nodes) << PAGE_SHIFT
    min_size = max(size, FAKE_NODE_MIN_SIZE)
    min_size = ((min_size + FAKE_NODE_MIN_SIZE - 1) // FAKE_NODE_MIN_SIZE) * FAKE_NODE_MIN_SIZE
    if size < min_size:
        size = min_size
    size = (size // FAKE_NODE_MIN_SIZE) * FAKE_NODE_MIN_SIZE
    nodes: list[dict] = []
    cur = 0
    nid = 0
    while cur < top:
        start = cur
        end = start + size
        snap_branch = False
        if end < DMA32_END and DMA32_END - end - mem_hole_size(present, end, DMA32_END) < FAKE_NODE_MIN_SIZE:
            snap_branch = True
            end = DMA32_END
        end = min(end, top)
        nodes.append(
            {
                "node": nid,
                "start_mib": start // MB,
                "end_mib": end // MB,
                "span_mib": (end - start) // MB,
                "usable_mib": ((end - start) - mem_hole_size(present, start, end)) // MB,
                "snap_branch": snap_branch,
            }
        )
        cur = end
        nid += 1
    return nodes


def _random_holey_map(rng, single_hole: bool = False, hole_end_mib: int | None = None):
    N = rng.choice([2, 3, 4, 5, 6, 7, 8, 12, 16])
    top_mib = rng.choice([2048, 3072, 4096, 6144, 8192, 12288, 16384, 20480])
    if single_hole:
        h0 = rng.randrange(32, top_mib - 32, 32)
        if hole_end_mib is None:
            g = rng.choice([16, 32, 64, 128, 256, 512, 768, 1024, 1536, 2048, 3072, 4096])
            h1 = min(top_mib, h0 + g)
        else:
            h1 = hole_end_mib
        if h1 <= h0 or h1 >= top_mib:
            return N, top_mib, None
        holes = [(h0, h1)]
    else:
        nh = rng.randint(0, 4)
        holes = []
        for _ in range(nh):
            a = rng.randrange(64, top_mib - 64, 16)
            b = min(top_mib, a + rng.choice([16, 32, 64, 128, 256, 512, 768, 1024, 2048, 4096]))
            if b > a:
                holes.append((a, b))
        holes.sort()
    merged: list[tuple[int, int]] = []
    for a, b in holes:
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    present = []
    cur = 0
    for a, b in merged:
        if a > cur:
            present.append((cur * MB, a * MB))
        cur = b
    if cur < top_mib:
        present.append((cur * MB, top_mib * MB))
    if not present:
        return N, top_mib, None
    return N, top_mib, present


def theorem_checks() -> dict:
    """Numerically check every clause of Theorem 1 (flat / PCI hole / single hole /
    hole ending at the anchor / random multi-hole maps)."""
    out: dict = {"flat": {}, "pci_hole": {}, "single_hole_scan": {},
                 "anchor_hole_scan": {}, "random_multi_hole": {},
                 "uniform_mode": {}, "snap_predicate": {}}

    # ---- (a) flat sweep: exact formula, tightness -------------------------
    grid = list(range(2048, 65536 + 1, 16))
    extra = [3327, 8183, 8952, 12289, 16385]
    Ls = sorted(set(grid + extra))
    for N in (2, 4, 8, 16):
        formula_ok = True
        attained = 0
        max_ratio = 0.0
        for L in Ls:
            nodes, meta = split_legacy_v33_x86([(0, L * MB)], L * MB, N)
            S, b, rho = _theorem_terms(L, N)
            us = [n["usable_mib"] for n in nodes]
            exp = [S + 32 if i < b else S for i in range(N - 1)] + [S + rho]
            if us != exp:
                formula_ok = False
            r = max(us) / min(us)
            max_ratio = max(max_ratio, r)
            if b > 0 and abs(r - (1 + 32.0 / S)) < 1e-12:
                attained += 1
        out["flat"][str(N)] = {
            "runs": len(Ls),
            "formula_u_i_equals_target_and_last_S_plus_rho": formula_ok,
            "max_usable_ratio": round(max_ratio, 4),
            "runs_attaining_1_plus_q_over_S": attained,
            "lambda_always_zero": formula_ok,
        }

    # ---- (b) PCI hole ending at the anchor (present [0,3)+[4,4+X) GiB) ----
    xs = list(range(16, 32 * 1024 + 1, 16))
    for N in (2, 4, 8, 16):
        exceed_flat = 0
        max_ratio = 0.0
        max_at = None
        max_lam = -10**9
        lam_at = None
        snap_branch_runs = 0
        snap_applied_runs = 0
        k_ne_n = 0
        min_u_ge_s = True
        nonlast_le_sq = True
        eq_bound_runs = 0
        max_span = 0.0
        span_at = None
        for X in xs:
            present = [(0, 3 * GIB), (4 * GIB, (4096 + X) * MB)]
            P = 3072 + X
            S, b, rho = _theorem_terms(P, N)
            nodes, meta = split_legacy_v33_x86(present, (4096 + X) * MB, N)
            us = [n["usable_mib"] for n in nodes]
            sp = [n["span_mib"] for n in nodes]
            if len(nodes) != N:
                k_ne_n += 1
            if any(u < S for u in us):
                min_u_ge_s = False
            if any(u > S + 32 for u in us[:-1]):
                nonlast_le_sq = False
            lam = us[-1] - S - rho
            if lam > max_lam:
                max_lam, lam_at = lam, X
            if any(n["snap_branch"] for n in nodes):
                snap_branch_runs += 1
            if any(n["snap_applied"] for n in nodes):
                snap_applied_runs += 1
            r = max(us) / min(us)
            if r > 1 + 32.0 / S + 1e-12:
                exceed_flat += 1
            if r >= max_ratio - 1e-12:
                max_ratio, max_at = r, {"X_mib": X, "S_mib": S, "big": b, "rho_mib": rho, "usable_mib": us}
            if abs(r - (1 + (32.0 + rho) / S)) < 1e-12:
                eq_bound_runs += 1
            sr = max(sp) / min(sp)
            if sr > max_span:
                max_span, span_at = sr, X
        out["pci_hole"][str(N)] = {
            "runs": len(xs),
            "runs_exceeding_flat_bound": exceed_flat,
            "max_usable_ratio": round(max_ratio, 4),
            "max_usable_ratio_case": max_at,
            "max_lambda_mib": max_lam,
            "max_lambda_at_X_mib": lam_at,
            "lambda_le_q": max_lam <= 32,
            "min_u_ge_S": min_u_ge_s,
            "nonlast_le_S_plus_q": nonlast_le_sq,
            "nodes_equal_N": k_ne_n == 0,
            "snap_branch_runs": snap_branch_runs,
            "snap_applied_runs": snap_applied_runs,
            "runs_attaining_1_plus_q_plus_rho_over_S": eq_bound_runs,
            "max_span_ratio": round(max_span, 4),
            "max_span_ratio_at_X_mib": span_at,
        }

    # ---- (c) single hole at an arbitrary position (hole end != anchor) ----
    rng = random.Random(4242)
    worst_lam = -10**9
    worst_lam_ex = None
    worst_ratio = 0.0
    worst_ratio_ex = None
    kdiff = 0
    runs = 0
    for _ in range(20000):
        N, top_mib, present = _random_holey_map(rng, single_hole=True)
        if present is None:
            continue
        P = sum((b - a) // MB for a, b in present)
        if P < 1024:
            continue
        S, b, rho = _theorem_terms(P, N)
        if S < 64:
            continue
        nodes, meta = split_legacy_v33_x86(present, top_mib * MB, N)
        if len(nodes) != N:
            kdiff += 1
            continue
        runs += 1
        us = [n["usable_mib"] for n in nodes]
        lam = us[-1] - S - rho
        if lam > worst_lam:
            worst_lam = lam
            worst_lam_ex = {"N": N, "top_mib": top_mib, "P_mib": P, "S_mib": S, "big": b,
                            "rho_mib": rho, "usable_mib": us,
                            "present_mib": [[a // MB, c // MB] for a, c in present]}
        r = max(us) / min(us)
        if r > worst_ratio:
            worst_ratio = r
            worst_ratio_ex = {"N": N, "top_mib": top_mib, "P_mib": P, "S_mib": S, "usable_mib": us,
                              "present_mib": [[a // MB, c // MB] for a, c in present]}
    out["single_hole_scan"] = {
        "runs_with_N_nodes": runs,
        "runs_with_other_node_count": kdiff,
        "max_lambda_mib": worst_lam,
        "lambda_le_2q": worst_lam <= 64,
        "worst_lambda_case": worst_lam_ex,
        "max_usable_ratio": round(worst_ratio, 4),
        "worst_ratio_case": worst_ratio_ex,
    }

    # ---- (d) single hole whose lower edge is q-aligned and upper edge is B --
    worst_lam = -10**9
    worst_lam_ex = None
    worst_ratio = 0.0
    kdiff = 0
    runs = 0
    for N in (2, 3, 4, 5, 6, 7, 8, 12, 16):
        for H0 in range(32, 4096, 32):
            for X in (16, 64, 128, 256, 496, 512, 1024, 2048, 4096):
                present = [(0, H0 * MB), (4096 * MB, (4096 + X) * MB)]
                P = H0 + X
                if P < 512:
                    continue
                S, b, rho = _theorem_terms(P, N)
                if S < 64:
                    continue
                nodes, meta = split_legacy_v33_x86(present, (4096 + X) * MB, N)
                if len(nodes) != N:
                    kdiff += 1
                    continue
                runs += 1
                us = [n["usable_mib"] for n in nodes]
                lam = us[-1] - S - rho
                if lam > worst_lam:
                    worst_lam = lam
                    worst_lam_ex = {"N": N, "H0_mib": H0, "X_mib": X, "P_mib": P, "S_mib": S,
                                    "big": b, "rho_mib": rho, "usable_mib": us}
                worst_ratio = max(worst_ratio, max(us) / min(us))
    out["anchor_hole_scan"] = {
        "runs_with_N_nodes": runs,
        "runs_with_other_node_count": kdiff,
        "max_lambda_mib": worst_lam,
        "lambda_le_q": worst_lam <= 32,
        "worst_lambda_case": worst_lam_ex,
        "max_usable_ratio": round(worst_ratio, 4),
    }

    # ---- (e) random multi-hole maps: Lambda <= b*q, node-count drift ----
    rng = random.Random(999)
    runs = 0
    kdiff = 0
    lam_ok = True
    worst_lam = -10**9
    worst_lam_ex = None
    worst_ratio = 0.0
    worst_ratio_ex = None
    min_u_ok = True
    for _ in range(12000):
        N, top_mib, present = _random_holey_map(rng)
        if present is None:
            continue
        P = sum((b - a) // MB for a, b in present)
        if P < 1024:
            continue
        S, b, rho = _theorem_terms(P, N)
        if S < 64:
            continue
        nodes, meta = split_legacy_v33_x86(present, top_mib * MB, N)
        us = [n["usable_mib"] for n in nodes]
        if any(u < S for u in us):
            min_u_ok = False
        if len(nodes) != N:
            kdiff += 1
            continue
        runs += 1
        lam = us[-1] - S - rho
        if lam > b * 32:
            lam_ok = False
        if lam > worst_lam:
            worst_lam = lam
            worst_lam_ex = {"N": N, "top_mib": top_mib, "P_mib": P, "S_mib": S, "big": b,
                            "rho_mib": rho, "usable_mib": us}
        r = max(us) / min(us)
        if r > worst_ratio:
            worst_ratio = r
            worst_ratio_ex = {"N": N, "len_nodes": len(nodes), "P_mib": P, "S_mib": S, "usable_mib": us}
    out["random_multi_hole"] = {
        "trials": 12000,
        "runs_with_N_nodes": runs,
        "runs_with_other_node_count": kdiff,
        "min_u_ge_S": min_u_ok,
        "lambda_le_bq": lam_ok,
        "max_lambda_mib": worst_lam,
        "worst_lambda_case": worst_lam_ex,
        "max_usable_ratio_when_N_nodes": round(worst_ratio, 4),
    }

    # ---- (f) uniform mode numa=fake=<N>U on the x86 8 GiB PCI-hole map ---
    present = [(0, 3 * GIB), (4 * GIB, 8 * GIB)]
    for N in (4,):
        un = uniform_split_modern_x86(present, 8 * GIB, N)
        us = [n["usable_mib"] for n in un]
        out["uniform_mode"][f"x86_8g_pci_hole_N{N}"] = {
            "spans_mib": [n["span_mib"] for n in un],
            "usable_mib": us,
            "usable_max_min": round(max(us) / min(us), 4),
            "default_splitter_usable_max_min": 1.0,
        }

    # ---- (g) closed-form snap predicate: fires iff end < B and
    #          present([end, B)) < q.  For one hole [H0, B) this is
    #          end in (H0 - q, B).  Checked against snap_branch of every node.
    h0_mib = 3072
    b_mib = 4096
    pred_ok = True
    pred_runs = 0
    fired = 0
    pre_snap_values = set()
    for X in xs:
        present = [(0, 3 * GIB), (4 * GIB, (4096 + X) * MB)]
        for N in (2, 4, 7, 8, 16):
            nodes, meta = split_legacy_v33_x86(present, (4096 + X) * MB, N)
            for n in nodes:
                e = n["pre_snap_mib"]
                closed = (h0_mib - 32) < e < b_mib
                if closed != n["snap_branch"]:
                    pred_ok = False
                pred_runs += 1
                if n["snap_branch"]:
                    fired += 1
                    pre_snap_values.add(e)
    out["snap_predicate"] = {
        "rule": "snap fires iff end < B and present([end, B)) < q; for one hole [H0, B) this is end in (H0 - q, B)",
        "pci_nodes_checked": pred_runs,
        "closed_form_matches_snap_branch_everywhere": pred_ok,
        "pci_nodes_with_snap_branch": fired,
        "pci_pre_snap_ends_that_fired_mib": sorted(pre_snap_values),
    }
    # the N=7 example of Table II: record the node that snaps
    nodes, meta = split_legacy_v33_x86([(0, 3 * GIB), (4 * GIB, 8 * GIB)], 8 * GIB, 7)
    for n in nodes:
        if n["snap_branch"]:
            out["snap_predicate"]["pci_n7_snap_node"] = {
                "node": n["node"],
                "pre_snap_mib": n["pre_snap_mib"],
                "end_mib": n["end_mib"],
                "present_in_pre_snap_to_B_mib": (4096 - n["pre_snap_mib"])
                - mem_hole_size([(0, 3 * GIB), (4 * GIB, 8 * GIB)], n["pre_snap_mib"] * MB, 4096 * MB)
                // MB,
            }
    return out


def arm64_zone_checks() -> dict:
    """ARM64: numa_emu_dma_end() = DRAM start + 4 GiB vs the real zone limit.

    arch/arm64/mm/init.c (v6.12): dma32_phys_limit = max_zone_phys(DMA_BIT_MASK(32))
    = min(4 GiB, end_of_DRAM); arm64_dma_phys_limit <= 4 GiB when DRAM starts below
    4 GiB (zone_dma_limit clamped to U32_MAX).
    """
    out = {"dram_base_hex": hex(ARM_DRAM_BASE), "dram_base_gib": ARM_DRAM_BASE // GIB}
    for gib in (4, 8):
        top = ARM_DRAM_BASE + gib * GIB
        zone_limit = min(4 * GIB, top)                    # max_zone_phys(DMA_BIT_MASK(32))
        anchor = ARM_DRAM_BASE + 4 * GIB                  # numa_emu_dma_end(), arch_numa
        guard = min(anchor, 4 * GIB)                      # one-condition cap to the zone edge
        nodes, meta = split_modern_arch_numa([(ARM_DRAM_BASE, top)], 4)
        ends = [n["end_mib"] * MB for n in nodes]
        straddle = any(n["start_mib"] * MB < zone_limit < n["end_mib"] * MB for n in nodes)
        out[f"virt_{gib}g_N4"] = {
            "dram_range_gib": [ARM_DRAM_BASE // GIB, top // GIB],
            "numa_emu_dma_end_gib": anchor // GIB,
            "real_zone_dma32_limit_gib": zone_limit // GIB,
            "anchor_minus_zone_gib": (anchor - zone_limit) // GIB,
            "guard_anchor_gib": guard // GIB,
            "node_spans_mib": [n["span_mib"] for n in nodes],
            "node_end_gib": [e // GIB for e in ends],
            "node_straddles_real_zone_limit": straddle,
            "snap_applied": any(n["snap_applied"] for n in nodes),
        }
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
    theorem = theorem_checks()
    arm64z = arm64_zone_checks()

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
        "theorem": theorem,
        "arm64_zone": arm64z,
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
