from datetime import datetime, timezone

from scripts.build_silver_from_bronze import (
    build_category_rows,
    build_skill_rows,
    normalize_skill,
    normalize_skills,
    split_job_categories,
)


def test_normalize_skill_integrates_skill_names():
    assert normalize_skill("Spring Boot") == "spring"
    assert normalize_skill("Spring Framework") == "spring"
    assert normalize_skill("SQL") == "rdb"
    assert normalize_skill("DB") == "rdb"
    assert normalize_skill("MySQL") == "mysql"
    assert normalize_skill("AWS Lambda") == "aws"
    assert normalize_skill("Amazon EC2") == "aws"
    assert normalize_skill("Azure DevOps") == "azure"
    assert normalize_skill("Google Cloud Platform") == "gcp"
    assert normalize_skill("K8s") == "kubernetes"


def test_normalize_skills_lowercases_deduplicates_and_sorts():
    result = normalize_skills(
        [
            "Spring Boot",
            "spring framework",
            "MySQL",
            "AWS Lambda",
            "amazon ec2",
            "K8s",
            "SQL",
        ]
    )

    assert result == ["aws", "kubernetes", "mysql", "rdb", "spring"]


def test_split_job_categories_removes_empty_values():
    result = split_job_categories("Backend, Data Engineer, ")

    assert result == ["Backend", "Data Engineer"]


def test_build_category_rows_expands_only_categories():
    bronze_row = _sample_bronze_row()

    result = build_category_rows(bronze_row)

    assert len(result) == 2
    assert result[0]["job_category"] == "Backend"
    assert result[1]["job_category"] == "Data Engineer"
    assert "skill_name" not in result[0]


def test_build_skill_rows_expands_only_skills():
    bronze_row = _sample_bronze_row()

    result = build_skill_rows(bronze_row)

    assert len(result) == 2
    assert result[0]["skill_name"] == "aws"
    assert result[1]["skill_name"] == "spring"
    assert "job_category" not in result[0]


def test_build_category_rows_excludes_missing_job_category():
    bronze_row = {**_sample_bronze_row(), "job_category": ""}

    assert build_category_rows(bronze_row) == []


def test_build_skill_rows_excludes_missing_skills():
    bronze_row = {**_sample_bronze_row(), "tech_stack": []}

    assert build_skill_rows(bronze_row) == []


def _sample_bronze_row() -> dict:
    return {
        "raw_id": 1,
        "posting_id": "100",
        "title": "Backend Developer",
        "company_name": "Greenbyte Labs",
        "tech_stack": ["Spring Boot", "AWS Lambda"],
        "career": "3~5 years",
        "end_date": "2026-06-30T23:59:59",
        "work_location": "Seoul",
        "posting_url": "https://jumpit.saramin.co.kr/position/100",
        "collection_time": datetime(2026, 6, 11, tzinfo=timezone.utc),
        "job_category": "Backend,Data Engineer",
    }
