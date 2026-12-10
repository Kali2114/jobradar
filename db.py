import sqlite3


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