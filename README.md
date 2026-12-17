# 시장 레퍼런스 기반 브랜드 디자인 시안 — 스킬 묶음

여울 2기 3주차 개인 프로젝트 ① (기존 일 효율화)

신작 상품의 상품 이미지(메인 말고 상세 페이지에 들어가는 보조 이미지 여러 장) 시안을 만드는 일을 **처음부터 끝까지 6단계 스킬**로 나눈 Claude Code 플러그인입니다.
잘 팔리는 시장 레퍼런스를 숫자 기준으로 모으고, 우리 브랜드에 맞게 시안을 만들고, 스스로 점검한 뒤 사람에게 확인받고, 고른 안은 레이어 PSD로 넘깁니다.
최종 렌더는 디자이너가 3D 툴에서 직접 만들고, AI 시안은 방향을 정하는 가이드로만 씁니다.

## 어떤 문제를 푸나
**전**: 신작이 나올 때마다 레퍼런스를 손으로 몇 개 찾고, 구도·포즈를 정하고, 피드백("이 포즈는 안 돼", "배경이 메인이랑 안 맞아")을 매번 기억에 의존해 다시 설명했습니다.

**후**: 같은 순서가 스킬로 고정되고, 받은 피드백이 스킬의 검수 기준 표에 한 줄씩 쌓입니다. 실제 작업 기록에서 확인된 변화:
- 레퍼런스 범위: 사람이 보던 5~10개 대신 조건(최근 6개월 · 찜 ♡5,000+)에 맞는 것 전부 — 회차별로 185개, 811개를 훑음
- 포즈: 규칙이 없던 신작 하나에서 포즈만 10번 넘게 반려 → "레퍼런스 1:1 옮기기" 규칙을 넣은 뒤, 같은 세트 다음 캐릭터는 처음부터 규칙대로 진행
- 포즈 레퍼런스를 전신 92컷 · 57개 브랜드 라이브러리로 쌓아 다음 신작에 재사용
- 레퍼런스 단계를 건너뛴 1차 시안은 반려됐고, 스킬 순서대로 다시 진행해 같은 날 3장을 완성

※ 작업 시간(분)은 따로 재지 않아서 시간 숫자는 적지 않았습니다.

## 흐름
```
 의뢰 (신작 렌더 · "상품 이미지 시안")
   │  ⏸ 0  "이 스킬로 할까요?"
   ▼
 01 브리프 ─────────── 의뢰를 한 장으로 (옷 구조 · 컷 목록 · 메인 이미지)
   ▼
 02 레퍼런스 수집 ──── ♡ 기준 전수 수집 → 등급 → 번호 보드      ⏸ A  레퍼런스 고르기
   ▼
 03 브랜드 분석 ────── 가져올 것 vs 지킬 것 → 방향 3개+ 설계
   ▼
 04 시안 ───────────── 이미지 모델 시안 + 포즈 1:1 + 비교 이미지  ⏸ B  시안 고르기
   ▼
 05 셀프 점검 ──────── 검수 기준 B1~B14 · AI티 체크 · 독립 검수    ⏸ C  최종 OK
   ▼
 06 레이어 PSD ─────── 코드 배경 + 스티커 개별 + 캐릭터 슬롯        ⏸ D  렌더 넣고 직접 업로드

 전 단계 공통: brand-standard.md (먼저 읽음) · quality-loop (루프) · fresh-reviewer (검수 에이전트)
```

## 과제 요구 3가지
| 과제 요구 | 어디에 |
|---|---|
| 단계마다 스킬 하나 | `skills/01~06` 각 `SKILL.md` |
| 내 기준 파일 하나 | `brand-standard.md` — 누구를 위한 일 · 좋은 예시 · 하지 않을 것 · 써도 되는 수치 · 승인 지점 |
| 내가 승인하는 지점 | 0 · A · B · C · D 에서 결과물 + 점검 결과를 보여 주고 멈춤. 업로드·게시는 사람이 직접 |

