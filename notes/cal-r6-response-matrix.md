# IEEE CAL R6 개정 기록 — `leemgs/linux-fake-numa-bounds` (tag `cal-r6`)

- **원고**: *Closed-Form Skew Bounds and DMA-Anchor Safety for Memory-Holey Linux NUMA Emulation* (Geunsik Lim, Samsung Electronics)
- **근거**: 독립 CAL R5 맹검 리뷰 `review-numa-cal-r5.md` (Overall 4.0 Minor Revision)의 W1–W5 전건 반영. 새 실험·새 수치 없음.
- **기준 원고**: `cal-r5` (`cc9458e`) — R5 PDF SHA-256 `6c9c52fe…a90d9e`
- **결과물**: `paper/main.pdf` — **정확히 4쪽**, Overfull 0, undefined 0, `??`/`[?]` 0, `Pickle` 0회
- **쪽 4 채움**: 왼쪽 단 하단 748.3 pt (100 %), 오른쪽 단 744.9 pt (99.5 %; 본문 높이 693.3 pt 기준) — R5 94.9 %에서 보강 후에도 양 단 꽉 참
- **PDF SHA-256**: `4290e9fc6d7e5c5f200349f802b2112a9d50b3a6221c78f6b4e3c820fc012004`
- **저장소**: `https://github.com/leemgs/linux-fake-numa-bounds` — `main` + annotated tag `cal-r6` (기존 `cal-r5` 유지)
- **검증**: `python3 scripts/verify_upstream.py` **55/55 anchors PASS** (32 upstream files hashed), `sha256sum -c data/derived/sha256sums.txt` **81/81 OK**, `bash scripts/compile_paper.sh` 4쪽 검사 통과

---

## 1. W1–W5 반영 대조표

| # | R5 지적 | R6 반영 위치·문구 | 데이터 근거 |
|---|---|---|---|
| **W1** | §V-C(2) "always at end = 3072 MiB"가 거짓 (JSON `[3072, 3104]`) | "(2) Snap": `at end = 3072 (hole edge) or 3104 MiB (one 32 MiB step in; 3072/3104 counts 5/2, 19/6, 63/14, 151/0)---1 GiB below B` | `dualsplit_validation.json → theorem.snap_predicate.pci_pre_snap_ends_that_fired_mib = [3072, 3104]`; 재계산 N=2 `{3072:5,3104:2}`, N=4 `{3072:19,3104:6}`, N=8 `{3072:63,3104:14}`, N=16 `{3072:151}` |
| **W2** | Theorem 1 `ρ∈[0,q)` 및 엄격부등호가 ρ=q에서 깨짐 | Theorem 1: `ρ=P−NS−bq∈[0,q]`; (c) `Flat maps (ρ<q)`, `at ρ=q a node of S is added (N=3, P=128: 4×32)`; (d) `Λ≤2q, skew ≤1+3q/S; equality at ρ=q: N=12, P=1792, S=128, 1.75=1+3q/S`; 앵커 홀 `≤1+(q+ρ)/S≤1+2q/S`. H2 문장도 `skew ≤1+3q/S`로 정렬. 증명 스케치의 `flat non-final ends are q-aligned`로 한정 | `theorem.single_hole_scan.worst_ratio_case` (N=12, P=1792, S=128, usable_last 224 → 1.75 = 1+3·32/128), `worst_lambda_case.rho_mib=32`; 전수 확인 N∈[2,16], P 16 MiB 격자에서 max ρ = 32 (=q), ρ>q 0건 |
| **W3** | 평탄 맵 "snap branch fires in 0/15,896"는 `snap_applied` 기준으로만 참 (분기 516회 참, absorb clamp) | H1: `never pins a node end on the anchor at 4 GiB`; §V-B 첫 문단: `snap_applied is 0 of 15,896 runs: the snap condition holds only for the final node when L<4 GiB (516 runs, 129 L values × 4 N; absorb clamps it to limit)`; H3: `branch fires iff present in [end,B)<q and pins B only if B≤limit`; (2) Snap: `On flat maps it is true only for the final node when L<4 GiB (516/15,896 runs; absorb clamps) and pins nothing (snap_applied 0/15,896)`; R2: `never pins on flat maps` | `sweep_l_n.csv`: L<4096 129 L값×4 N = 516행, `snap_applied` 0/15,896; `sweep_summary.json → rows_with_snap_applied: 0`; 모델 N=2, L=2080: 마지막 노드 `snap_branch=True, absorb=True, snap_applied=False` |
| **W4** | Acknowledgments가 IEEE PSPB 8.2.1.B.10 미충족 (AI 시스템·절 누락) | Acknowledgments: `A large-language-model-based AI assistant was used to support analysis-script verification, table and figure formatting, and language editing across Sections I--VI; the author reviewed all code, data, and outputs and takes full responsibility for the content.` (`Pickle` 0회 유지) | PDF 텍스트 검사: `Sections I–VI` 1회, `large-language-model` 1회, `Pickle` 0회 |
| **W5a** | 초록 "all pairs are at distance 10" 범위 한정 | Abstract: `32-bit 3.3-rc2 pairs are at distance 10 (3.2.9: off-diagonal 20; 64-bit predicted)` | §IV-B 서술과 일치 |
| **W5b** | "7-event gap is …" 단언 | §IV-C: `is consistent with a per-CPU s8 vm_stat_diff artifact` | — |
| **W5c** | "extend to any node-partitioning policy" 완화 | §VI: `These may extend to other node-partitioning policies.` | — |
| **W5d** | Table II 캡션 "applied" 한정 복원 | 캡션: `snap: applied (branch fired, end pinned on B; at X=16 MiB one more firing is absorbed to limit)` | 지점별 재계산: N=2/4/8/16 모두 X=16 MiB에서만 branch-only(absorb, end=4112 MiB) |
| **W5e** | v7.4 문구 / 2024-08-07 날짜 | `Linux v6.12 (commit author dates 2024-08-07)`; `v7.4 carries the v6.14 pxm-map remap (63db8170bf34) and adds the uniform-mode under-allocation fix (3a3fc1dfd6a9)` | `upstream/commit_metadata.json`: 63db8170bf34 first_release v6.14, 3a3fc1dfd6a9 first_release v7.4 |
| **W5f** | "32 upstream snapshots" 표기 | §VI: `holds 31 upstream files (32 hashed with metadata)` | `upstream/` 커널 파일 31개 + `commit_metadata.json` 1개 = 32 |
| **W5g** | 저장소 URL 구 이름(301) | 각주: `https://github.com/leemgs/linux-fake-numa-bounds`, tag `cal-r6`; README 제목·URL 갱신 | HTTP 200 공개 저장소 |

