# IEEE Computer Architecture Letters (CAL) — submission checklist and cover letter (R4)

- **Manuscript (R4)**: *Linux `numa=fake` Revisited: Boot-Time Topology, Skew Bounds, and Placement Rules on x86 and ARM64*
- **Venue**: IEEE Computer Architecture Letters (CAL, `LCA`)
- **Repository**: <https://github.com/leemgs/numa-emulation-uma> (artifact snapshot, tag `cal-r4`; **currently private — author must set public or provide an anonymous read-only link before/at submission**)
- **Cost route**: **Traditional (subscription) = $0**. Do **not** select Open Access.
- **Status**: prepared locally on 2026-12-26. **Not submitted.** The IEEE Author Portal submission is the author's action (not performed by the assistant).
- **Prior round**: R2 blind review (Overall 3.5, Major Revision, 4-page scope) → response matrix in `notes/cal-r4-response-matrix.md`.

## 1. Official CAL policy verification (checked 2026-12-26)

| Item | Verified policy / source |
|---|---|
| Manuscript length | **4 pages or fewer including all figures, tables, and references.** Submissions exceeding this will be returned without review. CAL Author Information: <https://www.computer.org/csdl/journal/ca/write-for-us/15055> |
| Overlength charges | Mandatory Overlength Page Charges (MOPC) apply after final editing/layout: Letters have a regular limit of four formatted pages including references and author biographies; **any pages or fraction exceeding the limit are $220/page**. Overlength policy: <https://www.computer.org/csdl/journal/ca/write-for-us/201984> |
| Publication model / APC | Hybrid journal: traditional manuscript submission or author-paid Open Access. **Traditional route: $0 APC.** 2026 IEEE APC list: CAL (`LCA`) hybrid OA fee **$2,800**, overlength **$220/page**, 4 pages allowed without overlength charge. (A 2027 list shows OA $2,995; Traditional remains $0. Confirm the current portal fee when submitting.) |
| Template | IEEE Template Selector; built with `IEEEtran.cls` (`[journal]`, 10-pt, two-column). |
| Scope | CAL explicitly welcomes "architecture modeling, simulation methodologies, and tools; evaluation and measurement of real computing systems" and memory systems architecture. |
| Concurrent submission | Prohibited per IEEE Computer Society policy; author must confirm this letter is not under review elsewhere and does not overlap prior publications of the 2012 archive. |
| AI disclosure | IEEE policy (PSPB 8.2.1.B.10) requires disclosure in **Acknowledgments**: identify the AI system, the sections where it was used, and the level of use. Our Acknowledgments does this. |
| Anonymity | CAL is single-anonymous (IEEE default): authors/affiliation remain on the title page. |

## 2. Mandatory pre-submission checks (desk-reject guard, R3)

| # | Requirement | Status | Evidence / action |
|---|---|---|---|
| 1 | **Exactly 4 pages** including figures/tables/references/AI disclosure | ✅ | `paper/main.pdf` pages = 4; `scripts/compile_paper.sh` fails if >4 or unresolved `??` / `[?]` |
| 2 | **Traditional ($0)** selected in portal | ⬜ author at submission | Do **not** choose Open Access ($2,800) |
| 3 | **No MOPC risk** ($220/page over 4 pages) | ✅ | 4 pages exact |
| 4 | **≤5 index terms** | ✅ | 5: Linux NUMA emulation; UMA architecture; memory partitioning; boot-time characterization; x86/ARM64 kernel |
| 5 | **Related-work comparison** | ✅ | §II (foundations, N-MASS, DINO, Heo 2011, Linux 3.3 doc, v6.12 merge, v3.5 distance list) |
| 6 | **AI usage disclosure in Acknowledgments** | ✅ | Names Pickle; lists sections/roles; author responsibility statement |
| 7 | **Every number traceable, zero fabricated data** | ✅ | 2012 archive (`evidence/`), upstream v3.3-rc2/v6.12/v7.4 snapshots (`upstream/`, 46 anchors), committed replay/sweep/dual-splitter scripts, 2026 host probe JSON; SHA-256 manifest |
| 8 | **R2 W1–W6 fixes** | ✅ (repo visibility = author) | See `notes/cal-r4-response-matrix.md` |
| 9 | **Table/figure text ≥7 pt, PDF metadata** | ✅ | Table captions 8.0 pt (`\upshape`), bodies 7.97 pt, Fig. 1 min 7.01 pt; `\hypersetup` title/author/subject/keywords |
| 10 | **Broken URLs fixed** | ✅ | refs [3] and [13] (old [10]) return HTTP 200 (checked 2026-12-26) |
| 11 | **Artifact public at submission** | ⬜ author action | Make repo public or give anonymous read-only link / DOI; letter cites tag `cal-r4` |
| 12 | **Not under concurrent submission / overlap check** | ⬜ author confirm | 2012 archive only; no overlap with other in-prep letters |
| 13 | **Submit via IEEE Author Portal** | ⬜ author action | Upload PDF + source as requested; paste title/abstract/5 keywords; verify ORCID/affiliation |

