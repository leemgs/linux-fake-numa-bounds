<p align="center">
  <img src="assets/repo-logo.svg" alt="linux-fake-numa-bounds logo" width="100%">
</p>

# linux-fake-numa-bounds

**Closed-Form Skew Bounds and DMA-Anchor Safety for Memory-Holey Linux NUMA Emulation**

Geunsik Lim · Sungkyunkwan University · <leemgs@g.skku.edu>

📊 **Visual guide:** [docs/README.md](docs/README.md) — boot-evidence dashboard, splitter replay, flat-sweep bounds and PCI-hole pathology figures.

Artifact snapshot for a 4-page IEEE Computer Architecture Letters (CAL) manuscript
(tag `cal-r5`; current revision `cal-r6`). It contains the archived 2012 boot evidence, verbatim upstream
Linux source snapshots (v3.3-rc2, v6.12, v7.4) with an anchor-check script, the
replay of the v3.3-rc2 x86 splitter, the analytical `L × N` sweep, a dual-splitter
model of the legacy v3.3-rc2 splitter and the generic `mm/numa_emulation.c`
merged in Linux 6.12 (one body, two ZONE_DMA32 anchors, four pathologies), derived
tables, figures, and the SHA-256 manifest (`data/derived/sha256sums.txt`).

Every number in the paper is traceable to `evidence/` (2012 logs/configs), the
upstream source snapshots in `upstream/` (checked by `scripts/verify_upstream.py`),
the scripts in `scripts/`, or `data/derived/host_probe.json` +
`data/derived/host_probe_config.json` (a 2026 single-node container check that is
explicitly *not* a NUMA or ARM measurement).

## Repository layout

```
evidence/                      own 2012 logs copied verbatim from the study folder
  benchmark-notes/             three dated 32-bit boot-test notes (2012-03-06/07, 04-02)
  config/                      two 3.3-rc2 configs, the 3.0.22 32-bit config, dmesg_* greps
  notes/                       32-bit 4-node session (dmesg/numactl/numastat/meminfo), source grep
  runtime/                     32-bit 8-node AMD 5600+ session (numactl/numastat/meminfo/uname)
upstream/                      verbatim Linux source snapshots (GPL-2.0) used for line-level checks
  v3.3-rc2/                    arch/x86/mm/numa_emulation.c, numa.c, include/asm/*, Kconfig, ...
  v6.12/                       mm/numa_emulation.c, numa_memblks.c, cma.c, drivers/base/arch_numa.c, ...
  v7.4/                        mm/numa_emulation.c, arch_numa.c, numa_memblks.c, Documentation/...
  commit_metadata.json         tags and commit hashes/urls
scripts/
  parse_evidence.py            parses evidence/ -> data/derived/*.csv|json
  numa_emulation_model.py      Python replay of split_nodes_interleave() + distance transform (v3.3-rc2)
  sweep_analysis.py            flat L x N analytical sweep (15,896 runs) + snap/big-node checks
  dualsplit_model.py           both upstream splitters (legacy x86, generic arch_numa) x 4 pathologies
  verify_upstream.py           55 source-anchor checks against upstream/ (hashes 32 files)
  host_probe.py                2026 host facts + first-touch/stream baseline (single node)
  host_config.py               2026 host kernel config snapshot (CONFIG_NUMA_EMU unset)
  make_figures.py              figures/fig1_node_layout.* and fig2_allocation_skew.*
  compile_paper.sh             pdflatex + bibtex + pdflatex x2 + 4-page check
  test_parse_evidence.py       unit tests for parse_evidence.py helpers
data/derived/                  generated CSV/JSON summaries + SHA-256 manifest + screenshot transcripts
figures/                       vector PDF (+PNG preview) figures; all figure/table text >= 7 pt
paper/                         main.tex, references.bib, main.pdf (4 pages exact)
notes/                         CAL/ESL checklists, R2–R6 response matrices, cover letter draft
Makefile                       one-command pipeline (see below)
```

## Key results (all from the archived evidence, upstream source, or committed scripts)

