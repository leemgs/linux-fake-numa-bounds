# CAL R2 강건화: ESL 리뷰 문장별 응답 매트릭스

- **원고(개정 후)**: *Boot-Time Topology and Memory Skew of Linux `numa=fake` on x86 UMA Hosts*
- **심사 원문**: `downloads/2026-12-26-ESL/review-numa-emulation-uma.md` (2026-12-26)
- **개정 산출물**: `paper/main.pdf` (정확히 4쪽), `scripts/sweep_analysis.py`, `data/derived/sweep_l_n.csv`, `data/derived/sweep_summary.json`, `data/derived/replay_validation.json`, `data/derived/sha256sums.txt`, `notes/cal-submission-checklist.md`
- **윤리 원칙**: 새 수치는 (a) 2012 아카이브 로그/설정, (b) 검증한 Linux v3.3-rc2 소스(`git tag v3.3-rc2`, commit `62aa2b537c6f`), (c) 커밋된 재현 스크립트의 출력에서만 인용. 추정·미확인은 본문에 명시.

> 표의 "위치"는 개정 PDF의 절/쪽과 커밋된 파일을 가리킨다. "잔여 리스크"는 정직하게 남긴 한계다.

---

## 0. Desk-reject 및 심사 개요 항목

| 리뷰 문장/항목 | 지적 내용 | 응답 및 개정 | 위치 / 증거 | 잔여 리스크 |
|---|---|---|---|---|
| 심사 §0 "PDF 4쪽 전체를 시각적으로 확인… 가장 작은 span까지 확인" | 그림·표 글자가 작음 | Fig. 1·2의 모든 텍스트 span을 PDF에서 재측정: Fig. 1 최소 **7.01 pt**, Fig. 2 최소 **7.19 pt**. Fig. 2(b) 로그축은 mathtext 위첨자(`10^2`)를 제거하고 플레인 문자열 `100/1k/10k/100k/1M/10M`로 교체해 7 pt 이상 보장. | `scripts/make_figures.py`; `figures/fig1_node_layout.pdf`, `fig2_allocation_skew.pdf`; `paper/main.pdf` p.2–3 | 표 본문은 `\scriptsize`(약 6.3–7 pt)로 남아 IEEE 권장 8 pt에는 못 미침. 지면 제약(4쪽) 때문에 표는 축약했고, 그림은 ≥7 pt 충족. |
| 심사 §0 "핵심 커널 사실은 공개 소스와 직접 대조" | 소스 대조 사실 | 재개정에서도 동일하게 v3.3-rc2를 직접 받아 대조했고, 새 민감도·sweep도 같은 포트(`split_nodes_interleave`)를 사용. | `scripts/numa_emulation_model.py`; `scripts/sweep_analysis.py`; `CITATION`/`[9]` | 없음(소스 태그 명시). |
| 심사 §0 "단일 맹검(single-anonymous)" | 저자명 공개 여부 | CAL도 저자표시 유지(비익명). 제목·소속·이메일·아티팩트 링크를 유지. | `paper/main.tex` title block; `notes/cal-submission-checklist.md` | ScholarOne이 별도 옵션을 제시하면 확인. |
| Desk Reject a) 4쪽 분량 | ≤4쪽 | 개정 후 정확히 **4쪽**. 컴파일 스크립트가 >4쪽·`??`/`[?]` 시 실패. | `scripts/compile_paper.sh`; `paper/main.pdf` | 없음. |
| Desk Reject b) 스코프(임베디드 경계선) | 임베디드 보드 자료 0건, 제목 "Embedded Platforms" 과대 | **W5 대응**: 제목을 `… on x86 UMA Hosts`로 변경, Index Terms에서 `embedded multi-core` 제거, ARM은 명시적 future work로만 서술. CAL 스코프(architecture measurement/evaluation, memory systems)에 맞춤. | Title, Abstract, I, VI; `notes/cal-submission-checklist.md` | 실측이 2012 x86만이라는 점은 남는 한계(본문에 명시). |
| Desk Reject c) 선행연구 비교 | Table I 정성 비교 | 유지하되 5개 핵심 항목으로 압축(연구 기반, multicore, Heo, Rientjes doc, this letter). 2024 generic/arm64 제안은 V-C에서 별도 비교. | Table I; Section V-C | 정량 성능 비교는 characterization 연구라 해당 없음. |
| Desk Reject d) AI 사용 공개 | 도구명·역할·책임 명시 | IEEE 요구(도구, 사용 절, 수준)에 맞춰 Acknowledgements를 재작성: 모든 절의 초안/서식, III–VI의 로그 파싱·분석·replay/sweep 스크립트·그림·참고문헌 검증. | Acknowledgments, p.4; `notes/cal-submission-checklist.md` §3 | 없음. |
| Desk Reject e) 키워드/언어 | 5개 이하 | 5개로 유지(임베디드 제거, x86 kernel 추가). | Index Terms, p.1 | 없음. |
| Desk Reject f) 표절·중복·COI | 확인 불가 | Cover Letter에 "동시 투고 아님, 2012 아카이브의 중복 게재 없음" 문구와 확인 체크리스트 추가. | `notes/cal-submission-checklist.md` §2, §4 | 실제 투고 전 저자 확인 필요. |
| Desk Reject g) 환각 인용·수치 | about 3.3 GiB 오류 | Abstract·IV-B·VI 모두 **3.13 GiB (3,282,192 kB = 3,205 MiB)**로 수정. `about 3.3` 문자열 0회. | Abstract, IV-B, VI; PDF 전체 텍스트 검사 | 없음. |
| Desk Reject h) 오래된 실험/현재성 | 2012 데이터·2026 재부팅 없음 | 2026 host check의 단일 노드 한계와 2012 스냅샷임을 명시하고, 2024 generic/arm64 패치와 현대 CXL 테스트베드를 V-C에서 대조. 6.12에서 `numa=fake` 부팅 실험은 하지 않았음을 숨기지 않음. | V-C, V-D, VI | 6.12 x86 `numa=fake=4` QEMU 부팅 확인은 여전히 미수행(차기 작업). |
| Desk Reject i) Video GA 메모 | Minor Revision 시 필수 | 현재는 Major/개정 판단 단계로 불요. CAL 체크리스트에 Minor 전환 시 대비 메모만 남김. | `notes/cal-submission-checklist.md` | 해당 없음. |

