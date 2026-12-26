#!/usr/bin/env python3
"""Analytical sweep of the Linux v3.3-rc2 x86 ``numa=fake=N`` splitter.

The model reuses the verified port of ``split_nodes_interleave()`` in
``scripts/numa_emulation_model.py``.  For a flat UMA machine with present
RAM ``[0, L)`` it sweeps L = 2..64 GiB (16 MiB grid) and N in {2,4,8,16}:

  * per-node spans (MiB),
  * whether an interior node boundary is snapped to the 4 GiB ZONE_DMA32 edge,
  * how many leading ``big`` nodes receive one extra 32 MiB,
  * node-size imbalance: max/min ratio and Gini coefficient,
  * the emulated distance matrix (all pairs LOCAL_DISTANCE = 10 on UMA).

Inputs: none beyond the verified model constants.
Outputs: data/derived/sweep_l_n.csv, data/derived/sweep_summary.json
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
    LOCAL_DISTANCE,
    MB,
    REMOTE_DISTANCE,
    distance_matrix,
    split_nodes_interleave,
)


def gini(values: list[float]) -> float:
    """Gini coefficient of a non-negative list (0 = equal)."""
    xs = sorted(float(v) for v in values)
    n = len(xs)
    s = sum(xs)
    if n == 0 or s == 0:
        return 0.0
    weighted = sum((i + 1) * x for i, x in enumerate(xs))
    return (2.0 * weighted) / (n * s) - (n + 1.0) / n


def big_node_count(span_bytes: int, nr_nodes: int) -> int:
    """Reproduce the ``big`` calculation from split_nodes_interleave()."""
    size = ((span_bytes >> 12) // nr_nodes) << 12
    return ((size & ~FAKE_NODE_MIN_HASH_MASK) * nr_nodes) // FAKE_NODE_MIN_SIZE


def sweep() -> list[dict]:
    rows: list[dict] = []
    # Exact L grid: 16 MiB steps over [2 GiB, 64 GiB] inclusive (3,969 points)
    # plus five off-grid anchor points (3,974 points per N; 4 x 3,974 = 15,896).
    grid = list(range(2048, 65536 + 1, 16))
    extra = [3327, 8183, 8952, 12289, 16385]
    for L_mib in sorted(set(grid + extra)):
        L = L_mib * MB
        for nr_nodes in (2, 4, 8, 16):
            emu, _notes = split_nodes_interleave(
                present=[(0, L)], max_addr=L, nr_nodes=nr_nodes, max_numnodes=16
            )
            spans_mb = [e["span_mb"] for e in emu]
            total_mb = sum(spans_mb)
            min_mb = min(spans_mb)
            max_mb = max(spans_mb)
            interior_ends = [e["end"] for e in emu[:-1]]
            # (a) an interior boundary lands on the 4 GiB line (natural or snap)
            boundary_at_4g = any(end == DMA32_END for end in interior_ends)
            # (b) the source branch actually pins a node end on the anchor
            snap_applied = any(e.get("snap_applied", False) for e in emu)
            big = big_node_count(L, nr_nodes)
            dmat = distance_matrix(len(emu), [0] * len(emu), phys_dist_cnt=0)
            uniform = all(v == LOCAL_DISTANCE for row in dmat for v in row)
            # target per-node size S used by split_nodes_interleave (32 MiB aligned)
            raw = ((L >> 12) // nr_nodes) << 12
            size_aligned_mb = ((raw & FAKE_NODE_MIN_HASH_MASK) >> 20) if raw else 0
            rows.append(
                {
                    "L_mib": L_mib,
                    "N_requested": nr_nodes,
                    "nodes_created": len(emu),
                    "spans_mib": "/".join(str(s) for s in spans_mb),
                    "min_mib": min_mb,
                    "max_mib": max_mb,
                    "max_min_ratio": round(max_mb / min_mb, 4) if min_mb else 0.0,
                    "gini": round(gini(spans_mb), 4),
                    "big_nodes": big,
                    "dma32_snap": int(boundary_at_4g),
                    "boundary_at_4g": int(boundary_at_4g),
                    "snap_applied": int(snap_applied),
                    "target_size_mib": size_aligned_mb,
                    "flat_bound_1_plus_32_over_S": round(1.0 + 32.0 / size_aligned_mb, 6) if size_aligned_mb else 0.0,
                    "distance_all_local_10": int(uniform),
                    "distance_remote_20": int(
                        any(v == REMOTE_DISTANCE for row in dmat for v in row)
                    ),
                    "total_span_mib": total_mb,
                }
            )
    return rows


def main() -> None:
    rows = sweep()
    OUT.mkdir(parents=True, exist_ok=True)
    csv_path = OUT / "sweep_l_n.csv"
    with csv_path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    summary: dict = {
        "model": "Linux v3.3-rc2 arch/x86/mm/numa_emulation.c split_nodes_interleave()",
        "span_grid": (
            "flat UMA present RAM [0,L); L grid = 2..64 GiB in 16 MiB steps (3,969 points) "
            "plus 5 extra points [3327, 8183, 8952, 12289, 16385] MiB = 3,974 points per N; "
            "4 N values -> 15,896 runs"
        ),
        "grid_base_points_per_N": 3969,
        "grid_extra_L_mib": [3327, 8183, 8952, 12289, 16385],
        "grid_points_per_N": 3974,
        "node_counts": [2, 4, 8, 16],
        "all_rows": len(rows),
        "flat_present_only": True,
        "distance_matrix_uniform_local_10": all(r["distance_all_local_10"] for r in rows),
        "rows_with_remote_20": sum(r["distance_remote_20"] for r in rows),
        "rows_with_snap_applied": sum(r["snap_applied"] for r in rows),
        "rows_exceeding_flat_bound": sum(
            1 for r in rows if r["max_min_ratio"] > r["flat_bound_1_plus_32_over_S"] + 1e-3
        ),
        "by_N": {},
        "selected_L": [],
    }
    for n in (2, 4, 8, 16):
        sub = [r for r in rows if r["N_requested"] == n]
        max_ratio = max(r["max_min_ratio"] for r in sub)
        max_gini = max(r["gini"] for r in sub)
        summary["by_N"][str(n)] = {
            "snap_4g_rows": sum(r["dma32_snap"] for r in sub),
            "boundary_at_4g_rows": sum(r["boundary_at_4g"] for r in sub),
            "snap_applied_rows": sum(r["snap_applied"] for r in sub),
            "snap_4g_L_mib_examples": [r["L_mib"] for r in sub if r["dma32_snap"]][:8],
            "max_ratio": max_ratio,
            "max_ratio_at_L_mib": [r["L_mib"] for r in sub if r["max_min_ratio"] == max_ratio][:5],
            "max_gini": max_gini,
            "max_gini_at_L_mib": [r["L_mib"] for r in sub if r["gini"] == max_gini][:5],
            "mean_ratio": round(sum(r["max_min_ratio"] for r in sub) / len(sub), 4),
            "mean_gini": round(sum(r["gini"] for r in sub) / len(sub), 4),
            "rows_with_big_nodes": sum(r["big_nodes"] > 0 for r in sub),
            "rows_with_ratio_gt_1_05": sum(r["max_min_ratio"] > 1.05 for r in sub),
            "rows_with_ratio_gt_1_20": sum(r["max_min_ratio"] > 1.20 for r in sub),
            "rows_where_last_is_oversized": sum(
                r["max_mib"] > (r["L_mib"] / n) * 1.05 for r in sub
            ),
        }
    for L in (4, 8, 12, 16, 32, 64):
        for n in (2, 4, 8, 16):
            r = next(x for x in rows if x["L_mib"] == L * 1024 and x["N_requested"] == n)
            summary["selected_L"].append(
                {
                    "L_gib": L,
                    "N": n,
                    "spans_mib": r["spans_mib"],
                    "max_min_ratio": r["max_min_ratio"],
                    "gini": r["gini"],
                    "big_nodes": r["big_nodes"],
                    "dma32_snap": r["dma32_snap"],
                }
            )
    # non-GiB-aligned examples crossing 4 GiB / big-node regimes
    for L_mib in (3327, 8183, 8952, 12288 + 1, 16385):
        for n in (4, 16):
            r = next(x for x in rows if x["L_mib"] == L_mib and x["N_requested"] == n)
            summary["selected_L"].append(
                {
                    "L_gib": round(L_mib / 1024, 4),
                    "N": n,
                    "spans_mib": r["spans_mib"],
                    "max_min_ratio": r["max_min_ratio"],
                    "gini": r["gini"],
                    "big_nodes": r["big_nodes"],
                    "dma32_snap": r["dma32_snap"],
                }
            )
    (OUT / "sweep_summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    print("rows:", len(rows), "distance all-local:", summary["distance_matrix_uniform_local_10"])
    for n in ("2", "4", "8", "16"):
        s = summary["by_N"][n]
        print(
            f"N={n}: boundary_at_4g={s['boundary_at_4g_rows']} snap_applied={s['snap_applied_rows']} "
            f"max_ratio={s['max_ratio']} at L={s['max_ratio_at_L_mib']} "
            f"max_gini={s['max_gini']} mean_ratio={s['mean_ratio']} "
            f"big>0:{s['rows_with_big_nodes']} >1.05:{s['rows_with_ratio_gt_1_05']} >1.20:{s['rows_with_ratio_gt_1_20']}"
        )
    print("\nNon-GiB-aligned examples:")
    for r in summary["selected_L"][-10:]:
        print(
            f"L={r['L_gib']:8.4f}G N={r['N']:2d}: {r['spans_mib']:>55s} "
            f"ratio={r['max_min_ratio']:.3f} gini={r['gini']:.3f} big={r['big_nodes']} snap={r['dma32_snap']}"
        )


if __name__ == "__main__":
    main()
