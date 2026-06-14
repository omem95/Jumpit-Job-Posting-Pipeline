from pathlib import Path

import psycopg


def load_env(env_path: Path) -> dict:
    env_values = {}

    with env_path.open(encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            key, value = line.split("=", 1)
            env_values[key] = value

    return env_values


def normalize_skill(skill: str) -> str:
    normalized = " ".join(skill.lower().strip().split())

    if not normalized:
        return ""

    if "spring" in normalized:
        return "spring"

    if normalized in {"sql", "rdb", "db"}:
        return "rdb"

    if normalized == "k8s":
        return "kubernetes"

    if normalized.startswith("amazon ") or normalized.startswith("aws "):
        return "aws"

    if normalized.startswith("azure "):
        return "azure"

    if normalized.startswith("gcp ") or normalized.startswith("google "):
        return "gcp"

    if normalized in {"amazon", "aws", "azure", "gcp", "google cloud"}:
        if normalized == "amazon":
            return "aws"
        if normalized == "google cloud":
            return "gcp"
        return normalized

    return normalized


def normalize_skills(tech_stack) -> list[str]:
    if not isinstance(tech_stack, list):
        return []

    normalized_skills = []

    for skill in tech_stack:
        normalized_skill = normalize_skill(str(skill))

        if normalized_skill:
            normalized_skills.append(normalized_skill)

    return sorted(set(normalized_skills))


def split_job_categories(job_category: str) -> list[str]:
    if not job_category:
        return []

    categories = []

    for category in job_category.split(","):
        category = category.strip()

        if category:
            categories.append(category)

    return categories


def build_category_rows(bronze_row: dict) -> list[dict]:
    categories = split_job_categories(bronze_row.get("job_category", ""))

    rows = []

    for category in categories:
        rows.append(
            {
                **_base_silver_row(bronze_row),
                "job_category": category,
            }
        )

    return rows


def build_skill_rows(bronze_row: dict) -> list[dict]:
    skills = normalize_skills(bronze_row.get("tech_stack"))

    rows = []

    for skill in skills:
        rows.append(
            {
                **_base_silver_row(bronze_row),
                "skill": skill,
            }
        )

    return rows


def _base_silver_row(bronze_row: dict) -> dict:
    return {
        "raw_id": bronze_row["raw_id"],
        "posting_id": bronze_row["posting_id"],
        "title": bronze_row["title"],
        "company_name": bronze_row["company_name"],
        "career": bronze_row["career"],
        "end_date": bronze_row["end_date"],
        "work_location": bronze_row["work_location"],
        "posting_url": bronze_row["posting_url"],
        "bronze_collection_time": bronze_row["collection_time"],
    }


def fetch_bronze_rows(cursor) -> list[dict]:
    cursor.execute(
        """
        select
            raw_id,
            posting_id,
            title,
            company_name,
            tech_stack,
            career,
            end_date,
            work_location,
            posting_url,
            collection_time,
            job_category
        from bronze.raw_job_postings
        order by raw_id
        """
    )

    columns = [column.name for column in cursor.description]
    return [dict(zip(columns, row, strict=True)) for row in cursor.fetchall()]


def insert_category_row(cursor, row: dict) -> None:
    cursor.execute(
        """
        insert into silver.posting_categories (
            raw_id,
            posting_id,
            title,
            company_name,
            job_category,
            career,
            end_date,
            work_location,
            posting_url,
            bronze_collection_time
        )
        values (
            %(raw_id)s,
            %(posting_id)s,
            %(title)s,
            %(company_name)s,
            %(job_category)s,
            %(career)s,
            %(end_date)s,
            %(work_location)s,
            %(posting_url)s,
            %(bronze_collection_time)s
        )
        on conflict (raw_id, job_category) do nothing
        """,
        row,
    )


def insert_skill_row(cursor, row: dict) -> None:
    cursor.execute(
        """
        insert into silver.posting_skills (
            raw_id,
            posting_id,
            title,
            company_name,
            skill,
            career,
            end_date,
            work_location,
            posting_url,
            bronze_collection_time
        )
        values (
            %(raw_id)s,
            %(posting_id)s,
            %(title)s,
            %(company_name)s,
            %(skill)s,
            %(career)s,
            %(end_date)s,
            %(work_location)s,
            %(posting_url)s,
            %(bronze_collection_time)s
        )
        on conflict (raw_id, skill) do nothing
        """,
        row,
    )


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    env_values = load_env(project_root / ".env")

    connection_info = {
        "host": "localhost",
        "port": env_values["POSTGRES_PORT"],
        "dbname": env_values["POSTGRES_DB"],
        "user": env_values["POSTGRES_USER"],
        "password": env_values["POSTGRES_PASSWORD"],
    }

    with psycopg.connect(**connection_info) as connection:
        with connection.cursor() as cursor:
            bronze_rows = fetch_bronze_rows(cursor)
            category_rows = []
            skill_rows = []

            for bronze_row in bronze_rows:
                category_rows.extend(build_category_rows(bronze_row))
                skill_rows.extend(build_skill_rows(bronze_row))

            cursor.execute("delete from silver.posting_categories")
            cursor.execute("delete from silver.posting_skills")

            for category_row in category_rows:
                insert_category_row(cursor, category_row)

            for skill_row in skill_rows:
                insert_skill_row(cursor, skill_row)

    print(f"bronze rows read: {len(bronze_rows)}")
    print(f"category rows inserted: {len(category_rows)}")
    print(f"skill rows inserted: {len(skill_rows)}")


if __name__ == "__main__":
    main()
