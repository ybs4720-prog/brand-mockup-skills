# 보조 썸네일 시안 — 스킬 묶음

여울 2기 3주차 개인 프로젝트 ① · 기존 일 효율화
주제: **시장 레퍼런스 기반 브랜드 디자인 시안** → 그중 제가 실제로 반복하는 **보조 썸네일(상품 상세 페이지의 보조 이미지) 시안** 일 하나

신작 상품이 나올 때마다 상세 페이지에 들어가는 보조 썸네일 여러 장의 시안을 잡는 일을, 처음부터 끝까지 **6단계 스킬**로 나눈 Claude Code 플러그인입니다.
최종 렌더는 디자이너가 3D 툴에서 직접 만들고, AI 시안은 방향을 정하는 가이드로만 씁니다.

## 어떤 문제를 푸나
**전**: 신작마다 레퍼런스를 손으로 몇 개 찾고, 컷 구도·포즈를 정하고, 같은 피드백("이 포즈는 안 돼", "배경이 메인이랑 안 맞아")을 매번 기억에 의존해 다시 설명했습니다. 지난주에는 이 일을 스킬 하나로 통째로 맡겼는데, 피드백이 쌓이며 한 파일이 61줄 → 123줄로 길어졌습니다.

**후**: 단계마다 스킬을 하나씩 두고, 받은 피드백은 그 단계 스킬의 "검수 기준" 표에 한 줄씩 쌓입니다. 실제 작업 기록에서 확인된 변화:
- 레퍼런스 범위: 사람이 보던 5~10개 대신 조건(최근 6개월 · 찜 ♡5,000+)에 맞는 것 전부 — 회차별로 185개, 811개를 훑음
- 포즈: 규칙이 없던 신작 하나에서 포즈만 10번 넘게 반려 → "레퍼런스 1:1 옮기기" 규칙을 넣은 뒤, 같은 세트 다음 캐릭터는 처음부터 규칙대로 진행
- 포즈 레퍼런스를 전신 92컷 · 57개 브랜드 라이브러리로 쌓아 다음 신작에 재사용
- 레퍼런스 단계를 건너뛴 1차 시안은 반려됐고, 스킬 순서대로 다시 진행해 같은 날 3장을 완성

※ 작업 시간(분)은 따로 재지 않아서 시간 숫자는 적지 않았습니다.

## 흐름
```
 의뢰 (신작 렌더 · "보조 썸네일 시안")
   │  ⏸ 0  "이 스킬로 할까요?"
   ▼
 01 시장 레퍼런스 서칭 ── ♡ 기준 전수 수집 → 등급 → 한 장 보드      ⏸ A  레퍼런스 고르기
   ▼
 02 브랜드 분석 ──────── 우리 브랜드 가이드 + 레퍼런스 vs 우리 비교표
   ▼
 03 컷별 레퍼런스 보드 ── 칸마다 레퍼런스 3장 + 포즈 1:1 + 방향 3개  ⏸ B  생성 전 조합 확정
   ▼
 04 시안 ─────────────── 이미지 모델 시안 + 레퍼런스 비교 이미지      ⏸ C  시안 고르기
   ▼
 05 톤 맞춤 · 셀프 점검 ─ 메인 결 배경판 + 검수 기준 + AI티 + TOP3    ⏸ D  최종 OK
   ▼
 06 배경판 레이어 PSD ─── 코드 배경 + 스티커 개별 + 캐릭터 슬롯       ⏸ E  렌더 넣고 직접 업로드

 모든 단계가 먼저 읽음: brand-standard.md
```

## 과제 요구 3가지
| 과제 요구 (3주차 장표) | 어디에 |
|---|---|
| 단계마다 스킬 하나 | `skills/01~06` 각 폴더의 `SKILL.md` |
| 내 기준 파일 하나 | `brand-standard.md` — 누구를 위한 일 · 좋은 결과물 예시 · 하지 않을 것 · 써도 되는 실제 수치 · 승인 지점 |
| 내가 승인하는 지점 | 0 · A~E 에서 결과물 + 점검 결과를 보여 주고 멈춤. 업로드·게시는 사람이 직접 |

일주일 범위(운영진 추천: 시장 상위 레퍼런스 조사 → 자사 브랜드와 비교 → 이미지 시안 자동 생성)는 01 → 02 → 03·04에 해당하고, 05·06은 실제 일에서 시안 다음에 이어지는 단계라 같이 넣었습니다.

