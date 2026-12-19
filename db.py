import sqlite3
import datetime
from datetime import UTC

DB_NAME = "jobs.db"
CREATE_JOBS_TABLE = """
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    company TEXT NOT NULL,
    location TEXT NOT NULL,
    remote INTEGER NOT NULL,
    url TEXT NOT NULL,
    first_seen_at TEXT NOT NULL,
    CONSTRAINT remote_chk CHECK (remote IN(0,1))
    )
"""


INSERT_JOBS = """
INSERT INTO jobs (slug, title, company, location, remote, url, first_seen_at)
VALUES (?, ?, ?, ?, ?, ?, ?)
"""


SELECT_JOBS = """
SELECT slug FROM jobs WHERE slug = ?
"""


ALL_JOBS = """
SELECT * FROM jobs ORDER BY id DESC
"""


NEW_JOBS = """
SELECT * FROM jobs WHERE first_seen_at = (SELECT MAX(first_seen_at) FROM jobs) ORDER BY id DESC
"""


JOBS_COUNT = """
SELECT COUNT(*) AS quantity FROM jobs
"""


JOBS_REMOTE = """
SELECT remote, COUNT(*) AS quantity FROM jobs GROUP BY remote
"""


JOBS_TOP_FIVE_COMPANIES = """
SELECT company, COUNT(*) AS quantity FROM jobs GROUP BY company ORDER BY quantity DESC, 
company COLLATE NOCASE LIMIT 5
"""


def _query_jobs(sql):
    with sqlite3.connect(DB_NAME) as connection:
        connection.row_factory = sqlite3.Row
        cursor = connection.execute(sql)
        rows = cursor.fetchall()
    connection.close()
    return rows


def init_db():
    with sqlite3.connect(DB_NAME) as connection:
        connection.execute(CREATE_JOBS_TABLE)
    connection.close()


def save_jobs(jobs):
    counter = 0
    with sqlite3.connect(DB_NAME) as connection:
        first_seen = datetime.datetime.now(UTC).isoformat()
        for job in jobs:
            values = (
                job["slug"],
                job["title"],
                job["company_name"],
                job["location"],
                job["remote"],
                job["url"],
                first_seen,
            )
            cursor = connection.execute(SELECT_JOBS, (job["slug"],))
            row = cursor.fetchone()
            if row:
                continue
            counter += 1
            connection.execute(INSERT_JOBS, values)
    connection.close()
    return counter


def list_jobs():
    return _query_jobs(ALL_JOBS)


def list_new_jobs():
    return _query_jobs(NEW_JOBS)


def count_jobs():
    return _query_jobs(JOBS_COUNT)[0]["quantity"]


def remote_jobs():
    return _query_jobs(JOBS_REMOTE)


def top_five_companies():
    return _query_jobs(JOBS_TOP_FIVE_COMPANIES)
