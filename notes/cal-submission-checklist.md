# IEEE Computer Architecture Letters (CAL) — submission checklist and cover letter

- **Manuscript**: *Boot-Time Topology and Memory Skew of Linux `numa=fake` on x86 UMA Hosts*
- **Venue**: IEEE Computer Architecture Letters (CAL, `LCA`)
- **Repository**: <https://github.com/leemgs/numa-emulation-uma> (artifact snapshot; **currently private — author must set public or provide an anonymous read-only link before/at submission**)
- **Cost route**: **Traditional (subscription) = $0**. Do **not** select Open Access.
- **Status**: prepared locally on 2026-12-26. **Not submitted.** The IEEE Author Portal submission is the author's action (not performed by the assistant).

## 1. Official CAL policy verification (checked 2026-12-26)

| Item | Verified policy / source |
|---|---|
| Manuscript length | **4 pages or fewer including all figures, tables, and references.** Submissions exceeding this will be returned without review. CAL Author Information: <https://www.computer.org/csdl/journal/ca/write-for-us/15055> |
| Overlength charges | Mandatory Overlength Page Charges (MOPC) apply after final editing/layout: Letters have a regular limit of four formatted pages including references and author biographies; **any pages or fraction exceeding the limit are $220/page**. Overlength policy: <https://www.computer.org/csdl/journal/ca/write-for-us/201984> |
| Publication model / APC | Hybrid journal: traditional manuscript submission or author-paid Open Access. **Traditional route: $0 APC.** 2026 IEEE APC list: CAL (`LCA`) hybrid OA fee **$2,800**, overlength **$220/page**, 4 pages allowed without overlength charge. (A 2027 list shows OA $2,995; Traditional remains $0. Confirm the current portal fee when submitting.) |
| Template | Use the IEEE Template Selector; submitted manuscript built with `IEEEtran.cls` (`[journal]`, 10-pt, two-column). CAL notes that 2023 layout changes mean the correct current template must be used; extra pages will not be granted. |
| Scope | CAL explicitly welcomes "architecture modeling, simulation methodologies, and tools; evaluation and measurement of real computing systems" and memory systems architecture; this letter's x86 UMA `numa=fake` boot-time measurement/source analysis fits CAL better than an embedded-systems-only venue. About CAL: <https://www.computer.org/csdl/journal/ca/misc/14379> |
| Concurrent submission | Prohibited per IEEE Computer Society policy; author must confirm this letter is not under review elsewhere and does not overlap prior publications of the 2012 archive. |
| AI disclosure | IEEE policy (Submission and Peer Review Policies; PSPB 8.2.1.B.10) requires disclosure in **Acknowledgments** of AI-generated content: identify the AI system, the sections where it was used, and the level of use. Our Acknowledgments does this: Pickle, all manuscript sections for drafting/formatting, Sections III–VI for parsing/analysis/replay/sweep scripts/figures/reference verification, author reviewed and takes responsibility. Source: <https://journals.ieeeauthorcenter.ieee.org/become-an-ieee-journal-author/publishing-ethics/guidelines-and-policies/submission-and-peer-review-policies/> |
| Anonymity | CAL is single-anonymous (IEEE default): authors/affiliation remain on the title page; reviewer identities are hidden. Published CAL articles show author names/affiliations. No anonymization is required. Confirm in ScholarOne if the portal offers a double-anonymous option. |
| AI disclosure vs reviewers | IEEE policy prohibits reviewers from using public AI platforms on manuscripts; not relevant to author submission but noted for correspondence. |

## 2. Mandatory pre-submission checks (desk-reject guard)