---

## 1. 점수별 감점 요인의 문장별 대응

### 3.1 Technical Soundness & Rigor — 3.0 → 개선 목표

| 리뷰 문장 | 지적 | 개정 내용 | 위치 / 증거 | 잔여 리스크 |
|---|---|---|---|---|
| "커널 메커니즘 기술은 v3.3-rc2 소스와 정확히 일치한다…" (칭찬) | — | 유지. `big` 노드 정의를 첫 등장 시 "nodes that get one extra 32 MiB, `big` in the source"로 명시. | III-A, p.2 | 없음. |
| "그러나 (1) 32-bit 3.3-rc2 부팅이 8952 MiB 스팬에서 MemTotal 3,282,192 kB만 보고하는 원인 미설명" | W1 | Abstract·IV-B·VI에서 3.13 GiB로 정확히 표기. `HIGHMEM64G/X86_PAE=y/y`, `PHYS_ADDR_T_64BIT=y`, `MAX_DMA32_PFN=4GiB`(CONFIG_ZONE_DMA32 unset이어도 정의됨)을 제시. raw e820/memblock dump·boot cmdline 부재로 원인 미기록임을 명시. present map이 같으면 splitter가 아키텍처 독립이므로 32-bit도 `[4GiB,0x22f800000)`을 등록했다면 2048/2816/2048/2040으로 갈렸을 것이라 명시. | Abstract; IV-B 첫 문단; `tab:config`; `scripts/numa_emulation_model.py` sensitivity `prediction_if_32bit_sees_full_8952mb` = [2048,2816,2048,2040] | e820 원본이 없어 실제 원인(부트로더/BIOS/커널 옵션)은 여전히 미확인. 본문에 "unrecorded"로 명시. |
| "(2) 부팅 실패 6건이 numa=fake와 무관할 수 있는데도 VI절 'fragile'로 귀인" | W2 | 6건은 decompressor의 "Booting the kernel." 직후 정지, `numa_setup()`/`numa_emulation()` 이전 단계임을 본문·Table II 캡션에 명시. 대조 부팅이 아카이브에 없다는 점을 명시하고 "Support is also fragile: two of five boards never booted" 문장을 **삭제**. "early boot failures of undiagnosed cause, not evidence about emulation"으로 재라벨. | IV-A; Table II caption; VI 첫 단락 | 대조 부팅 데이터 자체는 추가 불가(아카이브에 없음). |
| "(3) 정확 재현이 자유 파라미터 L을 적합시킨 결과" | W3 | "exact/to the byte" 단정 삭제. "**one fitted parameter** L∈[3304,3327] MiB"가 6개 내부 경계+공유 span 끝(832/1664/2496/8952, 2048/4864/6912/8952)을 재현한다고 명시. 32-bit 단독 구간 [3296,3359], 64-bit 단독 구간 [3304,3327], L=3303에서 64-bit node2=2016(≠2048), L=3328에서 node1=2784(≠2816) 민감도 추가. 8-node는 boundary dump 없이 numactl 크기 비교만임을 명시. | V-A; `scripts/numa_emulation_model.py` sensitivity; `data/derived/replay_validation.json` | raw e820이 없어 독립 검증은 불가(본문에 명시). |

