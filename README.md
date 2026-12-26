# numa-emulation-uma

**NUMA Emulation on UMA Embedded Platforms: Boot-Time Characterization of Linux `numa=fake`**

Geunsik Lim · Samsung Electronics · <leemgs@gmail.com>

This repository accompanies a 4-page IEEE Embedded Systems Letters (ESL) manuscript.
It contains the archived 2012 evidence, reproducible parsers and a Python replay of
the Linux 3.3 x86 NUMA-emulation splitter, the derived tables and the figures.
Every number in the manuscript is traceable to `evidence/` (2012 logs/configs), to
the archived Linux 3.3 source snapshot the model re-implements, or to
`data/derived/host_probe.json` (a 2026 single-node host check that is explicitly
*not* an ARM or NUMA measurement).

## Repository layout

```
evidence/                      own 2012 logs copied verbatim from the study folder
  benchmark-notes/             three dated 32-bit boot-test notes (2012-03-06/07, 04-02)
  config/                      two 3.3-rc2 configs, the 3.0.22 32-bit config, dmesg_* config greps
  notes/                       32-bit 4-node session (dmesg/numactl/numastat/meminfo), source grep
  runtime/                     32-bit 8-node AMD 5600+ session (numactl/numastat/meminfo/uname)
scripts/
  parse_evidence.py            parses evidence/ -> data/derived/*.csv|json
  numa_emulation_model.py      Python replay of split_nodes_interleave() + distance transform
  host_probe.py                2026 host facts + first-touch/stream baseline (single node)
  make_figures.py              figures/fig1_node_layout.* and fig2_allocation_skew.*
  compile_paper.sh             pdflatex + bibtex + pdflatex x2
data/derived/                  generated CSV/JSON summaries + screenshot_transcripts.md
figures/                       vector PDF (+PNG preview) figures
paper/                         main.tex, references.bib, main.pdf (4 pages)
notes/esl-submission-checklist.md   ESL checklist, $0 Traditional route, cover letter draft
```

## Key results (all from the archived evidence)

| Item | Value |
|---|---|
| Archive | Linux 3.3-rc2 / 3.2.9, 2012; 5 UMA x86 machines, 15 boot trials, 32-bit `numa=fake=4` |
| Boot outcomes | 5 clean successes on 2 boards (HP i7-2600 ×2 dates, Foxconn AMD 5600+ ×3), 1 boot with device-detection defects, 3 boots with NUMA-unsupported warning / inactive, 6 failures (Lenovo i3-2357M, Foxconn Q9400) |
| 32-bit 3.3-rc2 i7-2600 node spans | 832 / 832 / 832 / 6456 MiB (numactl sizes 831 / 832 / 832 / 822 MB; MemTotal 3,282,192 kB) |
| 64-bit 3.3-rc2 i7-2600 node spans | 2048 / 2816 / 2048 / 2040 MiB over the same 0x0–0x22f800000 span |
| 32-bit 3.2.9 AMD 5600+ | 8 nodes of 511–512 MiB, all CPUs in every node, distance matrix 10/20 |
| 3.3-rc2 distance matrix | all 10 (distance transform maps every emulated node to the single physical node) |
| Replay validation | Python port reproduces all 8 archived boundaries exactly (32-bit and 64-bit layouts) for present RAM [0, L), L ∈ [3304, 3327] MiB (used: 3327 MiB) + [4 GiB, 0x22f800000) on 64-bit |
| Allocation counters | i7-2600 4-node: node 0 = 52.6 % of 800,913 allocations; 25,193 `numa_miss` at node 1 ↔ 25,200 `numa_foreign` at node 0 (3.15 %). AMD 5600+ 8-node: node 0 = 99.80 % of 1,525,328 `numa_hit` |
| 2026 host check | Linux 6.12.123 x86-64 guest, 4 vCPU AMD EPYC 9R14, 4 GiB, `Mems_allowed_list=0`, no `/sys/devices/system/node`; first-touch 2.90/2.78/2.73 µs per 4 KiB page (16/64/256 MiB), stream read 30.5/22.7/23.8 GB/s |

## Reproduction

Requirements: Python 3.10+ with `numpy`, `matplotlib`, `pandas` (see `requirements.txt`),
and a TeX installation providing `IEEEtran.cls`, `booktabs`, `tabularx`, `microtype`
(TinyTeX works).

```bash
# 1. parse the archived evidence (no network access needed)
python3 scripts/parse_evidence.py        # -> data/derived/*.csv|json

# 2. replay the Linux 3.3 splitter and validate against the archived boundaries
python3 scripts/numa_emulation_model.py # -> data/derived/replay_validation.json

# 3. 2026 host verification (single-node container; NOT a NUMA measurement)
python3 scripts/host_probe.py            # -> data/derived/host_probe.json

# 4. regenerate the figures
python3 scripts/make_figures.py          # -> figures/fig1_node_layout.*, fig2_allocation_skew.*

# 5. build the 4-page manuscript
bash scripts/compile_paper.sh            # -> paper/main.pdf
```

or simply `make all`.

## Provenance and honest limitations

- **Archived 2012 data only for the multi-node evidence.** The boot logs, configs, numactl
  and numastat outputs are from the author's 2012 study folder. They were re-parsed in 2026
  but not re-measured.
- **No ARM hardware measurement exists in this archive.** The Linux 3.3 `CONFIG_NUMA_EMU`
  hook lives in `arch/x86`. The manuscript therefore claims only an x86-32/64 UMA proxy
  characterization and lists board-level ARM measurements as future work.
- **64-bit node boundaries are a visual transcription** of the photographed console
  (`numa-64bit-success-node-4.jpg`, SHA-256 in `data/derived/screenshot_transcripts.md`).
  All other values come from text logs.
- **Raw e820/dmesg of the 3.3-rc2 sessions is not in the archive**; the replay reconstructs the
  present map as `[0, L)` with `L ∈ [3304, 3327]` MiB (the set that reproduces both archived
  layouts exactly).
- **`numastat` snapshots are single, non-isolated samples** from interactive sessions; no
  workload was recorded, so no performance claim is derived from them.
- **The 2026 host probe is single-node** (`Mems_allowed_list: 0`, no `sysfs` node directory)
  and cannot reproduce multi-node NUMA behaviour; it only verifies the measurement pipeline.

## ESL submission notes

Target: IEEE Embedded Systems Letters (ESL), **Traditional (subscription) route = $0** (no Open
Access / APC). The compiled `paper/main.pdf` is **4 pages including all figures, tables and
references**. See `notes/esl-submission-checklist.md` for the checklist, the AI-usage
disclosure statement, and a cover-letter draft.

## License

Apache-2.0 (`LICENSE`). The archived kernel logic referenced by the replay model is Linux
kernel source (GPL-2.0); no kernel source files are redistributed in this repository.