| Item | Value |
|---|---|
| Archive | Linux 3.3-rc2 / 3.2.9, 2012; 5 UMA x86 machines, 15 boot trials, 32-bit `numa=fake=4` |
| Boot outcomes | 5 clean successes on 2 machines (HP i7-2600 ×2 dates, Foxconn AMD 5600+ ×3), 1 boot with device-detection defects, 3 boots with NUMA inactive (message/config not archived), 6 early boot failures halted after decompressor output, cause undiagnosed (no control boot archived) |
| 32-bit 3.3-rc2 i7-2600 | spans 832/832/832/6456 MiB; numactl sizes 831/832/832/822 MB (sum 3,317 MB); MemTotal **3,282,192 kB = 3.13 GiB**; HIGHMEM64G/X86_PAE=y/y; present map captured only sub-4 GiB RAM (e820 dump/cmdline not archived) |
| 64-bit 3.3-rc2 i7-2600 | 2048/2816/2048/2040 MiB over the same 0x0–0x22f800000 (8952 MiB) span; full RAM distributed |
| 32-bit 3.2.9 AMD 5600+ | 8 nodes of 511–512 MiB, two CPUs per node, distance matrix 10/20; MemTotal 4,117,504 kB |
| 3.3-rc2 distance matrix | all 10 (distance transform maps every emulated node to the single physical node) |
| Fitted replay | **one fitted parameter** L ∈ [3304, 3327] MiB (used 3327 MiB) reproduces 6 interior boundaries + shared span end. 32-bit alone fits [3296, 3359] MiB; 64-bit alone fits [3304, 3327] MiB. L=3303 breaks the 64-bit n2 boundary (2016 vs 2048); L=3328 breaks n1 (2784 vs 2816) |
| Flat sweep | `[0,L)` flat only (no e820 holes, reserved, hotplug), L=2–64 GiB in 16 MiB steps **plus five off-grid anchors {3327, 8183, 8952, 12289, 16385} MiB** = 3,974 L per N, **15,896 runs** (pure 16 MiB grid would be 15,876). All pairs distance 10. Usable skew ≤ 1+32 MiB/S (max 1.031/1.0625/1.125/1.25 for N=2/4/8/16 at L=2080 MiB; worst Gini 0.0077/0.0152/0.0294/0.0556). **Snap pin applied 0/15,896** on flat maps (`snap_applied`; the snap branch condition holds only for the final node when L < 4 GiB, 516 runs = 129 L values x 4 N, and absorb clamps it to limit; 5/18/50/129 = boundaries coinciding with 4 GiB, not snaps). Big-node runs 1,987/2,979/3,475/3,723. Flat 8952 MiB N=4 → 2240/2240/2240/2232 MiB (1.004) vs archived span ratio 7.76 |
| Dual-splitter model | legacy v3.3-rc2 x86 splitter vs generic v6.12/v7.4 `mm/numa_emulation.c` (one body): x86 anchor `PFN_PHYS(MAX_DMA32_PFN)` = absolute 4 GiB; arch_numa anchor `memblock_start_of_DRAM()+SZ_4G` (5 GiB for DRAM base 0x4000_0000). Cross-checks: modern x86 model reproduces all 15,896 legacy flat layouts; arch_numa likewise in relative addresses |
| Pathologies (Table II of the letter) | x86 8 GiB PC map with PCI hole [3,4): N=4 usable 1.00 but span 1.57×; N=8 span 2.14×; N=7 snap; N=16 spans 3.29× and the default 256 MiB `cma=` window above 4 GiB straddles nodes **6/7** (CMA activation fails at a node boundary). Hole sweep (2,048 sizes, X=16–32768 MiB): usable ≤1.25, span up to 6.42×; snap fires 6/24/76/150. QEMU virt 4 GiB: anchor 5 GiB = DRAM top (unreachable); 8 GiB: 4×2048 MiB. Flat-map random CMA straddle probability s/S (256 MiB: 12.5/25/50/100 % for N=2/4/8/16 on 4 GiB) |
| Placement rules (in the letter) | R1 choose N ≤ P/(640 MiB) for ≤5 % usable skew and size containers by usable bytes; R2 anchor B = 4 GiB (x86) or DRAM start + 4 GiB (arch_numa), keep node ends ≥32 MiB from B; R3 keep CMA/reserved windows inside one node (align to S; straddle risk s/S) |
| Modern kernel | v6.12 merged generic path: `b0c4e27c6871`, `87482708210f`, `767507654c22`; `CONFIG_NUMA_EMU` depends on `NUMA_MEMBLKS`; reachable on ARM64/RISC-V via `GENERIC_ARCH_NUMA`; v3.5 commit `94c0dd3278dd` adds `numa=fake=N:d1,d2,...` distance lists; v7.4 carries the v6.14 pxm-map remap (`63db8170bf34`) and adds the uniform-mode under-allocation fix (`3a3fc1dfd6a9`) |
| 2026 host check | Linux 6.12.123 x86-64 guest, 4 vCPU AMD EPYC 9R14, MemTotal 3,840 MiB, `Mems_allowed_list=0`, no `/sys/devices/system/node`, `CONFIG_NUMA_EMU` not set, `CONFIG_CMA` not set; first-touch 2.90/2.78/2.73 µs per 4 KiB page (16/64/256 MiB), stream read 30.5/22.7/23.8 GB/s; **single-node only** |