### 3.2 Originality & Novelty — 3.0

| 리뷰 문장 | 지적 | 개정 내용 | 위치 / 증거 |
|---|---|---|---|
| "`numa=fake`는 14년 전 기능이고 기여는 새 메커니즘이 아니라 최초의 부팅 시점 특성화·아카이브 증거·분할기 재현" | 점진적 참신성 | 기여를 과장하지 않고 "boot-time characterization + fitted replay + analytical sweep"으로 재정의. 새 분석 기여로 **L×N sweep** 추가: 15,896회 실행으로 splitter 자체의 고유 skew 상한(max/min 1.031/1.063/1.125/1.25, Gini 0.0077/0.0152/0.0294/0.0556)과 4 GiB snap 빈도, big-node 빈도를 정량화. 이로써 아카이브 7.76배 비대칭이 present-map 이상임을 분리. | Abstract; V-B; `scripts/sweep_analysis.py`; `data/derived/sweep_summary.json` |
| "2012년 개인 아카이브 로그 1세트에 의존하고, 2026년 확인은 NUMA 없는 컨테이너 파이프라인 점검뿐" | 신규성 한계 | 본문 VI·V-D에서 그대로 인정. V-C에서 2024 generic/arm64 제안 [5],[6]과 `cxl_test` [10]을 검증해 현대 맥락 대비를 추가. | V-C, V-D, VI |

### 3.3 Relevance & Significance — 2.5

| 리뷰 문장 | 지적 | 개정 내용 | 위치 / 증거 |
|---|---|---|---|
| "실측은 2012년 x86 데스크톱/노트북 5대뿐이고 임베디드 플랫폼·최신 커널 데이터가 전혀 없어 시의성과 임베디드 연관성은 낮다" | 스코프·시의성 | **W5 대응**: 제목을 x86 UMA hosts로 정확히 변경, "Embedded Platforms" 프레이밍 제거. ARM은 "patched arch/arm 또는 arm64 실험이 다음 단계"로 명시. CAL의 architecture evaluation/measurement 스코프에 맞춤. 2024 제안과 CXL 테스트베드로 최신 맥락 보강. | Title, Abstract, I, V-C, VI; `notes/cal-submission-checklist.md` |

### 3.4 Clarity & Presentation — 3.5

