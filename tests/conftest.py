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
    def _build_job(
        external_id, company="test_name", remote=False, source="test_source"
    ):
        job = {
            "external_id": external_id,
            "title": "test_title",
            "company": company,
            "location": "test_location",
            "remote": remote,
            "url": "test_url",
            "source": source,
        }
        return job

    return _build_job


@pytest.fixture
def raw_arbeitnow_job():
    return {
        "slug": "job-1",
        "company_name": "Company",
        "title": "Job 1",
        "remote": True,
        "url": "https://example.com",
        "location": "siedlce",
        "tags": ["elevator", "picasso"],
    }


@pytest.fixture
def normalized_arbeitnow_job():
    return {
        "external_id": "job-1",
        "company": "Company",
        "title": "Job 1",
        "remote": True,
        "url": "https://example.com",
        "location": "siedlce",
        "source": "arbeitnow",
    }


@pytest.fixture
def raw_remotive_job():
    return {
        "id": 500,
        "url": "https://example.com",
        "company_name": "Company",
        "title": "Job 1",
        "candidate_required_location": "siedlce",
        "tags": ["elevator", "picasso"],
        "salary": "75k - 95k",
    }


@pytest.fixture
def normalized_remotive_job():
    return {
        "external_id": "500",
        "company": "Company",
        "title": "Job 1",
        "remote": True,
        "url": "https://example.com",
        "location": "siedlce",
        "source": "remotive",
    }


@pytest.fixture
def raw_adzuna_job():
    return {
        "id": "500",
        "redirect_url": "https://example.com",
        "company": {"display_name": "Company"},
        "title": "Job 1",
        "location": {"display_name": "Warszawa, Mazowieckie"},
        "salary_min": 2222,
        "salary_max": 3222,
        "description": "Job 1, yea",
    }


@pytest.fixture
def normalized_adzuna_job():
    return {
        "external_id": "500",
        "company": "Company",
        "title": "Job 1",
        "remote": False,
        "url": "https://example.com",
        "location": "Warszawa, Mazowieckie",
        "source": "adzuna",
    }


@pytest.fixture
def raw_jobicy_job():
    return {
        "id": 500,
        "url": "https://example.com",
        "companyName": "Company",
        "jobTitle": "Job 1",
        "jobGeo": "Poland",
        "jobDescription": "Job 1, yea",
        "jobSlug": "job-1",
    }


@pytest.fixture
def normalized_jobicy_job():
    return {
        "external_id": "500",
        "company": "Company",
        "title": "Job 1",
        "remote": True,
        "url": "https://example.com",
        "location": "Poland",
        "source": "jobicy",
    }


@pytest.fixture
def raw_remoteok_job():
    return {
        "id": "43242",
        "url": "https://example.com",
        "company": "Company",
        "position": "job2",
        "location": "Europe",
        "tags": ["elevator", "picasso"],
        "slug": "tech-lead-company",
    }


@pytest.fixture
def normalized_remoteok_job():
    return {
        "external_id": "43242",
        "company": "Company",
        "title": "job2",
        "remote": True,
        "url": "https://example.com",
        "location": "Europe",
        "source": "remoteok",
    }


@pytest.fixture
def raw_himalayas_job():
    return {
        "guid": "https://himalayas.app/companies/company/jobs/junior-python-developer",
        "applicationLink": "https://himalayas.app/companies/company/jobs/junior-python-developer?utm_source=api",
        "companyName": "Company",
        "title": "Job 1",
        "locationRestrictions": ["Poland", "Netherlands"],
        "seniority": ["Entry-level"],
    }


@pytest.fixture
def normalized_himalayas_job():
    return {
        "external_id": "https://himalayas.app/companies/company/jobs/junior-python-developer",
        "url": "https://himalayas.app/companies/company/jobs/junior-python-developer?utm_source=api",
        "company": "Company",
        "title": "Job 1",
        "remote": True,
        "location": "Poland, Netherlands",
        "source": "himalayas",
    }