## Reproduction — one command

Requirements: Python 3.10+ with `numpy`, `matplotlib`, `pandas` (see `requirements.txt`),
and a TeX installation providing `IEEEtran.cls`, `booktabs`, `tabularx`, `microtype`,
`hyperref` (TinyTeX works; `scripts/compile_paper.sh` adds `$HOME/.TinyTeX/bin/x86_64-linux`
or `/workspace/.TinyTeX/bin/x86_64-linux` to PATH when `pdflatex` is not found). The
page-count and `??` check in `compile_paper.sh` uses `pymupdf` and is skipped when it is
not installed.

```bash
make all
```

which runs, in order:

```bash
python3 scripts/verify_upstream.py       # 55 anchor checks vs upstream/ (hashes 32 files)
python3 scripts/parse_evidence.py        # -> data/derived/*.csv|json
python3 scripts/numa_emulation_model.py  # -> data/derived/replay_validation.json
python3 scripts/sweep_analysis.py        # -> data/derived/sweep_l_n.csv, sweep_summary.json
python3 scripts/dualsplit_model.py       # -> data/derived/dualsplit_validation.json, dualsplit_pathology_matrix.csv
python3 scripts/host_probe.py            # -> data/derived/host_probe.json (single-node; NOT a NUMA measurement)
python3 scripts/host_config.py           # -> data/derived/host_probe_config.json
python3 scripts/make_figures.py          # -> figures/fig1_node_layout.*, fig2_allocation_skew.*
# sha256 manifest over evidence scripts data/derived figures upstream -> data/derived/sha256sums.txt
bash scripts/compile_paper.sh            # -> paper/main.pdf (fails if >4 pages or unresolved '??'/'[?]')
```

Individual targets: `make verify`, `make parse`, `make model`, `make sweep`,
`make dualsplit`, `make host`, `make figures`, `make manifest`, `make paper`, and
`make clean` (removes LaTeX build files and page previews in `paper/`).

Tests:

```bash
python3 -m unittest discover -s scripts -p 'test_*.py'
```

The parser tests cover screenshot-hash recovery and sparse or out-of-order NUMA node IDs.

`scripts/verify_upstream.py` (55 anchor checks) is the main consistency check of the
source claims; `make manifest` must be re-run after any change under `evidence/`,
`scripts/`, `data/derived/`, `figures/` or `upstream/` so that
`data/derived/sha256sums.txt` stays current.

Notes on `host_probe.py`: it measures this machine only. `make all` therefore
regenerates `data/derived/host_probe.json` for the machine on which it is run;
the numbers quoted in the letter are from the 2026-12-26 run (recorded in the
same JSON and in `data/derived/host_probe_config.json`). All other targets are
deterministic and offline.