| 리뷰 문장 | 지적 | 개정 내용 | 위치 / 증거 |
|---|---|---|---|
| "Fig. 1 라벨 6.2–6.8 pt, Fig. 2(b) 로그축 4.7 pt·막대 라벨 5.3 pt·x축 5.7 pt" | 그림 가독성 | Fig. 1은 라벨 7.01 pt, Fig. 2는 최소 7.19 pt로 PDF span 직접 검증. Fig. 2(b) 로그 눈금은 superscript mathtext 제거 후 `100/1k/10k/100k/1M/10M`, 막대 라벨 7.19 pt, x틱 7.19 pt. Fig. 1의 좁은 832 MiB 막대는 노드 번호(0/1/2)만 표기해 겹침 제거. | `scripts/make_figures.py`; `paper/main.pdf` p.2–3 | 
| "Table I–III 캡션·본문 6.3–7.0 pt" | 표 가독성 | 표는 지면 제약으로 `\scriptsize` 유지(약 6.3–7 pt), 내용은 대폭 축약해 가독성 개선. | Tables I–III, p.2–3 |
| "Fig. 1 캡션 '(a) 32-bit 3.3.0-rc2' vs '(b) 64-bit 3.3-rc2' 표기 불일치" | 표기 불일치 | 모두 **3.3-rc2**로 통일. uname 문자열(`3.3.0-rc2-00172-g23783f8-dirty`)은 IV-B에서 한 번만 제시. | Fig. 1 caption; IV-B |
| "'about 3.3 GiB'(실제 3.13 GiB) 단위 오류" | 단위 오류 | 모두 3.13 GiB(3,282,192 kB = 3,205 MiB)로 수정. | Abstract, IV-B, VI |
| "'interleave_hit totals 3,395 and 3,348 events' 실행 간 대응 불명확" | 모호한 표현 | "3,395 on the i7-2600 run and 3,348 on the AMD 5600+ run"으로 명시. | IV-C |
| Fig. 2(b) numastat 카운터가 누적 할당 이벤트임을 캡션에 명시 | 해석 오해 | 캡션에 "Counters are cumulative page-allocation events, not resident memory (node 0's 1.52M hits exceed 4 GiB of RAM)" 추가. | Fig. 2 caption |
| "numactl reports node sizes 831/832/832/822 MB" 명령·MB/MiB 명시 | 재현성 | `numactl --hardware`, "command's MB is ≈MiB" 명시. | IV-B |
| `MAX_NR_PAGES`/`MAX_SECTIONS`/`PAGES_PER_SECTION` 정의 위치 | 검증 용이 | `arch/x86/include/asm/mmzone_32.h` 명시. | III-B |
| "big nodes" 첫 등장 정의 | 용어 | "``big'' leading nodes (\texttt{big} in the source) that each get one extra 32 MiB"로 정의. | III-A |
| Table II "SPARSEMEM" vs Table III 32-bit "DISCONTIGMEM" 설명 | 모델 차이 | Table II 캡션에 "3.2.9 campaign SPARSEMEM per archived config excerpt; the 3.3-rc2 32-bit build uses DISCONTIGMEM" 명시. | Table II caption |
| [3] 안정 URL·[11] v3.3-rc2 태그 명시 | 참고문헌 | [3] Rientjes에 GitHub v3.3-rc2 blob URL, [9](구 [11]) Linux33에 tag/commit 명시. | `paper/references.bib` |
| [7]–[9] 성능 수치 원문 대조(확인 필요) | 참고문헌 수치 | 원문 PDF에서 직접 확인: N-MASS **up to 32%, 7% on average**; DINO **up to 20% over default, up to 50% over Distributed Intensity, eliminates on average 75% of remote accesses**. 본문 표현은 "prior contention-aware algorithm"으로 유지. | `downloads/esl-numa-src/...` 원문 대조; Section II |

### 3.5 Reproducibility — 2.5

| 리뷰 문장 | 지적 | 개정 내용 | 위치 / 증거 | 잔여 리스크 |
|---|---|---|---|---|
| "아티팩트 저장소가 private until submission이라 심사 시점에 확인 불가" | W4 | 저장소 URL·artifact commit `3bafdb2`·SHA-256 manifest(`data/derived/sha256sums.txt`) 명시. README/체크리스트에 repo 공개 필요성을 적시. **현재 GitHub 저장소는 아직 private 상태**이므로 투고 전 공개 전환이 저자 행동으로 필요. | footnote p.1; Data and Code Availability p.4; README; `notes/cal-submission-checklist.md` | 저장소 공개 전환은 미완료(저자 동의/행동 필요). |
| "raw e820 맵이 아카이브에 없어 L을 적합" | 한계 | V-A에서 1-파라미터 적합임을 명시하고, 민감도(L=3303/3328)와 32-bit/64-bit 단독 구간을 제공. | V-A; `replay_validation.json` | 여전히 e820 원본 부재. |
| "64-bit 경계는 사진 콘솔 1장에서 전사" | 증거 한계 | Fig/Provenance에 사진 파일명, SHA-256 앞·뒤(`deeeb44c…4fdfb8ed`), 전체 값 위치(`screenshot_transcripts.md`) 명시. | VI Provenance; `data/derived/screenshot_transcripts.md` | 사진 원본 이미지는 저장소에 미커밋(전사문만 커밋). |
| "2026 host check는 단일 노드 컨테이너라 NUMA 증거 아님" | 과대 해석 방지 | V-D에서 단일 노드·`Mems_allowed_list=0`·`/sys/devices/system/node` 없음 명시. "single-node runs carry no NUMA claim" 강조. | V-D | 6.12 `numa=fake` 부팅 검증은 없음. |

