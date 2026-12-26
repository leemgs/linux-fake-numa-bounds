# numa-emulation-uma

**Boot-Time Topology and Memory Skew of Linux `numa=fake` on x86 UMA Hosts**

Geunsik Lim · Samsung Electronics · <leemgs@gmail.com>

This repository is the artifact snapshot for a 4-page IEEE Computer Architecture
Letters (CAL) manuscript. It contains the archived 2012 boot evidence, the
Linux v3.3-rc2 source-derived replay of `split_nodes_interleave()`, an analytical
`L × N` sweep script, derived tables, figures, and the SHA-256 manifest
(`data/derived/sha256sums.txt`). Every number is traceable to `evidence/`
(2012 logs/configs), the Linux v3.3-rc2 source snapshot, reproducible scripts in
`scripts/`, or `data/derived/host_probe.json` (a 2026 single-node container
check that is explicitly *not* a NUMA or ARM measurement).

## Repository layout

```
evidence/                      own 2012 logs copied verbatim from the study folder
  benchmark-notes/             three dated 32-bit boot-test notes (2012-03-06/07, 04-02)
  config/                      two 3.3-rc2 configs, the 3.0.22 32-bit config, dmesg_* greps
  notes/                       32-bit 4-node session (dmesg/numactl/numastat/meminfo), source grep
  runtime/                     32-bit 8-node AMD 5600+ session (numactl/numastat/meminfo/uname)
scripts/
  parse_evidence.py            parses evidence/ -> data/derived/*.csv|json
  numa_emulation_model.py      Python replay of split_nodes_interleave() + distance transform
  sweep_analysis.py            L=2..64 GiB x N={2,4,8,16} analytical sweep (15,896 runs)
  host_probe.py                2026 host facts + first-touch/stream baseline (single node)
  make_figures.py              figures/fig1_node_layout.* and fig2_allocation_skew.*
  compile_paper.sh             pdflatex + bibtex + pdflatex x2 + 4-page check
data/derived/                  generated CSV/JSON summaries + SHA-256 manifest + screenshot transcripts
figures/                       vector PDF (+PNG preview) figures, all figure text >= 7 pt
paper/                         main.tex, references.bib, main.pdf (4 pages exact)
notes/cal-submission-checklist.md   CAL policy notes, $0 Traditional route, cover letter draft
```

## Key results (all from the archived evidence, verified source, or committed scripts)

| Item | Value |
|---|---|
| Archive | Linux 3.3-rc2 / 3.2.9, 2012; 5 UMA x86 machines, 15 boot trials, 32-bit `numa=fake=4` |
| Boot outcomes | 5 clean successes on 2 machines (HP i7-2600 ×2 dates, Foxconn AMD 5600+ ×3), 1 boot with device-detection defects, 3 boots with NUMA inactive (message/config not archived), 6 early boot failures halted after decompressor output, cause undiagnosed (no control boot archived) |
| 32-bit 3.3-rc2 i7-2600 | spans 832/832/832/6456 MiB; numactl sizes 831/832/832/822 MB (sum 3,317 MB); MemTotal **3,282,192 kB = 3.13 GiB** (not 3.3 GiB); HIGHMEM64G/X86_PAE=y/y; present map captured only sub-4 GiB RAM (e820 dump/cmdline not archived) |
| 64-bit 3.3-rc2 i7-2600 | 2048/2816/2048/2040 MiB over the same 0x0–0x22f800000 (8952 MiB) span; full RAM distributed |
| 32-bit 3.2.9 AMD 5600+ | 8 nodes of 511–512 MiB, all CPUs (0 1) in every node, distance matrix 10/20; MemTotal 4,117,504 kB |
| 3.3-rc2 distance matrix | all 10 (distance transform maps every emulated node to the single physical node) |
| Fitted replay | **one fitted parameter** L ∈ [3304, 3327] MiB (used 3327 MiB) reproduces 6 interior boundaries + shared span end: 832/1664/2496/8952 and 2048/4864/6912/8952 MiB. 32-bit layout alone fits [3296, 3359] MiB; 64-bit alone fits [3304, 3327] MiB. L=3303 breaks the 64-bit n2 boundary (2016 vs 2048); L=3328 breaks n1 (2784 vs 2816). 8-node check is numactl size-only (511–512 MB vs predicted 8 × 512 MiB) |
| Analytical sweep | flat present [0,L), L=2–64 GiB (16 MiB grid), N={2,4,8,16}, 15,896 runs: all pairs distance 10; max max/min span ratio 1.031/1.063/1.125/1.25 and worst Gini 0.0077/0.0152/0.0294/0.0556; 4 GiB snap in 5/18/50/129 runs; big-node extra in 1,987/2,979/3,475/3,723 runs; fully present 8952 MiB N=4 gives 2240/2240/2240/2232 MiB (ratio 1.004) vs archived 6456/832 ratio 7.76 |
| Allocation counters | i7-2600 4-node: node 0 = 52.6 % of 800,913 allocations; 25,193 `numa_miss` at node 1 ↔ 25,200 `numa_foreign` at node 0 (3.15 %); interleave_hit 3,395 (i7) vs 3,348 (AMD). AMD 5600+ 8-node: node 0 = 99.80 % of 1,525,328 `numa_hit` |
| 2026 host check | Linux 6.12.123 x86-64 guest, 4 vCPU AMD EPYC 9R14, 4 GiB, `Mems_allowed_list=0`, no `/sys/devices/system/node`; first-touch 2.90/2.78/2.73 µs per 4 KiB page (16/64/256 MiB), stream read 30.5/22.7/23.8 GB/s; **single-node only** |

