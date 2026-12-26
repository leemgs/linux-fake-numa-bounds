# IEEE CAL R4 응답 매트릭스 — `numa-emulation-uma` (tag `cal-r4`)

- **대상 원고**: *Linux `numa=fake` Revisited: Boot-Time Topology, Skew Bounds, and Placement Rules on x86 and ARM64* (Geunsik Lim, Samsung Electronics)
- **심사 기준**: `/workspace/downloads/2026-12-26-CAL/review-numa-emulation-uma-cal-r3.md` (R3, Overall 4.0 Minor Revision; W1–W5)
- **결과물**: `paper/main.pdf` — **정확히 4쪽**, IEEEtran 2-col 10 pt, **Overfull 0**, **미해결 참조 0**, 표·그림 글자 ≥7 pt (7 pt 미만은 IEEEtran 러닝 헤더 6.97 pt뿐), 612×792 pt
- **내보낸 PDF**: `/workspace/downloads/2026-12-26-CAL/numa-emulation-uma-cal-r4.pdf` (+ `.sha256`)
- **저장소**: `https://github.com/leemgs/numa-emulation-uma` — `main` + annotated tag `cal-r4`; **공개 유지**; IEEE CAL 포털에는 **투고하지 않음**
- **재현 검증**: `scripts/verify_upstream.py` **55/55 anchors PASS** (upstream 32개 파일: v3.3-rc2 9, v6.12 13, v7.4 9 + commit_metadata), `data/derived/sha256sums.txt` **81개 항목 전부 OK**, `dualsplit_model.py`·`sweep_analysis.py`·`parse_evidence.py`·`make_figures.py` 정상 동작

---

## 1. R3 리뷰 필수 수정(W1–W4) 및 W5 응답

| 리뷰 항목 | 상태 | R4 반영 (논문 위치·문구) | 근거·검증 |
|---|---|---|---|
| **W1. R1의 "[S, S+32 MiB]" 범위 오류 — flat 한정 + holey 반례** | **수정** | §V-C R1: "**on flat maps** usable bytes per node lie in [S, S+32 MiB] (skew ≤ 1+32 MiB/S)"; 홀 상한은 **Theorem 1(d)**로 일반화. §V-C Pathologies (1): "usable max/min is ≤ 1.25 — at X=496, S=192: **224×13, 192, 224, 240** (Λ=q) — while span reaches 6.42× (X=16); **464/661/713/707** runs exceed the flat bound for N=2/4/8/16" | `data/derived/dualsplit_validation.json` → `theorem.pci_hole.{2,4,8,16}`: exceed 464/661/713/707, max_ratio 1.0208/1.0469/1.1154/1.25, `lambda_le_q: true`, `min_u_ge_S: true`, `nonlast_le_S_plus_q: true` |
| **W2. R2의 스냅 조건 오서술** | **수정** | §III-A·§V-C: 정확한 소스 술어 "**present bytes in [end, B) are fewer than 32 MiB** (`end < dma32_end` and `dma32_end − end − mem_hole_size(end, dma32_end) < 32 MiB`)" 및 §V-C Pathologies (2): "The branch fires iff present in [end, B) < q: never on flat maps (0/15,896); with one hole [H0, B) when end ∈ (H0 − q, B). In the PCI family it fires 7/25/77/151 times (N=2/4/8/16), always at **end = 3072 MiB — 1 GiB below B, the hole edge** (N=7: node 2 [2048,4096), S=1024) — pinning 6/24/76/150". R2 규칙: "…so keep **≥ 32 MiB of present memory between every node end and B**" (기존 "keep node ends at least 32 MiB from B" 대체) | `theorem.snap_predicate`: `closed_form_matches_snap_branch_everywhere: true` (75,776개 노드 검사), `pci_pre_snap_ends_that_fired_mib: [3072, 3104]`, `pci_n7_snap_node {node:2, pre_snap_mib:3072, end_mib:4096, present_in_pre_snap_to_B_mib:0}`; `snap_branch_runs` 7/25/77/151 vs `snap_applied_runs` 6/24/76/150 (X=16 1회는 absorb가 limit까지 연장) |
| **W3a. `numa=fake=N U` / v7.4 신규 추가 서술** | **수정** | §V-C: uniform mode `numa=fake=<N>U` "(**no space; already in v6.12**)"; §V-D: "v6.12/v7.4 kernel-parameters document `numa=fake=<N>` and `numa=fake=<N>U` for ARM64, RISCV and X86 [6]"; v7.4는 "uniform-mode under-allocation fix (`3a3fc1dfd6a9`)"만 기재 | `verify_upstream.py`: v6.12 `mm/numa_emulation.c` `strchr(emu_cmdline, 'U')`, v6.12 kernel-parameters `numa=fake=<N>U` anchor PASS (새 anchor 추가) |
| **W3b. v6.12 (2024-08-07) 병합일 서술** | **수정** | §V-D: "Linux v6.12 (**commits dated 2024-08-07, merged in v6.12**)" | `upstream/commit_metadata.json` (b0c4e27c6871·87482708210f·767507654c22, 2024-08-07) |
| **W3c. "line-identical" 오서술** | **수정** | §V-C: "A line diff of `split_nodes_interleave()` shows **v6.12≡v7.4** and v3.3-rc2 differing in **exactly three hooks** — `physnode_mask` init (`pi->blk[]` scan vs `numa_nodes_parsed`), the loop test (`nodes_weight()` vs `!nodes_empty()`) and `dma32_end` (`PFN_PHYS(MAX_DMA32_PFN)` vs `numa_emu_dma_end()`) — all inert on one physical node." | 저장소 snapshots 직접 diff (v6.12↔v7.4 0줄, v3.3-rc2↔v6.12 3훅) |
| **W3d. 동어반복 교차검증 문구** | **수정** | §V-C: "Both ports match 55 source anchors and the byte-identical snapshots." (기존 "modern x86 reproduces all 15,896 legacy flat layouts" 문장 삭제) | `verify_upstream.py` 55/55 |
| **W4a. MemTotal 3,840 MiB** | **수정** | §V-D: "MemTotal **3,929 MiB = 3.84 GiB**; `host_probe.json`: 4,023,792 kB" | `data/derived/host_probe.json` meminfo_kb.MemTotal = 4,023,792 |
| **W4b. Table I Atom "CentOS 6"** | **수정** | Table I: `Atom netbook (Atom 1.6 GHz; n/r; OS n/r)`; 캡션: "n/r: not recorded (Atom RAM and OS are 'X')" | `evidence/benchmark-notes/*` (dist `X (32bit)`, MEM `XG`), `data/derived/boot_matrix.csv` |
| **W5a. L=2080 MiB의 S 표기** | **수정** | §V-B: "at L = 2080 MiB, **S = 1024/512/256/128 MiB**" | `sweep_summary.json` |
| **W5b. "non-reserved" vs "non-hole (present)"** | **수정** | §III-A: "until its **non-hole (present) bytes** reach the target"; "`mem_hole_size()` counts only absent RAM (`absent_pages_in_range()` over `memblock.memory`); reserved and CMA ranges are invisible." | v6.12 `mm/mm_init.c` anchor |
| **W5c. Table II 캡션 (cma=256M / snap 기준)** | **수정** | 캡션: "cma: nodes in the `cma=256M` window [4,4.25) GiB under **x86's bottom-up default**"; "snap: **applied** (branch fired and pinned a node end on B; one more firing at X=16 MiB is absorbed to limit)" | `dualsplit_validation.json` theorem.pci_hole (branch vs applied counts) |
| **W5d. Fig. 1(b) 빗금–`n1` 라벨 겹침** | **수정** | 빗금 띠를 막대 **하단 24%**로 내리고 `n1` 라벨을 위로 이동 (`scripts/make_figures.py`); 렌더 확인 | `figures/fig1_node_layout.{pdf,png}` 재생성 |

