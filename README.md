# 채용 공고 데이터로 본 직무별 요구 스킬 분석

점핏(Jumpit) 채용 공고 **372건**을 수집·정제하여, **직무별로 어떤 기술 스택이 얼마나 요구되는지**를 비율 히트맵으로 분석한 프로젝트입니다.
구직자가 "무엇을 배워야 하고, 어떤 직무를 함께 지원할 수 있는지" 판단하는 데 도움이 되는 것을 목표로 했습니다.

> MS DataSchool 1기 최종 프로젝트(최우수상)를 개인 프로젝트로 재구성했습니다.
> 원 프로젝트: https://github.com/miny-genie/MS-DT-SCHOOL-3rd-project-DrawBridge

**상세 정리 (블로그)**
- [1. 파이프라인 구축](https://odmem-95.tistory.com/46) — 수집·적재·정제 과정
- [2. 분석 과정](https://odmem-95.tistory.com/45) — 질문 정의부터 인사이트·한계까지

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

















# Jumpit Job Posting Pipeline

점핏 공개 채용 공고 데이터를 가져와 PostgreSQL에 저장하고, 분석하기 쉬운 형태로 정제하는 학습용 데이터 파이프라인입니다.

현재 범위는 다음 단계입니다.

1. `bronze.raw_job_postings`: 점핏에서 가져온 원천 데이터를 저장합니다.
2. `silver.posting_categories`: 직무 카테고리만 펼친 분석용 데이터를 저장합니다.
3. `silver.posting_skills`: 스킬만 펼친 분석용 데이터를 저장합니다.

아직 mart, dim/fact 테이블은 만들지 않습니다.

## Bronze

`bronze.raw_job_postings`는 채용 공고 원본 1건을 저장합니다.

| 국문 | 영문 |
|---|---|
| 공고명 | `title` |
| 기업명 | `company_name` |
| 기술 스택 | `tech_stack` |
| 주요 업무 | `job_description` |
| 자격 요건 | `minimum_qualifications` |
| 우대 사항 | `preferred_qualifications` |
| 복지 및 혜택 | `benefits` |
| 채용 절차 | `hiring_process` |
| 경력 조건 | `career` |
| 학력 조건 | `education` |
| 마감일 | `end_date` |
| 근무 지역 | `work_location` |
| 공고 url | `posting_url` |
| 공고 id | `posting_id` |
| 수집 시각 | `collection_time` |
| 직무 카테고리 | `job_category` |

## Silver

### silver.posting_categories

직무 카테고리만 펼친 테이블입니다.

이 테이블의 1행은 **공고 1건 + 직무 카테고리 1개 조합**입니다.

```text
posting_id | job_category
100        | Backend
100        | Data Engineer
```

### silver.posting_skills

스킬만 펼친 테이블입니다.

이 테이블의 1행은 **공고 1건 + 스킬 1개 조합**입니다.

```text
posting_id | skill_name
100        | aws
100        | spring
```

카테고리별 스킬 수요를 보고 싶을 때는 두 테이블을 `posting_id`로 join합니다.

```sql
select
    c.job_category,
    s.skill_name,
    count(distinct c.posting_id) as posting_count
from silver.posting_categories c
join silver.posting_skills s
    on c.posting_id = s.posting_id
group by c.job_category, s.skill_name;
```

## Silver 정제 규칙

현재 적용하는 정제 규칙은 다음과 같습니다.

1. 직무 카테고리 결측 처리
   - 직무 카테고리(`job_category`)가 비어 있는 공고는 `silver.posting_categories`에서 제외합니다.

2. 스킬 결측 처리
   - 기술 스택(`tech_stack`)이 비어 있는 공고는 `silver.posting_skills`에서 제외합니다.

3. 직무 펼치기
   - 한 공고에 직무 카테고리가 여러 개 있으면 쉼표 기준으로 나눕니다.
   - `silver.posting_categories`에서는 한 행에 하나의 직무 카테고리만 남깁니다.

4. 스킬 펼치기
   - 한 공고에 스킬이 여러 개 있으면 스킬별로 나눕니다.
   - `silver.posting_skills`에서는 한 행에 하나의 스킬만 남깁니다.

5. 스킬 통합
   - 영문 스킬 데이터는 소문자로 변경합니다.
   - `spring boot`, `spring`, `spring framework` 등은 `spring`으로 통합합니다.
   - `sql`, `rdb`, `db`는 `rdb`로 통합합니다.
   - `mysql`, `oracle`, `redis`, `mongodb`, `elasticsearch`처럼 제품명이 명확한 DB는 개별 스킬로 유지합니다.
   - `amazon ...`, `aws ...`는 `aws`로 통합합니다.
   - `azure ...`는 `azure`로 통합합니다.
   - `gcp ...`, `google ...`은 `gcp`로 통합합니다.
   - `k8s`는 `kubernetes`로 통합합니다.

## Setup

`.env.example`을 참고해 `.env`를 만듭니다.

```powershell
copy .env.example .env
```

PostgreSQL 컨테이너를 실행합니다.

```powershell
docker compose up -d
```

필요한 Python 패키지를 설치합니다.

```powershell
pip install "psycopg[binary]"
```

## Create Tables

schema를 만듭니다.

```powershell
Get-Content -Raw sql/00_create_schemas.sql | docker compose exec -T postgres psql -U job_user -d job_postings
```

bronze 테이블을 만듭니다.

```powershell
Get-Content -Raw sql/bronze/01_create_raw_job_postings.sql | docker compose exec -T postgres psql -U job_user -d job_postings
```

silver 테이블을 만듭니다.

```powershell
Get-Content -Raw sql/silver/01_create_posting_categories.sql | docker compose exec -T postgres psql -U job_user -d job_postings
Get-Content -Raw sql/silver/02_create_posting_skills.sql | docker compose exec -T postgres psql -U job_user -d job_postings
```

## Load Bronze

점핏에서 현재 공고를 가져와 `bronze.raw_job_postings`에 적재합니다.

```powershell
python -m scripts.load_bronze_jumpit
```

이미 존재하는 `posting_id`는 중복 삽입하지 않고 건너뜁니다.

## Build Silver

bronze 데이터를 읽어서 silver 테이블 2개를 다시 만듭니다.

```powershell
python -m scripts.build_silver_from_bronze
```

이 스크립트는 기존 silver 데이터를 삭제한 뒤 다시 적재합니다. bronze 원본 데이터는 수정하지 않습니다.

## Check Data

bronze 행 수를 확인합니다.

```powershell
docker compose exec postgres psql -U job_user -d job_postings -c "select count(*) from bronze.raw_job_postings;"
```

silver 카테고리 행 수를 확인합니다.

```powershell
docker compose exec postgres psql -U job_user -d job_postings -c "select count(*) from silver.posting_categories;"
```

silver 스킬 행 수를 확인합니다.

```powershell
docker compose exec postgres psql -U job_user -d job_postings -c "select count(*) from silver.posting_skills;"
```

정제된 카테고리 데이터를 일부 확인합니다.

```powershell
docker compose exec postgres psql -U job_user -d job_postings -c "select posting_id, title, job_category from silver.posting_categories limit 10;"
```

정제된 스킬 데이터를 일부 확인합니다.

```powershell
docker compose exec postgres psql -U job_user -d job_postings -c "select posting_id, title, skill_name from silver.posting_skills limit 10;"
```

카테고리별 스킬 수요를 확인합니다.

```powershell
docker compose exec postgres psql -U job_user -d job_postings -c "select c.job_category, s.skill_name, count(distinct c.posting_id) as posting_count from silver.posting_categories c join silver.posting_skills s on c.posting_id = s.posting_id group by c.job_category, s.skill_name order by c.job_category, posting_count desc;"
```

## Test

테스트는 실제 점핏 웹 요청 없이 실행합니다.

```powershell
pytest
```

## Notes

- 로그인 우회, CAPTCHA 우회, 차단 우회는 구현하지 않습니다.
- 상세 페이지 HTML 구조가 바뀌면 상세 필드 파싱 로직도 수정해야 할 수 있습니다.
- 점핏에 없는 섹션은 빈 문자열로 저장합니다.
- 포트폴리오 학습용 소량 수집 흐름을 유지합니다.
