# CAL R3 — point-by-point response to the R2 blind review

Manuscript: *Linux `numa=fake` Revisited: Boot-Time Topology, Skew Bounds, and Placement Rules on x86 and ARM64* (`paper/main.pdf`, 4 pages exact, tag `cal-r3`).
Review: `downloaded` R2 blind review of 2026-12-26 (Overall 3.5, Major Revision, 4-page scope).

| R2 item | Status | Where fixed in the R3 letter / artifact |
|---|---|---|
| W1(a) artifact repository private; raw e820/cmdline absent | **Partly — author action** | Repository still private (author must flip to public at submission). Letter title footnote + §VI state the artifact URL and tag `cal-r3`; all files named there exist in this repo. Raw e820/cmdline absence is stated (§IV-B). |
| W1(b) exact L grid of the sweep; 15,896 vs 15,876; snap criterion | Fixed | §V-B: flat maps only, L=2–64 GiB in 16 MiB steps (3,969) + off-grid anchors {3327, 8183, 8952, 12289, 16385} MiB = 3,974 per N, 15,896 runs (pure grid 15,876). Snap branch fires 0/15,896; 5/18/50/129 are boundaries coinciding with 4 GiB. Artifact: `data/derived/sweep_summary.json` (`grid_base_points_per_N`, `grid_extra_L_mib`, `snap_applied_rows=0`), `scripts/sweep_analysis.py`. |
| W1(c) console transcription public link | Partly | §VI gives file name, SHA-256 prefix/suffix and `data/derived/screenshot_transcripts.md`; the original JPG is not redistributed. |
| W2(i) v6.12 generic path (`b0c4e27c6871`, `87482708210f`, `767507654c22`), `CONFIG_NUMA_EMU`←`NUMA_MEMBLKS`, `GENERIC_ARCH_NUMA` ARM64/RISC-V, kernel-parameters | Fixed | §V-D first paragraph; §V-C "Two real splitters" (paths `drivers/base/arch_numa.c` v6.12, `mm/arch_numa.c` v7.4). Source snapshots and anchor checks: `upstream/`, `scripts/verify_upstream.py` (46/46). |
| W2(ii) v3.5 `94c0dd3278dd` distance list; "cannot emulate CXL tiers" scope | Fixed | §V-D: `numa=fake=N:d1,d2,...` explicit distances remain in v6.12/v7.4; all-local 10 is the UMA default, not a limit; explicit distances can model CXL-like latency tiers at node-pair granularity (no bandwidth/HMAT). |
| W2(iii) arch hook `numa_emu_dma_end()` difference | Fixed | §V-C (b), §V-A/§V-B anchored at B; Table II and pathologies (3). Quantified in `data/derived/dualsplit_validation.json` (QEMU virt DRAM base 0x4000_0000: anchor 5 GiB). |
| W2(iv) 6.12 `numa=fake` boot not performed | **Deferred (stated)** | §VI: a 6.12+ QEMU boot needs no arch patch and is left to the follow-up paper; no boot was run here (zero bluffing). |
| W3(a) Fig. 2(b) vs §IV-C `numa_hit`/`other_node` | Fixed | Fig. 2(b) y-label "numa_hit = other_node"; §IV-C: for nodes 1–7 `local_node` is zero, so the 403–560 `numa_hit` events are all `other_node` (columns coincide). Caption states this. |
| W3(b) abstract distance-10 qualifier | Fixed | Abstract: "The 3.3-rc2 32-bit boot lists all eight CPUs in every node, all pairs at distance 10 (3.2.9: off-diagonal 20)"; §IV-B notes the 64-bit console shows only "Faking node" lines. |
| W3(c) `MAX_DMA32_PFN is 4 GiB` | Fixed | §III-A: `MAX_DMA32_PFN` (4 GiB >> PAGE_SHIFT) encodes absolute 4 GiB; `CONFIG_ZONE_DMA32` is unset on x86-32 yet the constant is still read. |
| W3(d) flat-map qualifier | Fixed | Abstract "Across 15,896 flat runs..."; §V-B heading and first sentence "(flat maps only) — no e820 holes, reserved regions or hotplug". |
| W4 sweep generality (holes, CMA, snap) | Fixed + extended | New §V-C dual-splitter model: 2,048 hole sizes (usable ≤1.25, span up to 6.42×, snap 6/24/76/150), x86 PCI-hole scenarios, CMA straddle (default `cma=256M` window straddles nodes 6/7 on the 8G hole map at N=16), random straddle probability s/S. Tool: `scripts/dualsplit_model.py`. |
| W5 table fonts ≥7 pt, legend symbols, metadata | Fixed | Table I/II captions use `\upshape` (8.0 pt; no small caps or superscripts), table bodies 7.97 pt; PDF min font in floats 7.01 pt (Fig. 1). `\hypersetup` sets title, author, subject, keywords. |
| W6 refs [3] and [10] URLs | Fixed | [3] `.../v3.3-rc2/Documentation/x86/x86_64/fake-numa-for-cpusets` (no `.txt`); [13] (old [10]) `https://github.com/torvalds/linux/tree/v6.12/tools/testing/cxl`. All three URLs in `paper/references.bib` returned HTTP 200 on 2026-12-26. |
| Minor 1 `MAX_DMA32_PFN` wording | Fixed | §III-A. |
| Minor 3 abstract qualifiers | Fixed | Abstract. |
| Minor 4 grid + flat-only | Fixed | §V-B. |
| Minor 5 photo location / SHA | Fixed | §VI. |
| Minor 7 Table II symbols (✓†◦×∗) | Fixed | Letter codes S/D/N/F; `$^*$` removed; caption legend in plain prose. |
| Minor 8 Fig. 1 lane order and hole strip | Fixed | Lanes (a)–(c) top-down; hatched strip denotes the 769 MiB hole [3327, 4096) MiB inside 64-bit node 1. |
| Minor 9 `big` node remainder definition | Fixed | §III-A: `big = floor(kN/32 MiB)` with `k = size mod 32 MiB`. |
| Minor 10 `__apicid_to_node` named | Fixed | §III-B. |
| Minor 11 "arm64 must be patched" | Fixed | Removed; §VI now says no arch patch is needed on 6.12+. |
| Minor 12 AI disclosure wording | Fixed | §Acknowledgments (shorter; "published scripts" retained because the artifact is the published location). |
| Minor 13 PDF metadata | Fixed | `\hypersetup{pdftitle, pdfauthor, pdfsubject, pdfkeywords}`. |
| Minor 14 full artifact commit hash | Partly | Tag `cal-r3` is cited; full 40-char hash is in the release notes of the artifact, not in the 4-page letter. |
| Minor 15 7-event gap (25,193 vs 25,200) | Fixed | §IV-C: per-CPU `s8` `vm_stat_diff` sampling artifact (`mm/vmstat.c`). |
| Minor 16 4G HP vs 8952 MiB span | Fixed | Table I caption: "The 4G entry is RAM as recorded; the 2012-02-23 3.3-rc2 i7-2600 session spans 8952 MiB." |
| Q1–Q5 | Answered in text | Q1 §V-B; Q2 §IV-C + Fig. 2; Q3 §V-C/§V-D/§VI; Q4 §IV-B (MemTotal−numactl−L relation: 112 MiB, 122 MiB); Q5 §V-B/§V-C. |

