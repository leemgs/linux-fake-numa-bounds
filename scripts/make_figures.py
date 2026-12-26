#!/usr/bin/env python3
"""Generate the two publication figures (vector PDF + PNG preview).

All text elements are at least 7 pt at the final 3.45-inch column width so the
figures remain legible in print (IEEE guidance: figure text >= 8 pt; minimum
here 7 pt, with 7.2 pt base).

Inputs: data/derived/*.json  (produced by parse_evidence.py and
numa_emulation_model.py)
Outputs: figures/fig1_node_layout.{pdf,png}, figures/fig2_allocation_skew.{pdf,png}
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[1]
DER = ROOT / "data" / "derived"
FIG = ROOT / "figures"
FIG.mkdir(parents=True, exist_ok=True)

MB = 1 << 20

plt.rcParams.update(
    {
        "font.family": "serif",
        "font.serif": ["STIXGeneral", "DejaVu Serif", "Times New Roman"],
        "mathtext.fontset": "stix",
        "font.size": 7.2,
        "axes.titlesize": 7.2,
        "axes.labelsize": 7.2,
        "xtick.labelsize": 7.0,
        "ytick.labelsize": 7.0,
        "legend.fontsize": 7.0,
        "axes.linewidth": 0.6,
        "xtick.major.width": 0.5,
        "ytick.major.width": 0.5,
        "xtick.major.size": 2.0,
        "ytick.major.size": 2.0,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
    }
)

# Okabe-Ito colour-blind safe palette
C = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9", "#F0E442", "#999999"]


def fig1_node_layout() -> None:
    lay32 = json.loads((DER / "layout_3.3rc2_32bit_i7_2600_fake4.json").read_text())
    lay64 = json.loads((DER / "layout_3.3rc2_64bit_i7_2600_fake4.json").read_text())

    lanes = [
        {
            "label": "(a) 32-bit 3.3-rc2, i7-2600\nnuma=fake=4: 832/832/832/6456 MiB",
            "segs": [
                (f["start"] / MB, (f["end"] - f["start"]) / MB, f"n{int(f['node'])}")
                for f in lay32["faking"]
            ],
            "big_label": False,
        },
        {
            "label": "(b) 64-bit 3.3-rc2, i7-2600\nnuma=fake=4: 2048/2816/2048/2040 MiB",
            "segs": [
                (f["start"] / MB, (f["end"] - f["start"]) / MB, f"n{int(f['node'])}")
                for f in lay64["faking"]
            ],
            "big_label": False,
        },
        {
            "label": "(c) 32-bit 3.2.9, AMD 5600+\nnuma=fake=8: 8 $\\times$ 512 MiB",
            "segs": [(i * 512, 512, f"{i}") for i in range(8)],
            "big_label": True,
        },
    ]

    fig, ax = plt.subplots(figsize=(3.10, 1.66))
    lane_h = 0.58
    yticks, ylabels = [], []
    for idx, lane in enumerate(lanes):
        y = len(lanes) - 1 - idx
        for j, (start, span, name) in enumerate(lane["segs"]):
            col = C[j % 4] if len(lane["segs"]) <= 4 else C[j % 8]
            ax.add_patch(
                Rectangle(
                    (start, y - lane_h / 2),
                    span,
                    lane_h,
                    facecolor=col,
                    edgecolor="white",
                    linewidth=0.5,
                    alpha=0.92,
                )
            )
            if not lane["big_label"] and span >= 700:
                # Narrow 832 MiB spans show only the node id; sizes are in the caption.
                label = f"{name}\n{span:.0f}" if span >= 1500 else name.lstrip("n")
                # Lane (b): keep the two-line n1 label clear of the hatched
                # absent-hole band drawn along the bottom edge of its bar.
                label_y = y
                if idx == 1 and start < 3327 < start + span:
                    label_y = y + 0.08
                ax.text(
                    start + span / 2,
                    label_y,
                    label,
                    ha="center",
                    va="center",
                    color="white" if j % 4 in (0, 3) else "black",
                    fontsize=7.0,
                    linespacing=0.95,
                )
        if lane["big_label"]:
            ax.text(8 * 512 + 90, y, "n0\u2013n7, 511\u2013512 MiB each", ha="left", va="center", fontsize=7.0)
        yticks.append(y)
        ylabels.append(lane["label"])

    # 64-bit lane (now the middle lane, y=1): mark the [3327, 4096) MiB absent
    # hole that sits inside node 1's [2048, 4864) span as a hatched strip along
    # the bottom edge of the bar so the node label stays legible.
    y64 = len(lanes) - 1 - 1
    ax.add_patch(
        Rectangle(
            (3327, y64 - lane_h / 2),
            4096 - 3327,
            lane_h * 0.24,
            facecolor="white",
            edgecolor="black",
            hatch="////",
            linewidth=0.5,
            zorder=4,
        )
    )

    ax.axvline(4096, color="0.25", linestyle=(0, (2, 1.5)), linewidth=0.6)
    ax.text(4096 + 70, 2.46, "4 GiB (ZONE_DMA32 end)", fontsize=7.0, color="0.25", va="bottom")
    ax.set_xlim(0, 8952)
    ax.set_ylim(-0.55, 2.62)
    ax.set_yticks(yticks)
    ax.set_yticklabels(ylabels, fontsize=7.0)
    ax.set_xlabel("physical address span (MiB)")
    ax.set_xticks([0, 2048, 4096, 6144, 8192])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.tight_layout(pad=0.15)
    fig.savefig(FIG / "fig1_node_layout.pdf")
    fig.savefig(FIG / "fig1_node_layout.png", dpi=300)
    plt.close(fig)


def fig2_allocation_skew() -> None:
    i7 = json.loads((DER / "layout_3.3rc2_32bit_i7_2600_fake4.json").read_text())
    amd = json.loads((DER / "layout_3.2.9_32bit_amd5600_fake8.json").read_text())

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(3.45, 1.60), gridspec_kw={"width_ratios": [1.0, 1.12]})

    # (a) 4-node 3.3-rc2 session: local vs other, with miss/foreign note
    ns = i7["numastat"]
    nodes = sorted(int(k) for k in ns["numa_hit"].keys())
    local = [ns["local_node"][str(n)] for n in nodes]
    other = [ns["other_node"][str(n)] for n in nodes]
    x = range(len(nodes))
    ax1.bar(x, local, width=0.62, color=C[0], label="local")
    ax1.bar(x, other, width=0.62, bottom=local, color=C[1], label="other")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels([f"n{n}" for n in nodes])
    ax1.set_ylabel("allocations (100k pages)")
    ax1.set_title("(a) i7-2600, 32-bit 3.3-rc2, fake=4", pad=3)
    ax1.legend(loc="upper right", frameon=False, handlelength=0.9, borderaxespad=0.1, labelspacing=0.25)
    ax1.text(
        0.97,
        0.56,
        f"misses at n1: {ns['numa_miss']['1']:,}\nforeign at n0: {ns['numa_foreign']['0']:,}",
        transform=ax1.transAxes,
        ha="right",
        va="center",
        fontsize=7.0,
    )
    ax1.set_ylim(0, max(a + b for a, b in zip(local, other)) * 1.38)
    ax1.set_yticks([0, 1e5, 2e5, 3e5, 4e5])
    ax1.set_yticklabels(["0", "1", "2", "3", "4"])

    # (b) 8-node 3.2.9 session: log-scale numa_hit (equals other_node for n1-n7)
    ns2 = amd["numastat"]
    nodes2 = sorted(int(k) for k in ns2["numa_hit"].keys())
    hit2 = [ns2["numa_hit"][str(n)] for n in nodes2]
    ax2.bar(list(range(len(nodes2))), hit2, width=0.62, color=C[2])
    ax2.set_yscale("log")
    ax2.set_xticks(list(range(len(nodes2))))
    ax2.set_xticklabels([f"n{n}" for n in nodes2], fontsize=7.0)
    ax2.set_title("(b) AMD 5600+, 32-bit 3.2.9, fake=8", pad=3)
    ax2.set_ylim(100, 1.2e7)
    ax2.set_yticks([1e2, 1e3, 1e4, 1e5, 1e6, 1e7])
    ax2.set_yticklabels(["100", "1k", "10k", "100k", "1M", "10M"])
    share = 100.0 * hit2[0] / sum(hit2)
    ax2.text(0.03, 0.96, f"n0: {hit2[0]:,} ({share:.2f}% of hits)", transform=ax2.transAxes, ha="left", va="top", fontsize=7.0)
    ax2.set_ylabel("numa_hit = other_node (pages, log)")
    for i, v in enumerate(hit2[1:], start=1):
        ax2.text(i, v * 1.45, f"{v}", ha="center", va="bottom", fontsize=7.0, rotation=90)

    for ax in (ax1, ax2):
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.tight_layout(w_pad=1.2)
    fig.savefig(FIG / "fig2_allocation_skew.pdf")
    fig.savefig(FIG / "fig2_allocation_skew.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    fig1_node_layout()
    fig2_allocation_skew()
    print("figures written to", FIG)
