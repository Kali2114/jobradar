from unittest.mock import Mock

import pytest
import requests

from api import (
    ADZUNA_URL,
    fetch_adzuna_jobs,
    fetch_all_jobs,
    fetch_arbeitnow_jobs,
    fetch_himalayas_jobs,
    fetch_jobicy_jobs,
    fetch_remoteok_jobs,
    fetch_remotive_jobs,
    normalize_adzuna_job,
    normalize_arbeitnow_job,
    normalize_himalayas_job,
    normalize_jobicy_job,
    normalize_remoteok_job,
    normalize_remotive_job,
)


class FakeResponse:
    def __init__(self, data, status_code):
        self.data = data
        self.status_code = status_code

    def json(self):
        return self.data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.exceptions.HTTPError(self.status_code)


@pytest.mark.parametrize(
    "fetch_func, key",
    [
        (fetch_arbeitnow_jobs, "data"),
        (fetch_remotive_jobs, "jobs"),
        (fetch_adzuna_jobs, "results"),
        (fetch_jobicy_jobs, "jobs"),
        (fetch_remoteok_jobs, "unused"),
        (fetch_himalayas_jobs, "jobs"),
    ],
)
@pytest.mark.parametrize("status_code", (400, 429, 504))
def test_fetch_jobs_raises_error_when_status_code_400_or_more(
    monkeypatch, status_code, fetch_func, key
):

    def fake_get(url, timeout):
        return FakeResponse(data={key: []}, status_code=status_code)

    monkeypatch.setattr("requests.get", fake_get)
    with pytest.raises(requests.exceptions.HTTPError):
        fetch_func()


@pytest.mark.parametrize(
    "fetch_func",
    [
        fetch_arbeitnow_jobs,
        fetch_remotive_jobs,
        fetch_adzuna_jobs,
        fetch_jobicy_jobs,
        fetch_remoteok_jobs,
        fetch_himalayas_jobs,
    ],
)
def test_fetch_jobs_raises_key_error_when_response_has_unexpected_shape(
    monkeypatch, fetch_func
):

    response = Mock()
    response.json.return_value = {"links": [], "meta": []}
    get = Mock(return_value=response)
    monkeypatch.setattr("requests.get", get)

    with pytest.raises(KeyError):
        fetch_func()


def test_normalize_arbeitnow_job_returns_common_format(
    raw_arbeitnow_job, normalized_arbeitnow_job
):
    normalized_job = normalize_arbeitnow_job(raw_arbeitnow_job)

    assert normalized_job == normalized_arbeitnow_job


def test_normalize_remotive_job_returns_common_format(
    raw_remotive_job, normalized_remotive_job
):
    normalized_job = normalize_remotive_job(raw_remotive_job)

    assert normalized_job == normalized_remotive_job


def test_normalize_adzuna_job_returns_common_format(
    raw_adzuna_job, normalized_adzuna_job
):
    normalized_job = normalize_adzuna_job(raw_adzuna_job)

    assert normalized_job == normalized_adzuna_job


def test_normalize_jobicy_job_returns_common_format(
    raw_jobicy_job, normalized_jobicy_job
):
    normalized_job = normalize_jobicy_job(raw_jobicy_job)

    assert normalized_job == normalized_jobicy_job


def test_normalize_remoteok_returns_common_format(
    raw_remoteok_job, normalized_remoteok_job
):
    normalized_job = normalize_remoteok_job(raw_remoteok_job)

    assert normalized_job == normalized_remoteok_job


def test_normalize_himalayas_returns_common_format(
    raw_himalayas_job, normalized_himalayas_job
):
    normalized_job = normalize_himalayas_job(raw_himalayas_job)

    assert normalized_job == normalized_himalayas_job