## New in R3 beyond the R2 fixes

- **Dual-splitter model** of the two real C splitters (v3.3-rc2 x86 and v6.12/v7.4 generic `mm/numa_emulation.c`), ported from `upstream/` with 46 anchor checks and exact cross-checks (modern x86 model == legacy on all 15,896 flat runs; arch_numa likewise in relative addresses).
- **Four memory-map pathologies** quantified across x86 (DRAM base 0) and ARM64 QEMU virt (DRAM base 0x4000_0000): present-map holes, DMA32 snap, arch anchor, CMA/reserved straddle.
- **Three design rules** (R1 capacity, R2 anchor, R3 straddle) in §V-C.
- **Snap correction**: on flat maps the snap branch fires 0/15,896 (the old 5/18/50/129 count boundaries coinciding with 4 GiB).
- **MIT license**, `upstream/` source snapshots (GPL-2.0), `scripts/verify_upstream.py`, `scripts/dualsplit_model.py`, `scripts/host_config.py`, `make all` one-command reproduction, SHA-256 manifest.

## Still open (not fixable in this run)

1. Repository visibility: author must make GitHub public (or add an anonymous read-only link / Zenodo DOI) before submission — the letter's artifact claims depend on it.
2. 6.12+ x86-64 and arm64 QEMU `numa=fake` boot: planned for the follow-up IEEE TC paper.
3. Original 2012 e820/dmesg dump and boot cmdline: not archived; the L fit and the 32-bit anomaly explanation stand as documented.
4. Full 40-char artifact commit hash in the letter: the tag `cal-r3` is cited instead.
