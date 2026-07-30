# 채용 공고 데이터로 본 직무별 요구 스킬 분석

점핏(Jumpit) 채용 공고 **372건**을 수집·정제하여, **직무별로 어떤 기술 스택이 얼마나 요구되는지**를 비율 히트맵으로 분석한 프로젝트입니다.
구직자가 "무엇을 배워야 하고, 어떤 직무를 함께 지원할 수 있는지" 판단하는 데 도움이 되는 것을 목표로 했습니다.

> MS DataSchool 1기 최종 프로젝트(최우수상)를 개인 프로젝트로 재구성했습니다.
> 원 프로젝트: https://github.com/omem95/MS-DTSCHOOL-3rd-DrawBridge

**상세 정리 (블로그)**
- [1. 파이프라인 구축](https://odmem-95.tistory.com/46) — 수집·적재·정제 과정
- [2. 분석](https://odmem-95.tistory.com/45) — 질문 정의부터 인사이트·한계까지
- [3. 가설 검정](https://odmem-95.tistory.com/47) — 카이제곱검정을 활용한 가설 검정

<img src="outputs/heatmap_filtered.png">

---

## 분석 질문

**"직무별로 요구하는 기술 스택은 어떻게 다른가?"**

이 분석으로 ① 지망 직무의 스킬 학습 우선순위를 정하고, ② 스택이 겹치는 직무를 찾아 함께 지원할 후보를 넓힐 수 있습니다.

---

## 데이터 & 파이프라인

| 항목 | 내용 |
|------|------|
| 출처 / 규모 | 점핏(Jumpit) 채용 공고, 총 372건 |
| 수집 시점 | 2026/06/08, 06/10 (2회) |
| 주요 컬럼 | `posting_id`, `job_category`(다중 라벨), `tech_stack`(JSONB 배열) |

Docker 기반 PostgreSQL에 **Bronze → Silver → Gold** 메달리온 아키텍처로 적재했습니다.

- **Bronze:** 점핏 원천 데이터 (공고 1건 = 1행)
- **Silver:** 다중 라벨인 직무·스킬을 explode하여 `(공고 × 직무)`, `(공고 × 스킬)` 단위로 정제
- **Gold:** 두 테이블을 join하여 `직무 × 스킬` 요구 비율 행렬 산출

> 한 공고에 직무·스킬이 여러 개 달리는 다중 라벨 구조라, 빈도 왜곡을 막기 위해 직무와 스킬을 별도 테이블로 펼친 뒤 집계 단계에서 join했습니다.

---

## 핵심 결과

각 칸의 값 = `(직무 J 공고 중 스킬 S가 등장한 공고 수) ÷ (직무 J 전체 공고 수) × 100`
직무마다 공고 수가 달라, 개수가 아닌 **비율**로 정규화했습니다.

### 직무별 주요 스킬 (요구 비율 %)

| 직무 | 1순위 | 2순위 | 3순위 |
|------|-------|-------|-------|
| 서버/백엔드 | java (52) | aws (43) | spring (41) |
| 프론트엔드 | react (51) | typescript (34) | javascript (31) |
| 인공지능/머신러닝 | python (69) | ai/인공지능 (54) | pytorch (31) |
| HW/임베디드 | c (44) | c++ (37) | sw (30) |
| 빅데이터 엔지니어 | python (59) | linux/aws/docker (24) | rdb (21) |
| devops/시스템 | linux (36) | aws (33) | python (28) |

### 인사이트

1. **범용 스킬을 걷어내야 직무 차이가 보인다.** `python`, `git`, `linux`는 거의 모든 직무에서 상위권에 등장하는 범용 스킬이었고, 이 셋을 제외하고 다시 그리자 직무별 패턴이 뚜렷해졌습니다.
2. **인프라는 공유, 목적은 분화.** devops와 빅데이터 엔지니어는 aws·docker·kubernetes를 공유하지만, 빅데이터는 데이터/ML(rdb·pytorch), devops는 서버 운영(java·spring)으로 갈렸습니다. 따라서 인프라 스택을 갖추면 함께 지원할 수 있는 후보가 됩니다.
3. **가설이 빗나간 지점.** 빅데이터 엔지니어의 SQL 비중을 높게 예상했으나 rdb는 21%에 그쳤고 kafka는 상위 25개 밖이었습니다. 표본(29건)의 한계일 수도, 점핏 공고가 적재 인프라 중심이라 쿼리·메시징을 덜 명시하는 경향일 수도 있습니다.

---

## 한계

- **표본 규모(372건):** 직무별로는 20~30건 수준이라, 결과는 정밀 비율이 아닌 **경향성**으로 해석해야 합니다.
- **DE/DA 미구분:** 점핏은 데이터 분석가를 독립 직무로 분류하지 않아(빅데이터/AI에 흡수) DE와 DA를 분리 비교할 수 없었습니다.
- **신입/경력 미구분:** 신입 공고가 36건뿐이라 직무별 세분이 어려워, 경력 공고를 포함해 분석했습니다.

## 향후 분석 방향

스킬 동시 출현(co-occurrence) 분석 · 수집 시점 비교 · 신입 vs 전체 비교

---

## 기술 스택

`Python` (pandas, seaborn, matplotlib) · `PostgreSQL` (JSONB, 다중 라벨 집계) · `Docker`

## 폴더 구조

```
jumpit-job-posting-pipeline/
├─ .github/
│  └─ workflows/
│     └─ ci.yml
├─ data/                                        # 분석 기준 데이터
│  └─ gold_skill_for_job.csv
├─ notebooks/                                   # 데이터 분석 및 시각화 노트북
│  └─ vis.ipynb
├─ outputs/                                     # 분석 결과 이미지
│  ├─ heatmap_all.png
│  └─ heatmap_filtered.png
├─ scripts/                                     # 데이터 적재 및 정제 실행 스크립트
│  ├─ load_bronze_jumpit.py
│  └─ build_silver_from_bronze.py
├─ sql/                                         # PostgreSQL schema/table 생성 SQL
│  ├─ 00_create_schemas.sql
│  ├─ bronze/
│  │  └─ 01_create_raw_job_postings.sql
│  └─ silver/
│     ├─ 01_create_posting_categories.sql
│     └─ 02_create_posting_skills.sql
├─ src/                                         # 점핏 수집기 등 프로젝트 소스 코드
│  └─ job_pipeline/
│     └─ extractors/
│        └─ jumpit.py
├─ tests/                                       # pytest 테스트 코드
│  ├─ test_jumpit_extractor.py
│  └─ test_build_silver_from_bronze.py
├─ .env.example
├─ .gitignore
├─ docker-compose.yml                           # 로컬 PostgreSQL 실행 설정
├─ pytest.ini
├─ requirements.txt                             # Python 의존성 목록
└─ README.md                                    # 프로젝트 설명 문서
```


--------------------------------------