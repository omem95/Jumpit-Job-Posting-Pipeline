create table if not exists silver.posting_skills (
    skill_id bigint generated always as identity primary key,
    raw_id bigint not null references bronze.raw_job_postings(raw_id),
    posting_id text not null,
    title text,
    company_name text,
    skill_name text not null,
    career text,
    end_date text,
    work_location text,
    posting_url text,
    bronze_collection_time timestamptz,
    silver_created_at timestamptz default now(),
    unique (raw_id, skill_name)
);
