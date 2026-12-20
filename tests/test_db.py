import sqlite3

import db


def _count_rows(path):
    conn = sqlite3.connect(path)
    row = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()
    conn.close()
    return row[0]


def test_init_db(db_path):

    db.init_db()
    assert db_path.exists()

    conn = sqlite3.connect(db_path)
    row = conn.execute("SELECT * FROM sqlite_master WHERE type='table'").fetchone()
    conn.close()

    assert row[1] == "jobs"


def test_save_jobs_saves_new_jobs_and_returns_count(ready_db, make_job):
    jobs = [make_job("test-job-1"), make_job("test-job-2")]

    results = db.save_jobs(jobs)
    rows_in_db = _count_rows(ready_db)

    assert results == 2
    assert rows_in_db == 2


def test_save_jobs_skips_duplicates(ready_db, make_job):
    db.save_jobs([make_job("test-job-1"), make_job("test-job-2")])

    results = db.save_jobs([make_job("test-job-1"), make_job("test-job-3")])
    rows_in_db = _count_rows(ready_db)

    assert results == 1
    assert rows_in_db == 3


def test_save_jobs_uses_same_first_seen_at(ready_db, make_job):
    jobs = [make_job("test-job-1"), make_job("test-job-2")]
    db.save_jobs(jobs)
    conn = sqlite3.connect(ready_db)
    row = conn.execute("SELECT COUNT(DISTINCT first_seen_at) FROM jobs").fetchone()
    conn.close()

    assert row[0] == 1


def test_list_jobs_return_empty_list_when_db_is_empty(ready_db):
    jobs_list = db.list_jobs()

    assert jobs_list == []


def test_list_jobs_returns_all_jobs(ready_db, make_job):
    jobs = [make_job("test-job-1"), make_job("test-job-2"), make_job("test-job-3")]
    db.save_jobs(jobs)
    jobs_list = db.list_jobs()

    assert [job["external_id"] for job in jobs_list] == [
        "test-job-3",
        "test-job-2",
        "test-job-1",
    ]
    assert len(jobs_list) == 3


def test_list_jobs_sorts_newest_first(ready_db, make_job):
    jobs = [make_job("test-job-1"), make_job("test-job-2")]
    db.save_jobs(jobs)
    second_jobs = [make_job("test-job-3"), make_job("test-job-4")]
    db.save_jobs(second_jobs)
    jobs_list = db.list_jobs()

    assert len(jobs_list) == 4
    assert [job["external_id"] for job in jobs_list] == [
        "test-job-4",
        "test-job-3",
        "test-job-2",
        "test-job-1",
    ]


def test_list_new_jobs_returns_only_new_jobs(ready_db, make_job):
    jobs = [make_job("test-job-1"), make_job("test-job-2")]
    db.save_jobs(jobs)
    second_jobs = [make_job("test-job-3"), make_job("test-job-2")]
    db.save_jobs(second_jobs)
    jobs_list = db.list_new_jobs()

    assert len(jobs_list) == 1
    assert [job["external_id"] for job in jobs_list] == ["test-job-3"]


def test_list_new_jobs_returns_empty_list_when_db_is_empty(ready_db):
    jobs_list = db.list_new_jobs()

    assert jobs_list == []


def test_count_jobs_returns_zero_when_db_is_empty(ready_db):
    jobs_count = db.count_jobs()

    assert jobs_count == 0


def test_count_jobs_returns_jobs_count(ready_db, make_job):
    jobs = [make_job("test-job-1"), make_job("test-job-2")]
    db.save_jobs(jobs)
    jobs_count = db.count_jobs()

    assert jobs_count == 2


def test_remote_jobs_returns_empty_list_when_db_is_empty(ready_db):
    jobs_remote = db.remote_jobs()

    assert jobs_remote == []


def test_remote_jobs_count_remote_and_on_site(ready_db, make_job):
    jobs = [
        make_job("test-job-1"),
        make_job("test-job-2", remote=True),
        make_job("test-job-3", remote=True),
    ]
    db.save_jobs(jobs)
    jobs_remote = db.remote_jobs()

    results = {row["remote"]: row["quantity"] for row in jobs_remote}
    assert results == {0: 1, 1: 2}


def test_top_five_companies_returns_empty_list_when_db_is_empty(ready_db):
    jobs_top = db.top_five_companies()

    assert jobs_top == []


def test_top_five_companies_sorted_by_count_desc(ready_db, make_job):
    jobs = [
        make_job("test-job-1", company="Kamileg"),
        make_job("test-job-2", company="Kamileg"),
        make_job("test-job-3", company="Kamileg"),
        make_job("test-job-4", company="Angjel"),
        make_job("test-job-5", company="Angjel"),
        make_job("test-job-6", company="Sukzur"),
    ]
    db.save_jobs(jobs)
    jobs_top = db.top_five_companies()

    assert [(row["company"], row["quantity"]) for row in jobs_top] == [
        ("Kamileg", 3),
        ("Angjel", 2),
        ("Sukzur", 1),
    ]


def test_top_five_companies_returns_only_five_records(ready_db, make_job):
    jobs = [
        make_job("test-job-1", company="Kamileg"),
        make_job("test-job-2", company="Kamileg"),
        make_job("test-job-3", company="Kamileg"),
        make_job("test-job-4", company="Angjel"),
        make_job("test-job-5", company="Angjel"),
        make_job("test-job-6", company="Angjel"),
        make_job("test-job-7", company="Sukzur"),
        make_job("test-job-8", company="Sukzur"),
        make_job("test-job-9", company="Sukzur"),
        make_job("test-job-10", company="Puczi"),
        make_job("test-job-11", company="Puczi"),
        make_job("test-job-12", company="Puczi"),
        make_job("test-job-13", company="Saka"),
        make_job("test-job-14", company="Saka"),
        make_job("test-job-15", company="Saka"),
        make_job("test-job-16", company="Ruru"),
        make_job("test-job-17", company="Ruru"),
    ]
    db.save_jobs(jobs)
    jobs_top = db.top_five_companies()

    assert len(jobs_top) == 5
    assert {(row["company"], row["quantity"]) for row in jobs_top} == {
        ("Kamileg", 3),
        ("Angjel", 3),
        ("Sukzur", 3),
        ("Puczi", 3),
        ("Saka", 3),
    }


def test_jobs_per_source_returns_count_per_source(ready_db, make_job):
    jobs = [
        make_job("test-job-1", source="arbeitnow"),
        make_job("test-job-2", source="arbeitnow"),
        make_job("test-job-1", source="remotive"),
    ]
    db.save_jobs(jobs)
    results = db.jobs_per_source()
    assert {(row["source"], row["quantity"]) for row in results} == {
        ("arbeitnow", 2),
        ("remotive", 1),
    }


def test_jobs_per_source_returns_empty_list_when_db_is_empty(ready_db):
    results = db.jobs_per_source()

    assert results == []