## 스킬마다 들어 있는 것
| 스킬 | 하는 일 | 검수 기준 · 도구 |
|---|---|---|
| `01-reference-search` | 의뢰 5줄 정리 → 같은 카테고리 잘 팔리는 상품의 보조 썸네일 전수 수집 → 등급 → 보드 | R1~R2 |
| `02-brand-analysis` | 우리 브랜드 색·서체·배치를 AI가 읽는 가이드로 → 메인 vs 보조 차이 → 가져올 것 / 지킬 것 비교표 | S1~S2 |
| `03-cut-ref-board` | 컷별 레퍼런스 보드 · 포즈 1:1 고르기 · 방향 3개 설계 | P1~P8 · `scripts/check_pose_log.py` |
| `04-mockup` | 이미지 모델 시안 · 레퍼런스 1장당 1명 생성 · 비교 이미지 | M1~M4 · `evals/cases.md` (좋음/나쁨 사례 8개) |
| `05-tone-check` | 메인 결 배경판에 맞춤 · 폰 크기 테스트 · 채점표 · TOP3 | T1~T4 · `scripts/check_image.py` · `references/ai-look-checklist.md` |
| `06-bg-layer-psd` | 코드로 그린 배경·그리드·테두리 + 스티커 개별 + 실제 폰트 + 캐릭터 슬롯 PSD | L1~L4 · `scripts/make_psd.py` |

## 구조
```
.claude-plugin/plugin.json        플러그인 이름·버전 (2.0.0)
.claude-plugin/marketplace.json   마켓플레이스 (설치용)
brand-standard.md                 기준 파일 — 모든 스킬이 먼저 읽음
skills/
  01-reference-search/SKILL.md                                       ⏸ 0 · A
  02-brand-analysis/SKILL.md
  03-cut-ref-board/SKILL.md                                          ⏸ B
    scripts/check_pose_log.py     포즈 기록표 겹침 검사 (+ pose-log-example.md)
  04-mockup/SKILL.md                                                 ⏸ C
    evals/cases.md                평가 세트 (스킬 고친 뒤 전/후 비교)
  05-tone-check/SKILL.md                                             ⏸ D
    scripts/check_image.py        비율·크기·하이라이트 클리핑·파일명 검사
    references/ai-look-checklist.md
  06-bg-layer-psd/SKILL.md                                           ⏸ E
    scripts/make_psd.py           PNG 레이어 → PSD (Photoshop COM / psd-tools)
```

## 설치 (Claude Code 플러그인)
```
/plugin marketplace add <이 저장소 owner>/brand-mockup-skills
/plugin install sub-thumbnail-mockup-skills@sub-thumbnail-marketplace
```
플러그인 없이 쓰려면 `skills/` 안 폴더를 프로젝트의 `.claude/skills/`에, `brand-standard.md`를 프로젝트 루트에 복사합니다.

## 쓰는 법
1. `brand-standard.md` 4장 "우리 브랜드" 칸은 02단계가 채웁니다. 규격만 먼저 알려 주면 됩니다.
2. "신작 보조 썸네일 시안 만들어 줘"라고 하고 렌더 원본 파일과 메인 이미지를 줍니다.
3. 01부터 순서대로 진행하고 승인 지점마다 멈춥니다. 번호나 한 줄 피드백으로 답하면 됩니다.
4. 결함을 짚으면 그 내용이 해당 스킬의 "검수 기준" 표에 한 줄 추가되어 다음부터 적용됩니다.

필요한 것: Python 3 + `pillow` `numpy` (검사 스크립트) · 이미지 생성 도구(예: Codex CLI) · 누끼 `rembg` · PSD는 Photoshop(Windows, `pywin32`) 또는 `psd-tools`

## 참고한 오픈소스
**여울 운영진 추천 (이 주제용)**
| 추천 | 어디에 썼나 |
|---|---|
| [anthropics/skills](https://github.com/anthropics/skills) — `brand-guidelines` | 02 브랜드 분석이 우리 브랜드를 "AI가 읽는 문서"(Main/Accent 색 hex · 서체 + 대체 폰트)로 적는 형식 → `brand-standard.md` 4장 |
| [anthropics/skills](https://github.com/anthropics/skills) — `canvas-design` | 06 배경판의 "베끼지 않고 새로 만든다" 원칙 |
| [huashu-design](https://github.com/alchaincyf/huashu-design) | 후보를 여러 개 펼친 뒤 방향 3개를 골라 보여 주는 방식 → 03 방향 3개 설계 |
| [video-shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | 영상 콘티용이라 이번 범위(이미지 시안)에서는 쓰지 않음 |

**그 밖에**
| 무엇 | 어디에 썼나 |
|---|---|
| [rembg](https://github.com/danielgatis/rembg) (birefnet-general 모델) | 캐릭터 누끼 |
| [psd-tools](https://github.com/psd-tools/psd-tools) · pywin32 (Photoshop COM) | `make_psd.py` |
| Codex CLI 이미지 생성 | 04 시안 생성 |
| STORM 질문 펼치기 · 스노우볼링 · SIFT 측면 읽기 · 애드미럴티 코드 | 01 레퍼런스 수집·등급 |
| 여울 2기 수업 (스킬 = 폴더, 검수 기준 쌓기, 평가 세트 전/후 비교, 플러그인 + 버전) | 전체 구조 |

## 공개 범위
실제 작업에서 쓰는 스킬을 바탕으로 했고, 회사·브랜드·상품 이름, 미공개 이미지, 내부 경로는 모두 뺐습니다. 이미지 파일과 작업 폴더(`work/`)는 저장소에 올리지 않습니다.
