import pytest

import db


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    test_path = tmp_path / "test.db"
    monkeypatch.setattr(db, "DB_NAME", test_path)

    return test_path


@pytest.fixture
def ready_db(db_path):
    db.init_db()
    return db_path


@pytest.fixture
def make_job():
    def _build_job(slug, company_name="test_name", remote=False):
        job = {
            "slug": slug,
            "title": "test_title",
            "company_name": company_name,
            "location": "test_location",
            "remote": remote,
            "url": "test_url",
        }
        return job

    return _build_job