### 3.6 Overall Recommendation — 3.0 (Major Revision)

| 리뷰 문장 | 대응 |
|---|---|
| "32-bit 대 64-bit 비교의 교란(W1), 실패 원인 귀인(W2), '정확 재현'의 과대 표현(W3), 비공개 아티팩트·낡은 데이터(W4·W5)를 4쪽 안에서 보완하면 게재 가능성" | W1–W3 전면 수정, W4는 스크립트·manifest·commit 명시(저장소 공개는 저자 행동 대기), W5는 제목·키워드·모던 컨텍스트로 수정. 4쪽 exact 유지. |

### 3.7 Reviewer Confidence — 4.0

| 지적 | 대응 |
|---|---|
| "아카이브 원본·저장소 접근 불가" | 저장소 내 evidence 원문·파생 데이터·스크립트·manifest를 한 커밋으로 고정. 공개 전환 시 심사자가 직접 재현 가능. |

---

## 2. Weaknesses W1–W5 문장별 상세 대응

### W1 (32-bit confound)

| 리뷰 문장/주장 | 개정 대응 |
|---|---|
| "32-bit 3.3-rc2 부팅의 MemTotal 3,282,192 kB(3.13 GiB)와 numactl 합 3,317 MB는 약 3.3 GiB present RAM만 보여줌" | Abstract/IV-B/VI에서 3.13 GiB(3,205 MiB)로 정확히 표기하고, "only sub-4 GiB RAM entered this present map"으로 재기술. |
| "비교 대상은 32-bit vs 64-bit가 아니라 3.3 GiB vs 8 GiB 부팅" | Abstract의 대비 문장을 "32-bit boot yields 832/… but its MemTotal is only 3.13 GiB, so skew reflects present map, not 32-bit property; 64-bit boot over same span gives 2048/2816/2048/2040"으로 수정. |
| "Table III는 HIGHMEM64G/X86_PAE=y/y인데 원인 미설명" | IV-B: PAE/HIGHMEM64G/PHYS_ADDR_T_64BIT=y, MAX_DMA32_PFN=4GiB 확인. raw e820/cmdline 미보관으로 원인 미기록이라고 명시. |
| "32-bit 커널이 8 GiB를 정상적으로 보면 분할기는 64-bit와 동일한 2048/2816/2048/2040을 낸다" | V-A/IV-B에 코드상 예측 2048/2816/2048/2040 명시. `numa_emulation_model.py` sensitivity에 동일 present map 예측 추가. |
| "'about 3.3 GiB'는 3.13 GiB의 단위 착오" | 전면 수정. `about 3.3` 0회. |

### W2 (crash attribution / Atom)

| 리뷰 문장/주장 | 개정 대응 |
|---|---|
| "실패 6건은 'Booting the kernel.' 직후 정지로 numa_setup/numa_emulation 이전 단계" | IV-A: "before `numa_setup()` or `numa_emulation()` runs" 명시. |
| "대조 실험(control boot) 여부는 어디에도 보고되지 않음" | IV-A·Table II 캡션: "No control boot without `numa=fake` is archived." |
| "VI절 'Support is also fragile: two of five boards never booted'로 귀인" | VI에서 해당 문장 삭제, "early boot failures of undiagnosed cause, not evidence about emulation"으로 대체. |
| "Atom 노트북: 'hardware does not support NUMA' 경고로 에뮬레이션 비활성 설명은 dummy_numa_init와 모순" | IV-A: `dummy_numa_init()`이 NUMA-less 하드웨어용 fallback이며 "Faking a node at"을 출력하므로 NUMA 미지원만으로 비활성을 설명할 수 없다고 명시. 정확한 메시지·`CONFIG_NUMA`/`CONFIG_NUMA_EMU` 미보관 명시. |
| "정확한 dmesg 문구도 인용되지 않음" | 정확 문구가 아카이브에 없다고 명시(추측 인용하지 않음). |

### W3 (fit vs reproduction)

