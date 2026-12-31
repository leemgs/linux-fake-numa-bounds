# IEEE Embedded Systems Letters (ESL) — submission checklist and cover letter

- **Manuscript**: *NUMA Emulation on UMA Embedded Platforms: Boot-Time Characterization of Linux `numa=fake`*
- **Repository**: <https://github.com/leemgs/numa-emulation-uma> (private until submission)
- **Venue**: IEEE Embedded Systems Letters (ESL) — hybrid journal
- **Cost route**: **Traditional (subscription) = $0 (₩0)**. Do **not** select Open Access
  (2026 OA APC ≈ $2,800). Overlength charges ($125/page) apply only post-acceptance if the
  final paper exceeds 4 pages; initial submissions above 4 pages are returned without review.
- **Status**: prepared locally on 2026-12-26. **Not submitted.** The IEEE Author Portal
  submission is the author's action (not performed by the assistant).

## 1. Mandatory requirements (avoid desk rejection)

| # | Requirement | Status | Evidence |
|---|---|---|---|
| 1 | **≤ 4 pages** including all figures, tables and references (IEEEtran, two-column, 10-pt) | ✅ 4 pages | `paper/main.pdf`; `scripts/compile_paper.sh` checks page count with pymupdf and fails if > 4 |
| 2 | Clear, concise English | ✅ | `paper/main.tex`; IEEEtran journal format |
| 3 | **≤ 5 keywords** | ✅ 5 | *Linux NUMA emulation; memory containers; embedded multi-core; UMA architecture; boot-time characterization* |
| 4 | **Qualitative and/or quantitative comparison with closely related prior work** | ✅ | Section II + Table I (Bligh 2004, Kleen 2004, Lameter 2006, Majó & Gross 2011, Blagodurov et al. 2011 ATC/OLS, Heo 2011, Rientjes Linux doc, Corbet 2012) |
| 5 | **Acknowledgments include AI-usage disclosure** (tool names + exact roles) | ✅ | Acknowledgments, final section of `main.tex` |
| 6 | Strict research ethics: no fabricated numbers / experiments / citations | ✅ | Every number traceable to `evidence/` (2012 archive), the archived Linux 3.3 source snapshot, or `data/derived/host_probe.json` (2026 host check); no ARM performance claim is made |
| 7 | Single-anonymous review; author affiliation as on the manuscript title page | ✅ | Sungkyunkwan University, Suwon, Republic of Korea; leemgs@g.skku.edu |
| 8 | Not under concurrent submission; no overlap with the author's other in-prep letters | ✅ (to confirm at submission) | This letter uses the 2012 `03-study/study-numa-on-embedded-arm` archive only |
| 9 | Video Graphical Abstract (video + caption ≤ 1,800 chars + overlay image) | ⬜ not required initially; **required at Minor Revision** | plan below |
| 10 | Submit through IEEE Author Portal | ⬜ **author action** | — |

### Pre-submission quick checks (author)

- [ ] Open `paper/main.pdf` and confirm it is the 4-page version (sha256 recorded at handoff).
- [ ] In the IEEE Author Portal choose **Traditional** (not Open Access) submission type.
- [ ] Paste title, abstract, 5 keywords, author affiliation + ORCID.
- [ ] Upload `paper/main.pdf` (and LaTeX source if requested) and the cover letter below.
- [ ] Decide when to flip the GitHub repository from **private** to **public** (before or at submission).
- [ ] Confirm no other manuscript of the author overlaps this archive.

## 2. Provenance table (what backs every number)

| Source | What it backs |
|---|---|
| `evidence/benchmark-notes/*.txt` (2012-03-06, 03-07, 04-02) | Boot matrix: 5 machines × 3 dates = 15 trials; outcomes (2/5, 2/5, 1/5 clean successes) |
| `evidence/notes/numa-32bit-test-config-summary-20120223.txt` | 32-bit 3.3-rc2 i7-2600 session: Faking spans 832/832/832/6456 MiB, numactl sizes 831/832/832/822 MB, distance all-10, numastat, MemTotal 3,282,192 kB |
| `numa-screenshot/numa-64bit-success-node-4.jpg` (transcribed in `data/derived/screenshot_transcripts.md`) | 64-bit 3.3-rc2 node spans 2048/2816/2048/2040 MiB |
| `evidence/runtime/*.txt` (AMD 5600+, 3.2.9) | 8 × 511–512 MiB nodes, cpus 0 1 per node, distance 10/20, numastat (node 0 = 99.80 % of 1,525,328 hits), MemTotal 4,117,504 kB |
| `evidence/config/config-3.3.rc2-*` | Table III (Kconfig comparison 32-bit vs 64-bit) |
| Linux 3.3 source snapshot (`arch/x86/mm/numa*.c`, archived in the study folder) | Mechanism in Section III; constants in the replay model |
| `scripts/numa_emulation_model.py` → `data/derived/replay_validation.json` | Exact replay of all 8 archived node boundaries (L ∈ [3304, 3327] MiB present-map reconstruction) |
| `scripts/host_probe.py` → `data/derived/host_probe.json` | 2026 Linux 6.12 host check (single node; first-touch 2.90/2.78/2.73 µs per 4 KiB page; stream read 30.5/22.7/23.8 GB/s) — **not** a NUMA/ARM measurement |

## 3. AI usage disclosure (as printed in the Acknowledgments)

