create table if not exists bronze.raw_job_postings (
    raw_id bigint generated always as identity primary key,
    title text,
    company_name text,
    tech_stack jsonb,
    job_description text,
    minimum_qualifications text,
    preferred_qualifications text,
    benefits text,
    hiring_process text,
    career text,
    education text,
    end_date text,
    work_location text,
    posting_url text,
    posting_id text unique,
    collection_time timestamptz,
    job_category text
);