| 리뷰 문장/주장 | 개정 대응 |
|---|---|
| "raw e820 맵이 없어 L을 자유 파라미터로 맞췄으며 매칭 구간 [3304,3327] MiB" | V-A: "one fitted parameter $L$ ∈ [3304,3327] MiB (we use 3327)" 명시. |
| "내부 경계는 두 레이아웃 합쳐 6개, 양 끝 8952는 스팬 끝" | V-A: "six interior boundaries plus the shared span end"로 정확히 기술. |
| "8-node 점검은 경계 덤프가 없어 numactl 크기와만 비교" | V-A: "size-only comparison; no boundary dump exists" 명시. 8×512 MiB vs 511–512 MB. |
| "'reproduces all eight archived boundaries exactly/to the byte' 과대 표현" | "exactly/to the byte" 삭제. "one-parameter fit … not an independent validation" 명시. Abstract·기여 (iii)도 수정. |
| "L=3328에서 64-bit n1 경계가 깨지고 L=3303에서 big-node 수가 떨어져 레이아웃이 깨진다" | 검증 모델 기준 정확히 재계산: **L=3303 → node2 2016 MiB(2048 아님), L=3328 → node1 2784 MiB(2816 아님)**. 두 경계 모두 64-bit 레이아웃이 제약하며 32-bit 단독 구간은 [3296,3359]. 본문·민감도 JSON에 반영. |
| "경계 8개 값(832/1664/2496/8952; 2048/4864/6912/8952) 나열, 민감도 한 문장 추가" | V-A에 그대로 반영. |

### W4 (재현성·아티팩트)

| 리뷰 문장/주장 | 개정 대응 | 잔여 |
|---|---|---|
| "저장소 private until submission이라 심사 중 확인 불가" | Data Availability·각주에 URL/commit/SHA manifest 명시, README·CAL 체크리스트에 공개 전환 체크리스트. | GitHub visibility는 아직 private → 저자 행동 필요. |
| "64-bit 경계는 사진 콘솔 전사에만 의존, SHA-256은 저장소에만" | 사진 파일명·SHA-256 앞뒤·전사 파일 경로를 본문 Provenance에 명시. | 원본 이미지 미커밋(전사문과 해시만). |
| "2026 host check는 단일 노드 컨테이너" | V-D에 명시, "no NUMA claim" 문장 유지. | 6.12 `numa=fake` 부팅 미수행. |
| "결론의 'released artifacts make archived results reproducible'는 아직 사실 아님" | 결론에서 해당 문장 삭제. "replay and sweep separate…"로 한정. | 없음. |

### W5 (제목·키워드 스코프·현재성)

| 리뷰 문장/주장 | 개정 대응 |
|---|---|
| "제목 'UMA Embedded Platforms', Index Terms 'embedded multi-core'는 과대" | 제목 변경: **Boot-Time Topology and Memory Skew of Linux `numa=fake` on x86 UMA Hosts**. 키워드에서 `embedded multi-core` 제거, `x86 kernel` 추가. |
| "3.3 이후 6.12까지 x86 `numa_emulation.c` 변화·2024 generic/arm64 논의 부족" | V-C에 Wang et al. [5], Canal & Ursulin [6] LKML 패치의 구체 메커니즘(등분할, memblock, no-NUMA 조건, `CONFIG_NUMA_FAKE`)과 `cxl_test` [10] 대조 추가. v3.3-rc2 스냅샷 한계를 VI에 명시. |
| "임베디드 연관성은 다음 단계 근거로만 프레이밍" | VI에서 ARM board-level test를 future work로 명시. |

---

## 3. Author Questions Q1–Q5

