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
    def _build_job(external_id, company="test_name", remote=False):
        job = {
            "external_id": external_id,
            "title": "test_title",
            "company": company,
            "location": "test_location",
            "remote": remote,
            "url": "test_url",
            "source": "test_source",
        }
        return job

    return _build_job