## 2. 4쪽 유지·레이아웃 조정

- W1–W5 문구 보강으로 본문이 +약 100 pt 늘어 R5 여유(35 pt)를 초과 → 4쪽 초과분을 없애기 위해 (i) 서술 압축(수치 토큰 전부 보존: 15,896·516·5/2, 19/6, 63/14, 151/0·3072/3104·1.75 등을 새로 포함), (ii) `\linespread{0.975}` → `0.965` (행간 11.7 pt → 11.58 pt, IEEEtran 기본 12 pt 대비 −3.5 %), (iii) 문단 내 군더더기 어구 축약.
- Fig. 1은 `\columnwidth` 그대로(라벨 최소 7.01 pt ≥7 pt 유지; 0.92배로 줄이면 라벨이 7 pt 미만이 되므로 되돌림).
- 결과: 정확히 4쪽, 쪽 4 좌단 748.3 pt(100 %), 우단 744.9 pt(99.5 %), Overfull 0, 미해결 참조 0.

## 3. 검증 스냅샷 (최종 빌드)

| 항목 | 값 |
|---|---|
| 쪽 수 | 4 (Overfull 0, undefined 0, `??` 0, `[?]` 0) |
| 쪽 4 좌/우 단 하단 | 748.3 pt (100 %) / 744.9 pt (**99.5 %**) |
| PDF SHA-256 | `4290e9fc6d7e5c5f200349f802b2112a9d50b3a6221c78f6b4e3c820fc012004` |
| `verify_upstream.py` | 55/55 anchors PASS (32 files) |
| `sha256sums.txt` | 81/81 OK |
| `Pickle` 문자열 | 0회 |
| 제목 | *Closed-Form Skew Bounds and DMA-Anchor Safety for Memory-Holey Linux NUMA Emulation* (변경 없음) |

## 4. 변경 파일 (R6)

- `paper/main.tex`, `paper/main.pdf`
- `README.md` (제목·URL·R6 상태·snap pin 문구·v7.4 문구)
- `notes/cal-submission-checklist.md` (정규 URL, tag `cal-r6`)
- `notes/cal-r6-response-matrix.md` (본 문서)

## 5. 미수행 (저자 조치)

- IEEE Author Portal 투고 — **미수행** (지시대로).
- 6.12+/ARM64 QEMU 실부팅 — 후속 작업(논문 명시).