| 질문 | 응답 (원고 반영) |
|---|---|
| **Q1 (W1)**: 32-bit e820/memblock에 4 GiB 위 RAM은 어떻게 기록됐는가? HIGHMEM64G/X86_PAE=y/y인데 MemTotal 3,282,192 kB인 이유? 부트로더 절단/`mem=`/다른 빌드? 832/…은 32-bit 성질인가 present RAM 산물인가? | **아카이브에 raw e820/memblock dump와 boot cmdline이 없어 이유는 `unrecorded`**. 확인 가능한 사실: config는 `HIGHMEM64G/X86_PAE=y/y`, `PHYS_ADDR_T_64BIT=y`, `MAX_DMA32_PFN=4GiB`. v3.3-rc2 splitter는 present map이 같으면 아키텍처 독립이므로, `[4GiB,0x22f800000)`가 present였다면 32-bit도 2048/2816/2048/2040을 냈을 것. 따라서 832/832/832/6456은 **단일 부팅의 memory-recognition anomaly**이며 32-bit 일반 성질이 아니다. Abstract/IV-B/V-A에 반영. |
| **Q2 (W2)**: Lenovo E20/Foxconn Q9400에서 `numa=fake` 없이/`numa=off` 대조 부팅이 기록돼 있는가? "Booting the kernel." 직후 멈춘 실패 6건을 NUMA 에뮬레이션과 무관한 조기 실패로 보지 않을 근거는? | **대조 부팅 기록 없음**. 실패 콘솔은 `numa_setup()`/`numa_emulation()` 실행 이전인 decompressor 직후이므로 에뮬레이션과 인과를 말할 근거가 없다. IV-A·VI에서 원인 미진단의 조기 부팅 실패로 재라벨하고 fragility 주장 삭제. |
| **Q3 (W2)**: Atom의 정확한 커널 메시지와 `CONFIG_NUMA`/`CONFIG_NUMA_EMU` 설정 여부는? `numa=fake`는 NUMA 없는 하드웨어 전제인데 "하드웨어 미지원" 경고만으로 비활성? | **정확 메시지와 해당 커널 config는 아카이브에 없음**. 노트에는 "NUMA 미지원 H/W 경고"만 기록. `dummy_numa_init()`이 NUMA-less fallback이며 "Faking a node at"을 출력하므로 "하드웨어 미지원"만으로 에뮬레이션이 비활성된다고 설명할 수 없다고 IV-A에 명시. |
| **Q4 (W3)**: L∈[3304,3327]에서 8개 경계 중 L을 제약하는 경계는 몇 개이며 L=3328/3303에서 예측이 어떻게 깨지는가? 8-node 결과를 "정확 재현"에 포함한 근거? | 내부 경계 6개(각 레이아웃 3개)가 L을 제약하며 공유 span 끝 8952는 독립 제약이 아니다. L=3303: 64-bit node2=2016(≠2048); L=3328: node1=2784(≠2816). 32-bit 단독 구간 [3296,3359], 64-bit 단독 구간 [3304,3327]. 8-node는 boundary dump가 없어 numactl 크기(511–512 MB)와 예측 8×512 MiB 비교뿐이며 "정확 재현"에 포함하지 않고 size-only check로 명시. |
| **Q5 (W4·W5)**: 6.12.x x86 `numa_emulation.c`와 3.3-rc2 비교? QEMU 6.12 `numa=fake=4` 비교? 저장소 공개 가능? | v3.3-rc2 소스를 기준으로 분석하고 modern generic/arm64 [5],[6]·CXL test [10]를 대조 인용. 6.12 QEMU `numa=fake=4` 부팅은 이번 개정에서 수행하지 않았음을 V-D/VI에 한계로 명시. 저장소 공개는 저자 action으로 체크리스트에 남김(현재 private). |

---

## 4. Minor comments 1–14

| # | 리뷰 지적 | 응답 | 위치 |
|---|---|---|---|
| 1 | "about 3.3 GiB" → 3.13 GiB/3.28 GB | 3.13 GiB(3,282,192 kB = 3,205 MiB)로 전면 수정 | Abstract, IV-B, VI |
| 2 | 그림/표 글자 크기(Fig.1 6.2–6.8, Fig.2(b) 4.7/5.3/5.7) | Fig.1 7.01 pt 이상, Fig.2 7.19 pt 이상; Fig.2(b) log tick은 플레인 문자열로 superscript 제거; Fig.1 좁은 막대는 숫자 라벨만 | `make_figures.py`; PDF span 검증 |
| 3 | Fig.1 "3.3.0-rc2" vs "3.3-rc2" 혼용 | 모두 3.3-rc2로 통일, uname은 본문 IV-B에 한 번 | Fig.1 caption; IV-B |
| 4 | interleave_hit totals 3,395/3,348 대응 불명확 | "3,395 on the i7-2600 run and 3,348 on the AMD 5600+ run" | IV-C |
| 5 | Figure 2(b)가 누적 할당 이벤트임을 캡션에 명시 | "cumulative page-allocation events, not resident memory" 추가 | Fig.2 caption |
| 6 | numactl 명령·MB/MiB 명시 | `numactl --hardware`, command MB ≈ MiB | IV-B |
| 7 | MAX_NR_PAGES/MAX_SECTIONS/PAGES_PER_SECTION 정의 위치 | `arch/x86/include/asm/mmzone_32.h` 명시 | III-B |
| 8 | [3] 안정 URL·[11] v3.3-rc2 태그 | [3] GitHub v3.3-rc2 blob URL, [9] v3.3-rc2 tag/commit 명시 | references.bib |
| 9 | Table II SPARSEMEM vs 3.3-rc2 32-bit DISCONTIGMEM 차이 설명 | Table II 캡션에 3.2.9 SPARSEMEM vs 3.3-rc2 DISCONTIGMEM 명시 | Table II caption |
| 10 | 각주 "private until submission" → 공개/read-only 링크 | 각주에서 private 문구 삭제, URL·commit·manifest 명시; 체크리스트에 공개 action | footnote p.1; checklist |
| 11 | "All eight recorded boundaries match" → 8개 값 나열·8-node는 크기 비교임을 명시 | 832/1664/2496/8952 및 2048/4864/6912/8952 명시, 8-node size-only 명시 | V-A |
| 12 | "big nodes" 첫 등장 정의 | "``big'' leading nodes (\texttt{big} in the source) that each get one extra 32 MiB" | III-A |
| 13 | 함수명/이탤릭/모노스페이스 일관성 양호 | 유지 | 전 절 |
| 14 | [7]–[9] 성능 수치 원문 확인 필요 | 원문 PDF 대조 완료: N-MASS 32%/7% avg; DINO 20%/50%/75% remote avg | Section II; 원문 PDF |

