from unittest.mock import Mock

import pytest
import requests

from api import fetch_arbeitnow_jobs, normalize_arbeitnow_job


class FakeResponse:
    def __init__(self, data, status_code):
        self.data = data
        self.status_code = status_code

    def json(self):
        return self.data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.exceptions.HTTPError(self.status_code)


def test_fetch_jobs_returns_data_list(monkeypatch):
    jobs = [{"slug": "job-1"}, {"slug": "job-2"}]

    def fake_get(url, timeout):
        return FakeResponse(data={"data": jobs}, status_code=200)

    monkeypatch.setattr("requests.get", fake_get)
    result = fetch_arbeitnow_jobs()

    assert result == jobs


@pytest.mark.parametrize("status_code", (400, 429, 504))
def test_fetch_jobs_raises_error_when_status_code_400_or_more(monkeypatch, status_code):

    def fake_get(url, timeout):
        return FakeResponse(data={"data": []}, status_code=status_code)

    monkeypatch.setattr("requests.get", fake_get)
    with pytest.raises(requests.exceptions.HTTPError):
        fetch_arbeitnow_jobs()


def test_fetch_job_raises_key_error_when_no_data(monkeypatch):

    response = Mock()
    response.json.return_value = {"links": [], "meta": []}
    get = Mock(return_value=response)
    monkeypatch.setattr("requests.get", get)

    with pytest.raises(KeyError):
        fetch_arbeitnow_jobs()


def test_normalize_arbeitnow_job_returns_common_format():
    raw_job = {
        "slug": "job-1",
        "company_name": "Company",
        "title": "Job 1",
        "remote": True,
        "url": "https://example.com",
        "location": "siedlce",
        "tags": ["elevator", "picasso"],
    }
    expected_job = {
        "external_id": "job-1",
        "company": "Company",
        "title": "Job 1",
        "remote": True,
        "url": "https://example.com",
        "location": "siedlce",
        "source": "arbeitnow",
    }
    normalized_job = normalize_arbeitnow_job(raw_job)

    assert normalized_job == expected_job