---

## 2. Originality·Significance 강화 (조작 0, 전부 수학·C 소스·모델 스윕 근거)

### 2.1 Theorem 1 — 닫힌형 usable-size 포락선 (신규, §V-C)
q = 32 MiB, P = present bytes, S = q⌊⌊P/N⌋/q⌋, b = ⌊N(⌊P/N⌋−S)/q⌋ ≤ N−1, ρ = P − NS − bq ∈ [0,q), t_i = S+q (i<b) else S:
- (a) 모든 노드 u_i ≥ S.
- (b) 비-최종 노드 u_i ≤ S+q (스냅 연장 시 u_i < S+2q).
- (c) **flat**: u_i = t_i (i<N−1), u_{N−1} = S+ρ → skew ≤ 1+q/S, **달성됨**(2080 MiB, N=16: 160/128).
- (d) **holey (N개 노드)**: u_{N−1} = S+ρ+Λ, Λ = Σ_{i<N−1}(t_i−u_i) ≤ bq → skew ≤ 1+(bq+ρ)/S. 홀 하나는 최대 두 노드만 건드림 → Λ ≤ 2q (skew < 1+3q/S). 홀의 상단이 앵커 B이고 32 MiB 정렬이면 스냅이 두 번째 손실을 치유 → Λ ≤ q, skew ≤ 1+(q+ρ)/S < 1+2q/S.
- 증명 스케치: while 루프 종료점(첫 q-그리드에서 present ≥ S), 스냅은 추가만, absorb는 u*+r ≥ S (이전 노드가 흡수했어야 하므로 limit 캡 u<S 불가), 한 스텝·스냅 각각 <q 추가, flat 끝은 q-정렬이라 [B−q,B) 비어 있음.
- **검증**: flat 3,974×N, PCI-hole 8,192, single-hole 16,126, hole-at-anchor 9,721, random multi-hole 11,095 — **0 violations**; random 12,000개 중 107개는 노드 수가 N과 달라짐(early absorb/wrap; Theorem (e)로 삭제한 대신 본문·JSON에 기록).
- 데이터: `data/derived/dualsplit_validation.json` → `theorem.{flat,pci_hole,single_hole_scan,anchor_hole_scan,random_multi_hole}`.

