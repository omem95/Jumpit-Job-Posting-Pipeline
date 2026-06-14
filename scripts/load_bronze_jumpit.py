from pathlib import Path

import psycopg
from psycopg.types.json import Jsonb

from src.job_pipeline.extractors.jumpit import fetch_all_jumpit_postings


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


def insert_posting(cursor, posting: dict) -> int:
    cursor.execute(
        """
        insert into bronze.raw_job_postings (
            title,
            company_name,
            tech_stack,
            job_description,
            minimum_qualifications,
            preferred_qualifications,
            benefits,
            hiring_process,
            career,
            education,
            end_date,
            work_location,
            posting_url,
            posting_id,
            collection_time,
            job_category
        )
        values (
            %(title)s,
            %(company_name)s,
            %(tech_stack)s,
            %(job_description)s,
            %(minimum_qualifications)s,
            %(preferred_qualifications)s,
            %(benefits)s,
            %(hiring_process)s,
            %(career)s,
            %(education)s,
            %(end_date)s,
            %(work_location)s,
            %(posting_url)s,
            %(posting_id)s,
            %(collection_time)s,
            %(job_category)s
        )
        on conflict (posting_id) do nothing
        """,
        {
            **posting,
            "tech_stack": Jsonb(posting["tech_stack"]),
        },
    )

    return cursor.rowcount


def main():
    project_root = Path(__file__).resolve().parents[1]
    env_values = load_env(project_root / ".env")
    postings = fetch_all_jumpit_postings(max_scroll_requests=20)

    connection_info = {
        "host": "localhost",
        "port": env_values["POSTGRES_PORT"],
        "dbname": env_values["POSTGRES_DB"],
        "user": env_values["POSTGRES_USER"],
        "password": env_values["POSTGRES_PASSWORD"],
    }

    inserted_count = 0

    with psycopg.connect(**connection_info) as connection:
        with connection.cursor() as cursor:
            for posting in postings:
                inserted_count += insert_posting(cursor, posting)

    print(f"jumpit postings fetched: {len(postings)}")
    print(f"jumpit postings inserted: {inserted_count}")


if __name__ == "__main__":
    main()