### Quick author actions before pressing submit

- [ ] Open `paper/main.pdf`; confirm 4 pages and the R3 title.
- [ ] In the portal select **Traditional** (not Open Access), so APC = $0 and MOPC = $0 at 4 pages.
- [ ] Make the GitHub repository **public** (or attach an anonymous read-only snapshot link) so reviewers can verify tag `cal-r4` and `data/derived/sha256sums.txt`.
- [ ] Paste author affiliation: Samsung Electronics, Suwon, South Korea; e-mail `leemgs@gmail.com`.
- [ ] Confirm the 2012 archive has not been published earlier in a form that overlaps this letter; mention in cover letter.
- [ ] Keep final source at exactly 4 pages to avoid $220/page MOPC.

## 3. AI usage disclosure (as printed in Acknowledgments, R3)

> The author used Pickle, an AI assistant, for drafting/formatting in all sections and, in
> Sections III–VI, for log/config parsing, upstream source verification, analysis, scripts,
> figures and references. All measurements come from the archived logs and 2026 host probe
> executed by the published scripts; the author reviewed and verified the content and takes
> full responsibility for the work.

## 4. Cover letter (draft, R3)

> Dear Editor-in-Chief,
>
> I am pleased to submit the manuscript **"Linux `numa=fake` Revisited: Boot-Time Topology,
> Skew Bounds, and Placement Rules on x86 and ARM64"** for consideration as a Letter in *IEEE
> Computer Architecture Letters*.
>
> Linux's `numa=fake` boot option creates emulated NUMA nodes on UMA hosts. This letter
> characterizes the Linux 3.3 x86 path and an archived 2012 boot campaign (five UMA x86
> machines, 15 trials), replays both the legacy splitter and the generic
> `mm/numa_emulation.c` merged in Linux 6.12 for ARM64/RISC-V, bounds the splitter's intrinsic
> skew on flat maps (1 + 32 MiB/S; worst 1.25) while separating the archived 7.76 span
> asymmetry as a present-map effect, and quantifies four memory-map pathologies (holes, the
> arch-defined ZONE_DMA32 snap anchor, and CMA straddling) that yield three placement rules.
>
> I separate verified evidence from what awaits measurement: the 32-bit boot's 3.13 GiB
> MemTotal is documented as an unrecorded memory-recognition anomaly, six early boot failures
> are reported as undiagnosed (no control boot), the replay is a one-parameter fit, and a
> 6.12+ QEMU boot and board-level measurements are left to the follow-up paper. The manuscript
> is exactly 4 pages including figures, tables, and references, and uses the Traditional
> (subscription) route.
>
> The artifact snapshot is available at <https://github.com/leemgs/numa-emulation-uma>
> (tag `cal-r4`: evidence, upstream source snapshots with anchor checks, replay, sweep and
> dual-splitter scripts, derived data, figures, and SHA-256 manifest). The work is not under
> review elsewhere, and the 2012 archive has not been published in a form that overlaps this
> letter.
>
> Thank you for your consideration.
>
> Sincerely,
> Geunsik Lim
> Samsung Electronics, Suwon, South Korea
> leemgs@gmail.com