### 2.2 Upstream 커널 실행 가능 규칙 (패치 수준, v6.12/v7.4 C 코드 대조)
- **안전 파라미터 공식** (R1): flat ≤5 % → N ≤ P/(640 MiB); 홀이 앵커 B에서 끝나면 N ≤ P/(1280 MiB); 임의 단일 홀이면 N ≤ P/(1920 MiB) (Theorem 1에서 유도).
- **ARM64 앵커 불일치 + 1-조건 가드** (§V-C): `arch/arm64/mm/init.c`의 `max_zone_phys(DMA_BIT_MASK(32))` = min(4 GiB, DRAM top) — **절대** 경계. arch_numa의 `numa_emu_dma_end()` = DRAM start+4 GiB — DRAM 시작이 0일 때만 일치. QEMU virt(base 1 GiB)에서 5 GiB(실제 ZONE_DMA32 경계보다 1 GiB 위), virt 8 GiB N=4에서 노드 1 [3,5) GiB가 실제 4 GiB 경계를 걸침(스냅 불발).
  **가드(1조건)**: `return min(memblock_start_of_DRAM() + SZ_4G, SZ_4G);` — DRAM이 0에서 시작하거나 ≥4 GiB면 no-op.
- **기본 CMA 배치의 x86 vs ARM64 차이**: x86 `dma_contiguous_reserve(max_pfn_mapped << PAGE_SHIFT)` → bottom-up 분기가 절대 4 GiB에서 시작; arm64 `dma_contiguous_reserve(arm64_dma_phys_limit)` (≤4 GiB) → 그 시작이 실패해 DMA limit 아래 top-down 배치.
- **uniform 모드**: `numa=fake=<N>U`는 `uniform_size(…,0,…)`(홀 무시) + absorb 생략 → 같은 8 GiB PCI-hole 맵 N=4에서 span 2048×4이지만 usable 2048/1024/2048/2048 (2.00×, 기본 분할기는 1.00×).
- 근거: `upstream/v6.12/arch/arm64/mm/init.c`, `kernel/dma/contiguous.c`, `arch/x86/kernel/setup.c` (신규 3개, git blob SHA 동일 확인), `data/derived/dualsplit_validation.json` → `arm64_zone`, `theorem.uniform_mode`.

### 2.3 선행연구 포지셔닝 (§II·§V-D)
- §II 끝: "None bounds usable size under holes, ties the arch anchor to a real zone edge, or diffs the splitter across v3.3–v7.4."
- §V-C: **v3.3-rc2↔v6.12 3개 훅, v6.12≡v7.4(0줄)** 정확 diff; x86 vs arch_numa 앵커 차이; v3.5 distance 목록, v6.14 pxm remap, v7.4 uniform under-allocation fix, `cxl_test`.
- §V-D: commits dated 2024-08-07 / merged in v6.12; v6.12·v7.4 kernel-parameters에 `<N>`, `<N>U`.

### 2.4 정직성 (검증 분리)
- 2012 로그(아카이브), C-splitter 모델 재생(계산), 2026 호스트 프로브(실제 1회)를 명시적으로 분리; **v6.12/v7.4·ARM64 실부팅 주장 없음** (§VI: "A 6.12+ QEMU boot … are left to the follow-up paper").

---

## 3. 변경 파일 목록 (R4)
- `paper/main.tex`, `paper/main.pdf` (신규 Theorem 1, R1–R3, ARM64/CMA 단락, W1–W5, 표·그림 캡션)
- `scripts/dualsplit_model.py` (theorem_checks: flat/PCI-hole/single-hole/anchor-hole/random-multi-hole, uniform mode, closed-form snap predicate, arm64_zone)
- `scripts/verify_upstream.py` (anchors 46 → **55**, upstream files 29 → **32**) + `upstream/v6.12/arch/arm64/mm/init.c`, `upstream/v6.12/kernel/dma/contiguous.c`, `upstream/v6.12/arch/x86/kernel/setup.c`
- `scripts/make_figures.py` (Fig. 1(b) 빗금/라벨), `figures/fig1_node_layout.{pdf,png}`
- `data/derived/dualsplit_validation.json`, `data/derived/upstream_anchors.json`, `data/derived/sha256sums.txt` (81 files)
- `README.md`, `notes/cal-submission-checklist.md`, `notes/cal-r4-response-matrix.md`
- 논문에는 Fig. 2(numastat)를 넣지 않음(4쪽 한도) — 수치는 §IV-C 본문에 유지, 아티팩트의 `figures/fig2_allocation_skew.*`는 그대로 보존.

## 4. 남은 저자 조치 (미수행)
- Cover Letter에 2012 아카이브 미출판 진술·COI, Traditional($0) 선택 확인.
- IEEE Author Portal 투고(미수행). 6.12+/ARM64 QEMU 실부팅은 후속(TC) 로드맵.