> During the preparation of this work, the author used Pickle, an AI assistant, for the
> following tasks: parsing the archived logs and configuration files, implementing the
> analysis and replay scripts, generating the figures, looking up and verifying
> bibliographic references, and drafting and formatting the manuscript text. All
> measurements come from the archived 2012 logs and the 2026 host probe executed by the
> published scripts; the author reviewed and verified the content and takes full
> responsibility for the work.

## 4. Cover letter (draft)

> Dear Editor-in-Chief,
>
> I am pleased to submit the manuscript **"NUMA Emulation on UMA Embedded Platforms:
> Boot-Time Characterization of Linux `numa=fake`"** for consideration as a Research Letter
> in *IEEE Embedded Systems Letters*.
>
> Embedded multi-core SoCs are almost universally UMA, yet NUMA-style memory placement and
> containment are attractive for workload isolation and for avoiding OOM/LMK kills. Linux's
> `numa=fake` boot option creates emulated NUMA nodes on UMA machines, and the 2011 x86 NUMA
> unification made the mechanism available to 32-bit kernels — the class relevant to
> ARMv7-era embedded SoCs. This letter provides, to my knowledge, the first boot-time
> characterization of that 32-bit emulation path.
>
> **Contributions.** (i) A source-level account of the Linux 3.3 x86-32/64 emulation path:
> the 32 MiB-granularity splitter, the 4 GiB ZONE_DMA32 boundary rule, the 32-bit
> DISCONTIGMEM pfn-to-node map, CPU-to-node mapping, and the distance-table transform.
> (ii) Boot-time evidence from 15 archived 2012 trials on five UMA x86 machines, including
> the first reported node spans, node sizes, CPU membership and distance matrices for the
> 32-bit and 64-bit runs on the same machine (832/832/832/6456 MiB vs
> 2048/2816/2048/2040 MiB for one 8952 MiB span). (iii) An independent Python replay that
> reproduces all eight archived node boundaries exactly, plus archived `numastat` counters
> showing allocation concentration on node 0 (99.80 % on the 8-node system). (iv) A 2026
> Linux 6.12 host check that records the limits of reproducing multi-node behaviour on a
> single-node container.
>
> **Relation to prior work.** The letter explicitly compares with the Linux NUMA foundations
> (Bligh et al., OLS 2004; Kleen, 2004; Lameter, 2006), NUMA multicore studies (Majó &
> Gross, ISMM 2011; Blagodurov et al., USENIX ATC 2011 and OLS 2011), the 32-bit emulation
> enablement patchset (Heo, 2011), the `numa=fake` + cpusets documentation (Rientjes), and
> AutoNUMA (Corbet, 2012); see Table I. The key differences are the 32-bit boot-time
> evidence across multiple UMA boards and a quantified account of what the emulated
> topology does (and does not) expose: every emulated node lists all CPUs and the 3.3
> distance transform makes all node pairs local (10), so remote-memory effects cannot be
> exercised.
>
> **Scope and limitations (stated in the manuscript).** The empirical evidence is an
> archived 2012 campaign on x86 UMA machines; no ARM board in the archive runs `numa=fake`,
> and the letter makes no performance claim. The replay and the released analysis scripts
> make every reported number reproducible. A board-level ARM measurement with a patched
> arch/arm emulation path is identified as the natural next step.
>
> **Submission details.** This manuscript is not under consideration elsewhere and does not
> overlap with any other submission by the author. I request the **Traditional
> (subscription) publication route**, with no Open Access fee. The manuscript is 4 pages
> including all figures, tables and references, has 5 keywords, and includes the required
> AI-usage disclosure in the Acknowledgments. An artifact repository with the archived
> evidence, parsers, replay model, figures and manuscript sources accompanies the paper.
>
> Thank you for considering this submission.
>
> Sincerely,
> Geunsik Lim
> Sungkyunkwan University, Suwon, Republic of Korea
> leemgs@g.skku.edu

## 5. Minor-revision plan: Video Graphical Abstract

ESL requires a Video Graphical Abstract at the Minor Revision stage (not at initial
submission). Draft plan:

- 30–60 s silent-narrated screen recording: (1) one-line problem (UMA SoC, memory
  containers); (2) animated node map — 32-bit 832/832/832/6456 vs 64-bit
  2048/2816/2048/2040 over the same span (from Fig. 1); (3) one chart of the numastat
  concentration (Fig. 2); (4) closing line: memory-only nodes, all-local distances,
  replay-exact, ARM board measurement next.
- Caption (≤ 1,800 characters) derived from the Abstract.
- Overlay image: Fig. 1 (or a composite of Fig. 1 + Fig. 2).

## 6. What would further strengthen the work before the actual portal submission

1. **Board-level ARM test**: patch an arch/arm (or arm64) NUMA-emulation path (there is
   no `CONFIG_NUMA_EMU` hook in the archived x86-only implementation), boot with
   `numa=fake=N`, and record per-node first-touch latency/bandwidth, mempolicy isolation
   and OOM/LMK behaviour. This turns the proxy characterization into a direct embedded
   result.
2. **Raw e820/dmesg capture** of the 3.3-rc2 sessions, to pin the reconstructed low-memory
   top `L` (currently constrained to 3304–3327 MiB) to a single value.
3. **Repeated, workload-labelled `numastat` runs** (with confidence intervals) rather than
   the single interactive snapshots preserved in the archive.