def test_fetch_all_jobs_returns_normalized_jobs(
    monkeypatch,
    raw_arbeitnow_job,
    normalized_arbeitnow_job,
    raw_remotive_job,
    normalized_remotive_job,
    raw_adzuna_job,
    normalized_adzuna_job,
    raw_jobicy_job,
    normalized_jobicy_job,
    raw_remoteok_job,
    normalized_remoteok_job,
    raw_himalayas_job,
    normalized_himalayas_job,
):
    raw_arbeitnow_job_dict = {**raw_arbeitnow_job, "slug": "job-10"}
    jobs_list = [raw_arbeitnow_job, raw_arbeitnow_job_dict]
    mock_fetch_arbeitnow_jobs = Mock(return_value=jobs_list)
    mock_fetch_remotive_jobs = Mock(return_value=[raw_remotive_job])
    mock_fetch_adzuna_jobs = Mock(return_value=[raw_adzuna_job])
    mock_fetch_jobicy_jobs = Mock(return_value=[raw_jobicy_job])
    mock_fetch_remoteok_jobs = Mock(return_value=[raw_remoteok_job])
    mock_fetch_himalayas_jobs = Mock(return_value=[raw_himalayas_job])
    monkeypatch.setattr("api.fetch_arbeitnow_jobs", mock_fetch_arbeitnow_jobs)
    monkeypatch.setattr("api.fetch_remotive_jobs", mock_fetch_remotive_jobs)
    monkeypatch.setattr("api.fetch_adzuna_jobs", mock_fetch_adzuna_jobs)
    monkeypatch.setattr("api.fetch_jobicy_jobs", mock_fetch_jobicy_jobs)
    monkeypatch.setattr("api.fetch_remoteok_jobs", mock_fetch_remoteok_jobs)
    monkeypatch.setattr("api.fetch_himalayas_jobs", mock_fetch_himalayas_jobs)
    result = fetch_all_jobs("python")
    mock_fetch_adzuna_jobs.assert_called_once_with(keyword="python")
    expected = (
        [],
        [
            normalized_arbeitnow_job,
            {**normalized_arbeitnow_job, "external_id": "job-10"},
            normalized_remotive_job,
            normalized_adzuna_job,
            normalized_jobicy_job,
            normalized_remoteok_job,
            normalized_himalayas_job,
        ],
    )
    assert result == expected


@pytest.mark.parametrize(
    "fetch_func, key",
    [
        (fetch_arbeitnow_jobs, "data"),
        (fetch_remotive_jobs, "jobs"),
        (fetch_adzuna_jobs, "results"),
        (fetch_jobicy_jobs, "jobs"),
        (fetch_himalayas_jobs, "jobs"),
    ],
)
def test_fetch_jobs_returns_jobs_list(monkeypatch, fetch_func, key):
    jobs = [{"id": 1}, {"id": 2}]

    def fake_get(url, timeout):
        return FakeResponse(data={key: jobs}, status_code=200)

    monkeypatch.setattr("requests.get", fake_get)
    result = fetch_func()

    assert result == jobs


