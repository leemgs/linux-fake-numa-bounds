# IEEE CAL R5 개정 기록 — `numa-emulation-uma` (tag `cal-r5`)

- **대상 원고**: *Closed-Form Skew Bounds and DMA-Anchor Safety for Memory-Holey Linux NUMA Emulation* (Geunsik Lim, Samsung Electronics)
- **요청**: 사용자 피드백 2026-12-26 `[#28533]` — "가능하면, 여백이 남지 않게 4페이지를 꽉 채워줘. 그리고 논문의 내용에 development보다는 research의 느낌이 강하게 나타나게 기술해줘. … 자칫 연구 논문이 아닌 개발 내용을 논문처럼 난다."
- **기준 원고**: `cal-r4-final` (`0c5811a`) — 제목·중립적 Acknowledgments 한 줄은 그대로 유지
- **결과물**: `paper/main.pdf` — **정확히 4쪽**, IEEEtran 2-col 10 pt, **Overfull 0**, **미해결 참조 0**(`??` 0, `[?]` 0), `Pickle` 0회
- **쪽 4 채움**: 왼쪽 단 100 %(하단 748.3 pt), 오른쪽 단 **94.9 %**(하단 712.9 pt, 693-pt 본문 높이 기준; 이전 R4는 79.6 %, 608.6 pt)
- **PDF SHA-256**: `6c9c52fe2a4051f61b4dfa11b56648c2e1bd9542f8f359fc4c1edc8ad0a90d9e`
- **내보낸 PDF**: `/workspace/downloads/2026-12-26-CAL/numa-emulation-uma-cal-r5.pdf` (+ `.sha256`)
- **저장소**: `https://github.com/leemgs/numa-emulation-uma` — `main` + annotated tag `cal-r5` (기존 `cal-r4-final` 유지). IEEE CAL 포털 투고·저장소 이름 변경은 **미수행**.
- **재현 검증**: `scripts/verify_upstream.py` **55/55 anchors PASS** (upstream 32개 파일), `sha256sum -c data/derived/sha256sums.txt` **81/81 OK**, `scripts/compile_paper.sh` 4쪽 검사 통과

---

## 1. 연구 논문 톤으로의 전환 (개발 리포트 표현 제거)

| R4(개발 리포트 느낌) | R5(연구 논문 서술) | 위치 |
|---|---|---|
| 기여 나열만 있고 연구 질문 없음 | **RQ1–RQ3** 명시(용량 균형·앵커/배치 병리·개정/아키텍처 전이) 및 "falsifiable prediction H1–H4"와 연결 | §I, p.1 |
| "We ported both upstream splitters…" | "We formalize both upstream splitters from the committed sources…" + **H4 (revision invariance)** 가설과 증거(3개 훅, v6.12≡v7.4) | §V-C, p.3 |
| "we verified 55 anchors…", "scripts ran…" | "Both models match upstream source at 55 anchored sites and byte-identical snapshots, supporting H4." 기여는 C1–C4의 형식적 연구 기여로 재구성 | §V-C, §I, §VI |
| 정리 단락 "Limitations and Provenance" 체크리스트형 | **Threats to validity** (Construct / Internal / External / Statistical) + **Implications** (P1–P3: usable 바이트 기준 용량, 실제 존 경계 앵커, 예약 창 배치) → 메모리 이종·CXL 계층 OS로 일반화 | §VI, p.4 |
| 분석 sweep 서술 | **H1 (flat envelope)** 가설과 전수 반증 시도(15,896 runs, 0 위반), **H2 (hole cost)·H3 (snap predicate)** 예측 및 검증(75,776 노드 결정 일치) | §V-B, §V-C |
| 결론이 기능 요약 중심 | 폐쇄형 결과가 설정 옵션을 특성화된 할당 정책으로 바꾼다는 연구적 마무리 문장 추가 | §VII, p.4 |

## 2. 4쪽 꽉 채움 (레이아웃 + 실질 내용)

- **레이아웃**: 본문 leading을 2.5 % 타이트하게 설정(`\linespread{0.975}`, 12 pt → 11.7 pt) — 4쪽 한도에서 쪽 4 아래 여백을 없애기 위함. IEEEtran 글꼴 크기·단 폭·그림·표 규격은 그대로.
- **산문 압축**: 같은 검증 수치를 유지하면서 중복 서술을 압축(예: §IV-C numastat, §V-D modern contrast, §VI). 모든 R4 수치 토큰 보존: R4 PDF에서 추출한 숫자 토큰 190종이 R5 PDF에 **전부** 존재(누락 0). 새로 추가된 숫자는 **75,776**(snap predicate 비교 노드 결정 수, `dualsplit_validation.json → theorem.snap_predicate.pci_nodes_checked`) 하나뿐이며, R4의 "pure grid 15,876"은 유지.
- **쪽 4 구성**: 좌단은 본문(§VI Validity/Implications → QEMU/Provenance → Conclusion → Acknowledgments), 우단은 References [1]–[13]까지 끝나며 하단 712.9 pt(94.9 %)에서 마감 → 한쪽만 비는 '개발 리포트'식 여백 제거.
- **변경 없음**: 제목, 저자·소속, `\thanks` 태그만 `cal-r5`로 변경, 중립적 Acknowledgments 한 줄(변경 금지 문구 그대로), Theorem 1 (a)–(d), R1–R3, Table I/II, Fig. 1, 참고문헌 13편.

## 3. 검증 스냅샷 (2026-12-26, 최종 빌드)

| 항목 | 값 |
|---|---|
| 쪽 수 | 4 (Overfull 0, undefined 0, `??` 0) |
| 쪽 4 좌/우 단 하단 | 748.3 pt(100 %) / 712.9 pt(**94.9 %**) |
| 최소 글꼴 | 6.97 pt(IEEEtran 러닝 헤더만), 그림 라벨 최소 7.01 pt, 표 본문 ≥7.97 pt, 표 캡션 8.0 pt |
| PDF SHA-256 | `6c9c52fe2a4051f61b4dfa11b56648c2e1bd9542f8f359fc4c1edc8ad0a90d9e` |
| `verify_upstream.py` | 55/55 anchors PASS (32 files) |
| `sha256sums.txt` | 81/81 OK |
| `Pickle` 문자열 | 0회 |

## 4. 변경 파일 (R5)

- `paper/main.tex`, `paper/main.pdf`
- `README.md` (태그 `cal-r5`, 55 anchors/32 files, R5 개정 설명, 쪽 4 채움 수치)
- `notes/cal-submission-checklist.md` (R5 머리글·태그·공개 상태·쪽 4 채움 항목)
- `notes/cal-r5-response-matrix.md` (본 문서)

## 5. 미수행 (저자 조치)

- IEEE Author Portal 투고 — 미수행.
- 저장소 이름 변경 — 미수행(지시대로).
- 6.12+/ARM64 QEMU 실부팅 — 후속 작업(원고에 명시).