## Provenance and honest limitations

- **Archived 2012 data only for the multi-node evidence.** The boot logs, configs, numactl
  and numastat outputs are from the author's 2012 study folder. They were re-parsed in 2026
  but not re-measured.
- **The 32-bit 3.13 GiB MemTotal is an unexplained single-boot memory-recognition anomaly.**
  `HIGHMEM64G`/`X86_PAE` were enabled and `MAX_DMA32_PFN` (= 4 GiB >> PAGE_SHIFT) encodes the
  4 GiB boundary; raw e820 and boot cmdline are not archived. With the same present map as the
  64-bit run, the v3.3-rc2 code predicts the same 2048/2816/2048/2040 MiB split.
- **Six early boot failures are not attributed to `numa=fake`.** Their console stopped after
  "Booting the kernel." before `numa_setup()`/`numa_emulation()` ran, and no control boot
  without `numa=fake` is archived. The Atom "NUMA inactive" note lacks exact dmesg and kernel
  config; `dummy_numa_init()` is the intended NUMA-less fallback.
- **Replay is a one-parameter fit, not independent validation.** Raw e820 is missing, so the
  present-RAM end L is fitted over [3304, 3327] MiB across six interior boundaries.
- **No ARM measurement exists in this archive, and no 6.12 QEMU boot was run for this letter.**
  The generic path (v6.12+) and the arch_numa anchor are established from upstream source and a
  Python port (`scripts/dualsplit_model.py`); a QEMU boot and board-level measurements are left
  to the follow-up paper, as stated in the letter.
- **64-bit node boundaries are a visual transcription** of the photographed console
  (`numa-64bit-success-node-4.jpg`, SHA-256 in
  `data/derived/screenshot_transcripts.md`; the image is not redistributed).
- **`numastat` snapshots are single, non-isolated samples**; counters are cumulative
  page-allocation events, not resident memory.
- **The 2026 host probe is single-node** and cannot reproduce multi-node NUMA behaviour.

## CAL submission notes

Target: IEEE Computer Architecture Letters (CAL, `LCA`), **Traditional (subscription) route = $0**
(do not select Open Access; 2026 hybrid OA APC is $2,800). Submitted letters must be **4 pages or
fewer including all figures, tables, and references**; submissions exceeding this are returned
without review. Mandatory Overlength Page Charges are **$220/page** for accepted final layouts
exceeding 4 pages. The compiled `paper/main.pdf` is **4 pages exact** (`cal-r6`): R6 fixes all five points of the R5 blind review (W1 snap ends 3072/3104 MiB; W2 Theorem 1 rho in [0,q] and <= bounds; W3 snap_applied vs branch wording; W4 IEEE PSB 8.2.1.B.10 acknowledgment naming AI type, role and Sections I--VI; W5 URL/abstract/Table II caption/v7.4/31+metadata wording). R5: R4 fixed the
R3 review's W1--W5 and added Theorem 1 (closed-form usable-size envelope), the exact snap
predicate and the ARM64 anchor/CMA guard; R5 reframes the letter in research prose (research
questions RQ1--RQ3, falsifiable hypotheses H1--H4, validity/threats analysis, generalized
implications P1--P3) and fills both page-4 columns (left 100 %, right 94.9 % of the 693-pt
text height, Overfull 0, unresolved 0) by tightening leading by 2.5 % (`\linespread{0.975}`)
and compressing prose; every number from R4 is retained (only added: the 75,776-node
snap-predicate check). See `notes/cal-submission-checklist.md` for policy links and
the cover-letter draft, `notes/cal-r6-response-matrix.md` for the R6 revision record, `notes/cal-r5-response-matrix.md` for R5,
`notes/cal-r4-response-matrix.md` for the point-by-point response to the R3 blind review,
and `notes/cal-r3-response-matrix.md` for R2.

## License

MIT (`LICENSE`) for this repository's code, data, figures and manuscript. Files under
`upstream/` are verbatim Linux kernel sources and remain **GPL-2.0**; they are included only to
make the line-level source checks reproducible.