## 구조
```
.claude-plugin/plugin.json        플러그인 이름·버전
.claude-plugin/marketplace.json   마켓플레이스 (설치용)
brand-standard.md                 기준 파일 — 모든 스킬이 먼저 읽음
skills/
  01-brief/                       의뢰 → 브리프
  02-reference-collect/           시장 레퍼런스 수집 + 보드              ⏸ A
  03-brand-analysis/              브랜드 규칙 · 메인 vs 보조 · 시안 설계
  04-mockup/                      시안 + 포즈 1:1 + 검수 기준 표          ⏸ B
    scripts/check_image.py        비율·크기·하이라이트 클리핑·파일명 검사
    scripts/check_pose_log.py     포즈 기록표 겹침 검사
    evals/cases.md                좋음/나쁨 사례 유형 (스킬 고친 뒤 전/후 비교)
  05-self-check/                  체크리스트 채점 + 독립 검수 + TOP3      ⏸ C
  06-layered-psd/                 레이어 PSD 납품                         ⏸ D
    scripts/make_psd.py           PNG 레이어 → PSD (Photoshop COM / psd-tools)
  ai-look-check/                  AI티 체크리스트 (05에서 부름)
  quality-loop/                   계획→레퍼런스→실행→검증→검토→보고→수정 반영
agents/fresh-reviewer.md          만들지 않은 눈으로 파일만 읽고 채점하는 검수 에이전트
```

## 설치 (Claude Code 플러그인)
```
/plugin marketplace add <GitHub 아이디>/<저장소 이름>
/plugin install brand-mockup-skills@brand-mockup-marketplace
```
로컬 폴더로도 됩니다: `/plugin marketplace add C:/경로/yeoul-week3-brand-mockup-skills`

플러그인 없이 쓰려면 `skills/` 안 폴더를 프로젝트의 `.claude/skills/`에, `agents/`를 `.claude/agents/`에, `brand-standard.md`를 프로젝트 루트에 복사합니다.

## 쓰는 법
1. `brand-standard.md` 4장의 빈칸(브랜드 색·글꼴·규격)을 채웁니다.
2. "신작 상품 이미지 시안 만들어 줘"라고 하고 렌더 원본 파일을 줍니다.
3. 01부터 순서대로 진행하고 승인 지점마다 멈춥니다. 번호나 한 줄 피드백으로 답하면 됩니다.
4. 결함을 짚으면 그 내용이 해당 스킬의 "검수 기준" 표에 한 줄 추가되어 다음부터 적용됩니다.

필요한 것: Python 3 + `pillow` `numpy` (검사 스크립트) · 이미지 생성 도구(예: Codex CLI) · 누끼 `rembg` · PSD는 Photoshop(Windows, `pywin32`) 또는 `psd-tools`

## 참고한 오픈소스·방법
| 무엇 | 어디에 썼나 |
|---|---|
| [ECC (everything-claude-code)](https://github.com/affaan-m/ECC) — santa-method · agent-self-evaluation · verification-loop | quality-loop 이중 독립 검수 · 5축 채점 · 대상 환경 확인 |
| [skills.sh](https://skills.sh) / find-skills | 새 스킬 만들기 전 공개 스킬 먼저 찾기 |
| [rembg](https://github.com/danielgatis/rembg) (birefnet-general 모델) | 캐릭터 누끼 |
| [psd-tools](https://github.com/psd-tools/psd-tools) · pywin32 (Photoshop COM) | make_psd.py |
| Codex CLI 이미지 생성 | 04 시안 생성 |
| STORM 질문 펼치기 · 스노우볼링 · SIFT 측면 읽기 · 애드미럴티 코드 | 02 레퍼런스 수집·등급 |
| 여울 2기 수업 (스킬 = 폴더, 검수 기준 쌓기, 처음 보는 사람 검수, 평가 세트 전/후 비교) | 전체 구조 |

## 공개 범위
실제 작업에서 쓰는 스킬을 바탕으로 했고, 회사·브랜드·상품 이름, 미공개 이미지, 내부 경로는 모두 뺐습니다. 이미지 파일과 작업 폴더(`work/`)는 저장소에 올리지 않습니다.