## Reproduction

Requirements: Python 3.10+ with `numpy`, `matplotlib`, `pandas` (see `requirements.txt`),
and a TeX installation providing `IEEEtran.cls`, `booktabs`, `tabularx`, `microtype`
(TinyTeX works).

```bash
# 1. parse the archived evidence (no network access needed)
python3 scripts/parse_evidence.py        # -> data/derived/*.csv|json

# 2. replay the Linux v3.3-rc2 splitter; check boundary fit and sensitivity
python3 scripts/numa_emulation_model.py  # -> data/derived/replay_validation.json

# 3. analytical L x N sweep (15,896 splitter runs)
python3 scripts/sweep_analysis.py        # -> data/derived/sweep_l_n.csv, sweep_summary.json

# 4. 2026 host verification (single-node container; NOT a NUMA measurement)
python3 scripts/host_probe.py            # -> data/derived/host_probe.json

# 5. regenerate figures (all labels >= 7 pt in print)
python3 scripts/make_figures.py          # -> figures/fig1_node_layout.*, fig2_allocation_skew.*

# 6. build the 4-page manuscript
bash scripts/compile_paper.sh            # -> paper/main.pdf (checks pages<=4 and no '??')
```

or simply `make all`.

## Provenance and honest limitations

- **Archived 2012 data only for the multi-node evidence.** The boot logs, configs, numactl
  and numastat outputs are from the author's 2012 study folder. They were re-parsed in 2026
  but not re-measured.
- **The 32-bit 3.13 GiB MemTotal is an unexplained single-boot memory-recognition anomaly.**
  `HIGHMEM64G`/`X86_PAE` were enabled and `MAX_DMA32_PFN` is 4 GiB on x86-32; raw e820 and
  boot cmdline are not archived. With the same present map as the 64-bit run, the v3.3-rc2
  code predicts the same 2048/2816/2048/2040 MiB split. The archived 832/832/832/6456 layout
  must not be described as an inherent 32-bit property.
- **Six early boot failures are not attributed to `numa=fake`.** Their console stopped
  after "Booting the kernel." before `numa_setup()`/`numa_emulation()` ran, and no control
  boot without `numa=fake` is archived. The Atom "NUMA inactive" note lacks exact dmesg and
  kernel config; `dummy_numa_init()` is the intended NUMA-less fallback.
- **Replay is a one-parameter fit, not independent validation.** Raw e820 is missing, so
  present RAM end L is fitted over [3304, 3327] MiB across six interior boundaries (the
  shared span end 8952 MiB is not independent). The 8-node run is compared by numactl sizes
  only; no boundary dump exists for it.
- **No ARM hardware measurement exists in this archive.** The Linux v3.3 `CONFIG_NUMA_EMU`
  hook lives in `arch/x86`; generic/arm64 patches posted in 2024 (Wang et al.; Canal &
  Ursulin) are cited only as verified LKML proposals, not merged mainline measurements.
- **64-bit node boundaries are a visual transcription** of the photographed console
  (`numa-64bit-success-node-4.jpg`, SHA-256 in
  `data/derived/screenshot_transcripts.md`). All other values come from text logs.
- **`numastat` snapshots are single, non-isolated samples** from interactive sessions; no
  workload was recorded, so no performance claim is derived from them. Counters are
  cumulative page-allocation events, not resident memory.
- **The 2026 host probe is single-node** (`Mems_allowed_list: 0`, no sysfs node directory)
  and cannot reproduce multi-node NUMA behaviour; it only verifies the measurement pipeline.

## CAL submission notes

Target: IEEE Computer Architecture Letters (CAL, `LCA`), **Traditional (subscription) route = $0**
(do not select Open Access; 2026 hybrid OA APC is $2,800). Submitted letters must be **4 pages or
fewer including all figures, tables, and references**; submissions exceeding this are returned
without review. Mandatory Overlength Page Charges are **$220/page** for accepted final layouts
exceeding 4 pages. The compiled `paper/main.pdf` is **4 pages exact**. See
`notes/cal-submission-checklist.md` for policy links, checklist, AI disclosure text, and the
cover-letter draft. The sentence-by-sentence response to the prior ESL review is in
`notes/cal-r2-sentence-by-sentence-response.md`.

## License

Apache-2.0 (`LICENSE`). The archived kernel logic referenced by the replay model is Linux
kernel source (GPL-2.0); no kernel source files are redistributed in this repository.