| # | Requirement | Status | Evidence / action |
|---|---|---|---|
| 1 | **Exactly 4 pages** including figures/tables/references/AI disclosure | ✅ | `paper/main.pdf` pages = 4; `scripts/compile_paper.sh` fails if >4 or unresolved `??` / `[?]` |
| 2 | **Traditional ($0)** selected in portal | ⬜ author at submission | Do **not** choose Open Access ($2,800) |
| 3 | **No MOPC risk** ($220/page for any page/fraction over 4) | ✅ | 4 pages exact; keep this PDF at submission; any later growth costs $220/page |
| 4 | **≤5 index terms** | ✅ | 5: Linux NUMA emulation; UMA architecture; memory partitioning; boot-time characterization; x86 kernel |
| 5 | **Related-work comparison** | ✅ | Section II + Table I (foundations, multicore studies, Heo 2011, Rientjes Linux 3.3 doc, this letter) |
| 6 | **AI usage disclosure in Acknowledgments** | ✅ | Names Pickle; lists sections/roles; author responsibility statement |
| 7 | **Every number traceable, zero fabricated data** | ✅ | 2012 archive (`evidence/`), upstream v3.3-rc2 source logic, committed replay/sweep scripts, 2026 host probe JSON; see SHA-256 manifest |
| 8 | **W1 fixed (3.13 GiB / PAE anomaly)** | ✅ | Abstract/IV-B/VI: MemTotal 3,282,192 kB = 3.13 GiB; HIGHMEM64G/X86_PAE=y/y; single-boot present-map anomaly; code predicts 64-bit-like split with full present map |
| 9 | **W2 fixed (failure attribution / Atom)** | ✅ | Six early failures halted before kernel init, undiagnosed, no control boot; Atom message/config unarchived and `dummy_numa_init()` fallback explained; "fragile" claim removed |
| 10 | **W3 fixed (one-parameter fit; fonts; scope)** | ✅ | Abstract/V-A: L ∈ [3304, 3327] MiB across six interior boundaries + shared end; sensitivity at 3303/3328; 8-node size-only; title/keywords x86 UMA (no "Embedded Platforms"); all figure text ≥7.01 pt verified from PDF |
| 11 | **W4 reproducibility** | ✅/⬜ | Committed scripts, derived CSV/JSON, SHA-256 manifest; repo **currently private** — flip to public (or anonymous read-only link) at submission; raw-e820 gap and photo transcription honestly disclosed |
| 12 | **W5 currency/modern contrast** | ✅ | Verified 2024 generic/arm64 LKML patches [5],[6]; `cxl_test` kernel documentation [10]; 2026 single-node check |
| 13 | **Not under concurrent submission / overlap check** | ⬜ author confirm | 2012 archive only; no overlap with other in-prep letters |
| 14 | **Submit via IEEE Author Portal** | ⬜ author action | Upload PDF + source/supplement as requested; paste title/abstract/5 keywords; verify ORCID/affiliation |

### Quick author actions before pressing submit

- [ ] Open `paper/main.pdf`; confirm 4 pages and title *Boot-Time Topology and Memory Skew of Linux `numa=fake` on x86 UMA Hosts*.
- [ ] In the portal select **Traditional** (not Open Access), so APC = $0 and MOPC = $0 at 4 pages.
- [ ] Make the GitHub repository **public** (or attach an anonymous read-only snapshot link) so reviewers can verify the commit and `data/derived/sha256sums.txt`.
- [ ] Paste author affiliation: Samsung Electronics, Suwon, South Korea; e-mail `leemgs@gmail.com`.
- [ ] Confirm the 2012 archive has not been published earlier in a form that overlaps this letter; mention in cover letter.
- [ ] Keep final source at exactly 4 pages to avoid $220/page MOPC.

## 3. AI usage disclosure (as printed in Acknowledgments)

> The author used Pickle, an AI assistant, in all sections for drafting/formatting, and in
> Sections III–VI for log/config parsing, analysis, replay and sweep scripts, figures, and
> reference lookup and verification. All measurements come from the archived logs and 2026
> host probe executed by the published scripts; the author reviewed and verified the content
> and takes full responsibility for the work.

## 4. Cover letter (draft)

> Dear Editor-in-Chief,
>
> I am pleased to submit the manuscript **"Boot-Time Topology and Memory Skew of Linux
> `numa=fake` on x86 UMA Hosts"** for consideration as a Letter in *IEEE Computer Architecture
> Letters*.
>
> Linux's `numa=fake` boot option creates emulated NUMA nodes on UMA hosts, providing a
> hardware-free way to exercise node-bound memory policies and to study memory partitioning.
> This letter contributes: (i) a source-verified account of the Linux v3.3-rc2 x86-32/64
> emulation path; (ii) 15 archived 2012 boot trials on five UMA x86 machines with their node
> spans, CPU membership, distance matrices, and allocation counters; (iii) a transparent
> one-parameter replay of the splitter over L ∈ [3304, 3327] MiB plus an analytical
> 2–64 GiB × N={2,4,8,16} sweep that separates the splitter's bounded intrinsic skew
> (max/min ≤ 1.25) from the archived 32-bit 3.13 GiB present-map anomaly; and (iv) a 2026
> single-node host check that delimits what board-level measurements must add.
>
> I carefully separate the verified 2012 evidence from unknowns: the 32-bit boot's 3.13 GiB
> MemTotal is documented as an unrecorded memory-recognition anomaly (not a 32-bit property
> of `numa=fake`), six early boot failures are reported as undiagnosed because they halted
> before kernel initialization and no control boot exists, and the replay is described as a
> one-parameter fit rather than independent validation. The manuscript is exactly 4 pages
> including figures, tables, and references, and uses the Traditional (subscription) route.
>
> The artifact snapshot is available at <https://github.com/leemgs/numa-emulation-uma>
> (evidence, replay/sweep scripts, derived data, figures, and SHA-256 manifest). The work is
> not under review elsewhere, and the 2012 archive has not been published in a form that
> overlaps this letter.
>
> Thank you for your consideration.
>
> Sincerely,
> Geunsik Lim
> Samsung Electronics, Suwon, South Korea
> leemgs@gmail.com