@pytest.mark.parametrize(
    "arbeitnow_fails, remotive_fails, adzuna_fails, jobicy_fails, remoteok_fails, himalayas_fails, expected",
    [
        [
            True,
            True,
            True,
            True,
            True,
            True,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remotive jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with remoteok jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            True,
            True,
            True,
            True,
            True,
            False,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remotive jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with remoteok jobs",
            ],
        ],
        [
            True,
            True,
            True,
            True,
            False,
            True,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remotive jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            True,
            True,
            True,
            True,
            False,
            False,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remotive jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with jobicy jobs",
            ],
        ],
        [
            True,
            True,
            True,
            False,
            True,
            True,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remotive jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with remoteok jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            True,
            True,
            True,
            False,
            True,
            False,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remotive jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with remoteok jobs",
            ],
        ],
        [
            True,
            True,
            True,
            False,
            False,
            True,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remotive jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            True,
            True,
            True,
            False,
            False,
            False,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remotive jobs",
                "RequestException: Error with adzuna jobs",
            ],
        ],
        [
            True,
            True,
            False,
            True,
            True,
            True,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remotive jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with remoteok jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            True,
            True,
            False,
            True,
            True,
            False,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remotive jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with remoteok jobs",
            ],
        ],
        [
            True,
            True,
            False,
            True,
            False,
            True,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remotive jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            True,
            True,
            False,
            True,
            False,
            False,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remotive jobs",
                "RequestException: Error with jobicy jobs",
            ],
        ],
        [
            True,
            True,
            False,
            False,
            True,
            True,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remotive jobs",
                "RequestException: Error with remoteok jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            True,
            True,
            False,
            False,
            True,
            False,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remotive jobs",
                "RequestException: Error with remoteok jobs",
            ],
        ],
        [
            True,
            True,
            False,
            False,
            False,
            True,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remotive jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            True,
            True,
            False,
            False,
            False,
            False,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remotive jobs",
            ],
        ],
        [
            True,
            False,
            True,
            True,
            True,
            True,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with remoteok jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            True,
            False,
            True,
            True,
            True,
            False,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with remoteok jobs",
            ],
        ],
        [
            True,
            False,
            True,
            True,
            False,
            True,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            True,
            False,
            True,
            True,
            False,
            False,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with jobicy jobs",
            ],
        ],
        [
            True,
            False,
            True,
            False,
            True,
            True,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with remoteok jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            True,
            False,
            True,
            False,
            True,
            False,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with remoteok jobs",
            ],
        ],
        [
            True,
            False,
            True,
            False,
            False,
            True,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            True,
            False,
            True,
            False,
            False,
            False,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with adzuna jobs",
            ],
        ],
        [
            True,
            False,
            False,
            True,
            True,
            True,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with remoteok jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            True,
            False,
            False,
            True,
            True,
            False,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with remoteok jobs",
            ],
        ],
        [
            True,
            False,
            False,
            True,
            False,
            True,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            True,
            False,
            False,
            True,
            False,
            False,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with jobicy jobs",
            ],
        ],
        [
            True,
            False,
            False,
            False,
            True,
            True,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remoteok jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            True,
            False,
            False,
            False,
            True,
            False,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with remoteok jobs",
            ],
        ],
        [
            True,
            False,
            False,
            False,
            False,
            True,
            [
                "RequestException: Error with arbeitnow jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            True,
            False,
            False,
            False,
            False,
            False,
            [
                "RequestException: Error with arbeitnow jobs",
            ],
        ],
        [
            False,
            True,
            True,
            True,
            True,
            True,
            [
                "RequestException: Error with remotive jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with remoteok jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            False,
            True,
            True,
            True,
            True,
            False,
            [
                "RequestException: Error with remotive jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with remoteok jobs",
            ],
        ],
        [
            False,
            True,
            True,
            True,
            False,
            True,
            [
                "RequestException: Error with remotive jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            False,
            True,
            True,
            True,
            False,
            False,
            [
                "RequestException: Error with remotive jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with jobicy jobs",
            ],
        ],
        [
            False,
            True,
            True,
            False,
            True,
            True,
            [
                "RequestException: Error with remotive jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with remoteok jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            False,
            True,
            True,
            False,
            True,
            False,
            [
                "RequestException: Error with remotive jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with remoteok jobs",
            ],
        ],
        [
            False,
            True,
            True,
            False,
            False,
            True,
            [
                "RequestException: Error with remotive jobs",
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            False,
            True,
            True,
            False,
            False,
            False,
            [
                "RequestException: Error with remotive jobs",
                "RequestException: Error with adzuna jobs",
            ],
        ],
        [
            False,
            True,
            False,
            True,
            True,
            True,
            [
                "RequestException: Error with remotive jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with remoteok jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            False,
            True,
            False,
            True,
            True,
            False,
            [
                "RequestException: Error with remotive jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with remoteok jobs",
            ],
        ],
        [
            False,
            True,
            False,
            True,
            False,
            True,
            [
                "RequestException: Error with remotive jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            False,
            True,
            False,
            True,
            False,
            False,
            [
                "RequestException: Error with remotive jobs",
                "RequestException: Error with jobicy jobs",
            ],
        ],
        [
            False,
            True,
            False,
            False,
            True,
            True,
            [
                "RequestException: Error with remotive jobs",
                "RequestException: Error with remoteok jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            False,
            True,
            False,
            False,
            True,
            False,
            [
                "RequestException: Error with remotive jobs",
                "RequestException: Error with remoteok jobs",
            ],
        ],
        [
            False,
            True,
            False,
            False,
            False,
            True,
            [
                "RequestException: Error with remotive jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            False,
            True,
            False,
            False,
            False,
            False,
            [
                "RequestException: Error with remotive jobs",
            ],
        ],
        [
            False,
            False,
            True,
            True,
            True,
            True,
            [
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with remoteok jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            False,
            False,
            True,
            True,
            True,
            False,
            [
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with remoteok jobs",
            ],
        ],
        [
            False,
            False,
            True,
            True,
            False,
            True,
            [
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            False,
            False,
            True,
            True,
            False,
            False,
            [
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with jobicy jobs",
            ],
        ],
        [
            False,
            False,
            True,
            False,
            True,
            True,
            [
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with remoteok jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            False,
            False,
            True,
            False,
            True,
            False,
            [
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with remoteok jobs",
            ],
        ],
        [
            False,
            False,
            True,
            False,
            False,
            True,
            [
                "RequestException: Error with adzuna jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            False,
            False,
            True,
            False,
            False,
            False,
            [
                "RequestException: Error with adzuna jobs",
            ],
        ],
        [
            False,
            False,
            False,
            True,
            True,
            True,
            [
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with remoteok jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            False,
            False,
            False,
            True,
            True,
            False,
            [
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with remoteok jobs",
            ],
        ],
        [
            False,
            False,
            False,
            True,
            False,
            True,
            [
                "RequestException: Error with jobicy jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            False,
            False,
            False,
            True,
            False,
            False,
            [
                "RequestException: Error with jobicy jobs",
            ],
        ],
        [
            False,
            False,
            False,
            False,
            True,
            True,
            [
                "RequestException: Error with remoteok jobs",
                "RequestException: Error with himalayas jobs",
            ],
        ],
        [
            False,
            False,
            False,
            False,
            True,
            False,
            [
                "RequestException: Error with remoteok jobs",
            ],
        ],
        [
            False,
            False,
            False,
            False,
            False,
            True,
            [
                "RequestException: Error with himalayas jobs",
            ],
        ],
    ],
)
def test_fetch_all_jobs_skips_failed_sources_and_reports_errors(
    monkeypatch,
    raw_arbeitnow_job,
    raw_remotive_job,
    raw_adzuna_job,
    raw_jobicy_job,
    raw_remoteok_job,
    raw_himalayas_job,
    remotive_fails,
    arbeitnow_fails,
    adzuna_fails,
    jobicy_fails,
    remoteok_fails,
    himalayas_fails,
    expected,
):
    return_jobs = []
    raw_arbeitnow_job_dict = {**raw_arbeitnow_job, "slug": "job-10"}
    raw_remotive_job_dict = {**raw_remotive_job, "id": 11}
    raw_adzuna_job_dict = {**raw_adzuna_job, "id": "12121221"}
    raw_jobicy_job_dict = {**raw_jobicy_job, "id": 23423}
    raw_remoteok_job_dict = {**raw_remoteok_job, "id": "123123455"}
    raw_himalayas_job_dict = {**raw_himalayas_job, "guid": "test-hima"}
    if arbeitnow_fails:
        arbeitnow_mock = Mock(
            side_effect=requests.exceptions.RequestException("timeout")
        )
    else:
        arbeitnow_mock = Mock()
        arbeitnow_mock.return_value = [raw_arbeitnow_job, raw_arbeitnow_job_dict]
        return_jobs.extend(
            [
                normalize_arbeitnow_job(raw_arbeitnow_job),
                normalize_arbeitnow_job(raw_arbeitnow_job_dict),
            ]
        )
    if remotive_fails:
        remotive_mock = Mock(
            side_effect=requests.exceptions.RequestException("timeout")
        )
    else:
        remotive_mock = Mock()
        remotive_mock.return_value = [raw_remotive_job, raw_remotive_job_dict]
        return_jobs.extend(
            [
                normalize_remotive_job(raw_remotive_job),
                normalize_remotive_job(raw_remotive_job_dict),
            ]
        )
    if adzuna_fails:
        adzuna_mock = Mock(side_effect=requests.exceptions.RequestException("timeout"))
    else:
        adzuna_mock = Mock()
        adzuna_mock.return_value = [raw_adzuna_job, raw_adzuna_job_dict]
        return_jobs.extend(
            [
                normalize_adzuna_job(raw_adzuna_job),
                normalize_adzuna_job(raw_adzuna_job_dict),
            ]
        )
    if jobicy_fails:
        jobicy_mock = Mock(side_effect=requests.exceptions.RequestException("timeout"))
    else:
        jobicy_mock = Mock()
        jobicy_mock.return_value = [raw_jobicy_job, raw_jobicy_job_dict]
        return_jobs.extend(
            [
                normalize_jobicy_job(raw_jobicy_job),
                normalize_jobicy_job(raw_jobicy_job_dict),
            ]
        )
    if remoteok_fails:
        remoteok_mock = Mock(
            side_effect=requests.exceptions.RequestException("timeout")
        )
    else:
        remoteok_mock = Mock()
        remoteok_mock.return_value = [raw_remoteok_job, raw_remoteok_job_dict]
        return_jobs.extend(
            [
                normalize_remoteok_job(raw_remoteok_job),
                normalize_remoteok_job(raw_remoteok_job_dict),
            ]
        )
    if himalayas_fails:
        himalayas_mock = Mock(
            side_effect=requests.exceptions.RequestException("timeout")
        )
    else:
        himalayas_mock = Mock()
        himalayas_mock.return_value = [raw_himalayas_job, raw_himalayas_job_dict]
        return_jobs.extend(
            [
                normalize_himalayas_job(raw_himalayas_job),
                normalize_himalayas_job(raw_himalayas_job_dict),
            ]
        )
    monkeypatch.setattr("api.fetch_remotive_jobs", remotive_mock)
    monkeypatch.setattr("api.fetch_arbeitnow_jobs", arbeitnow_mock)
    monkeypatch.setattr("api.fetch_adzuna_jobs", adzuna_mock)
    monkeypatch.setattr("api.fetch_jobicy_jobs", jobicy_mock)
    monkeypatch.setattr("api.fetch_remoteok_jobs", remoteok_mock)
    monkeypatch.setattr("api.fetch_himalayas_jobs", himalayas_mock)
    result = fetch_all_jobs()

    assert result == (expected, return_jobs)


@pytest.mark.parametrize(
    "keyword, expected",
    [
        ["python", "&what=python"],
        [None, ""],
    ],
)
def test_fetch_adzuna_jobs_adds_keyword_to_url(monkeypatch, keyword, expected):

    adzuna_mock = Mock()
    adzuna_mock.return_value = FakeResponse(data={"results": []}, status_code=200)
    monkeypatch.setattr("requests.get", adzuna_mock)
    fetch_adzuna_jobs(keyword)

    adzuna_mock.assert_called_once_with(f"{ADZUNA_URL}{expected}", timeout=5)


def test_fetch_remoteok_jobs_returns_jobs_list(monkeypatch):
    jobs = [{"legal": "somethings"}, {"company": "company1"}, {"company": "company2"}]

    def fake_get(url, timeout):
        return FakeResponse(data=jobs, status_code=200)

    monkeypatch.setattr("requests.get", fake_get)
    results = fetch_remoteok_jobs()

    assert results == jobs[1:]