---

## 5. Prior work / Ethics / Pre-submission

| 리뷰 항목 | 응답 |
|---|---|
| §4.6 선행연구 비교 충분, [4]·[5] 실재 확인 | [4] Heo commit 1b7e03ef7570, [5] Wang 2024-02-20 LKML 실재 확인; [6] Canal & Ursulin 2024-06-25 LKML도 확인해 추가. Table I과 V-C에 반영. |
| §4.6 "임베디드 관련성 약함, 제목 과대" | 제목에서 Embedded 제거, x86 UMA로 한정. ARM은 future work. |
| §4.7 표절·중복·수치 조작 징후 없음 | 유지. Cover Letter에 중복 게재 없음 확인 문구 추가. |
| §4.7 COI 문구 없음 | 단일 저자·기업 소속. 필요 시 Cover Letter에 명시(현재 체크리스트에 확인 항목). |
| §4.7 AI 공개 적정(도구명·역할·책임) | IEEE PSPB 요구(도구·절·수준)에 맞춰 갱신. |
| §4.7 숨김 지시문·프롬프트 인젝션 없음 | 유지. |
| §5.4 Major Revision 권고 1–5 | 1(W1)·2(W2)·3(W3)·4(W4·W5)·5(제목·모던·폰트) 모두 반영; 저장소 공개와 QEMU 6.12 부팅만 저자/차기 작업으로 남김. |
| §5.4 "Minor 전환 시 Video Graphical Abstract 필수" | 현재 CAL Major/개정 단계에서는 불요. CAL 체크리스트에 Minor 전환 시 대비 메모. |

---

## 6. 최종 검증 상태 (2026-12-26)

- **4-page exact**: `paper/main.pdf` = 4 pages, `??`=0, `[?]`=0.
- **PDF SHA-256**: `96caa28e0ce27f61d6b944134aaec674edce2ed1602bda9b7192f2fa02a27f0a` (`downloads/2026-12-26-ESL/numa-emulation-uma.pdf`, `numa-emulation-uma-cal-r2.pdf`).
- **그림 폰트**: PDF span 기준 Fig.1 최소 7.01 pt, Fig.2 최소 7.19 pt (모두 ≥7 pt).
- **수치 고정**: `3.13 GiB` 6회 등장, `about 3.3` 0회.
- **새 분석**: sweep 15,896 runs; all-local distance 10; max/min ratio 1.031/1.063/1.125/1.25; Gini 0.0077/0.0152/0.0294/0.0556; 4GiB snap 5/18/50/129; big-node 1987/2979/3475/3723.
- **여전히 미확인/미완료**:
  1. 32-bit 3.3-rc2 부팅의 raw e820/memblock 및 boot cmdline (원인 미기록).
  2. 실패 6건의 control boot 유무(아카이브에 없음).
  3. GitHub 저장소 공개 전환(현재 private) — 저자 확인 필요.
  4. 6.12 QEMU `numa=fake=4` 부팅 검증(미수행).
  5. 사진 원본 이미지 저장소 미커밋(전사문·SHA-256만).
  6. 표 본문 글자크기(약 6.3–7 pt)는 지면 제약으로 8 pt 권장 미달.
