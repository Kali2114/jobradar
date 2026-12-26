import argparse
import sqlite3
from unittest.mock import Mock

import pytest

from main import _check_remote, fetch_command, list_command, show_jobs, stats_command


@pytest.mark.parametrize(
    "remote, expected",
    [
        (1, "Remote"),
        (0, "On site"),
    ],
)
def test_check_remote(remote, expected):
    payload = {"remote": remote}
    result = _check_remote(payload)

    assert result == expected


def test_show_jobs_prints_all_jobs(capsys):
    jobs = [
        {
            "title": "test_title1",
            "company": "test_company1",
            "location": "test_location1",
            "remote": 1,
        },
        {
            "title": "test_title2",
            "company": "test_company2",
            "location": "test_location2",
            "remote": 0,
        },
        {
            "title": "test_title3",
            "company": "test_company3",
            "location": "test_location3",
            "remote": 0,
        },
    ]
    results = show_jobs(jobs)

    assert results == 3
    captured = capsys.readouterr()
    assert captured.out == (
        "test_title1 | test_company1 | test_location1 | Remote\n"
        "test_title2 | test_company2 | test_location2 | On site\n"
        "test_title3 | test_company3 | test_location3 | On site\n"
    )


@pytest.mark.parametrize(
    "keyword, expected",
    [
        ("title3", 1),
        ("unknown", 0),
        ("Title2", 1),
        (None, 5),
        ("amazon", 2),
    ],
)
def test_show_jobs_filters_by_keyword(keyword, expected):
    jobs = [
        {
            "title": "test_title1",
            "company": "test_company1",
            "location": "test_location1",
            "remote": 1,
        },
        {
            "title": "test_title2",
            "company": "test_company2",
            "location": "test_location2",
            "remote": 0,
        },
        {
            "title": "test_title3",
            "company": "test_company3",
            "location": "test_location3",
            "remote": 0,
        },
        {
            "title": "amazon_sick1",
            "company": "test_company3",
            "location": "test_location3",
            "remote": 0,
        },
        {
            "title": "amazon_sic2",
            "company": "test_company3",
            "location": "test_location3",
            "remote": 0,
        },
    ]
    results = show_jobs(jobs, keyword)

    assert results == expected


@pytest.mark.parametrize(
    "errors, jobs, expected",
    [
        [
            ["timeout: error with remotive"],
            ["arbeitnow1", "arbeitnow2", "arbeitnow3"],
            "WARNING: timeout: error with remotive\nSaved 3 new jobs\n",
        ],
        [
            ["timeout: error with arbeitnow"],
            ["remotive1", "remotive2", "remotive3"],
            "WARNING: timeout: error with arbeitnow\nSaved 3 new jobs\n",
        ],
        [
            [],
            [
                "arbeitnow1",
                "arbeitnow2",
                "arbeitnow3",
                "remotive1",
                "remotive2",
                "remotive3",
            ],
            "Saved 6 new jobs\n",
        ],
    ],
)
def test_fetch_command_prints_errors_and_saved_jobs_count(
    monkeypatch, capsys, errors, jobs, expected
):
    fetch_all_jobs = Mock()
    fetch_all_jobs.return_value = (errors, jobs)
    save_jobs = Mock()
    save_jobs.return_value = len(jobs)
    monkeypatch.setattr("main.fetch_all_jobs", fetch_all_jobs)
    monkeypatch.setattr("main.save_jobs", save_jobs)
    args = argparse.Namespace(keyword="python")

    fetch_command(args)
    captured = capsys.readouterr()

    fetch_all_jobs.assert_called_once_with("python")
    save_jobs.assert_called_once_with(jobs)
    assert captured.out == expected


def test_fetch_command_exits_when_all_sources_fail(monkeypatch):
    fetch_all_jobs = Mock()
    fetch_all_jobs.return_value = (
        ["timeout: Error with arbeitnow jobs", "timeout: Error with remotive jobs"],
        [],
    )
    monkeypatch.setattr("main.fetch_all_jobs", fetch_all_jobs)
    args = argparse.Namespace(keyword="python")
    with pytest.raises(SystemExit):
        fetch_command(args)


@pytest.mark.parametrize(
    "error",
    [sqlite3.Error, KeyError],
)
def test_fetch_command_exits_when_save_fails(error, monkeypatch):
    fetch_all_jobs = Mock()
    fetch_all_jobs.return_value = ([], ["job1", "job2", "job3"])
    save_jobs = Mock()
    save_jobs.side_effect = error
    monkeypatch.setattr("main.fetch_all_jobs", fetch_all_jobs)
    monkeypatch.setattr("main.save_jobs", save_jobs)
    args = argparse.Namespace(keyword=None)
    with pytest.raises(SystemExit):
        fetch_command(args)


@pytest.mark.parametrize(
    "new, expected",
    [(True, ["new"]), (False, ["old"])],
)
def test_list_command_prints_jobs(new, expected, monkeypatch, capsys):
    mock_list_new_jobs = Mock()
    mock_list_jobs = Mock()
    mock_show_jobs = Mock()
    mock_list_jobs.return_value = ["old"]
    mock_show_jobs.return_value = 1
    mock_list_new_jobs.return_value = ["new"]
    monkeypatch.setattr("main.list_new_jobs", mock_list_new_jobs)
    monkeypatch.setattr("main.show_jobs", mock_show_jobs)
    monkeypatch.setattr("main.list_jobs", mock_list_jobs)
    args = argparse.Namespace(new=new, keyword="python")

    list_command(args)
    captured = capsys.readouterr()

    mock_show_jobs.assert_called_once_with(expected, "python")
    assert captured.out == "Found 1 jobs\n"


def test_stats_command_prints_stats(monkeypatch, capsys):
    mock_top_five_companies = Mock()
    mock_jobs_per_remote = Mock()
    mock_count_jobs = Mock()
    mock_jobs_per_source = Mock()
    mock_top_five_companies.return_value = [
        {"company": "Kamileg", "quantity": 3},
        {"company": "Angjel", "quantity": 2},
    ]
    mock_jobs_per_remote.return_value = [
        {"remote": 0, "quantity": 2},
        {"remote": 1, "quantity": 4},
    ]
    mock_count_jobs.return_value = 6
    mock_jobs_per_source.return_value = [
        {"source": "arbeitnow", "quantity": 2},
        {"source": "remotive", "quantity": 4},
    ]
    monkeypatch.setattr("main.top_five_companies", mock_top_five_companies)
    monkeypatch.setattr("main.jobs_per_remote", mock_jobs_per_remote)
    monkeypatch.setattr("main.count_jobs", mock_count_jobs)
    monkeypatch.setattr("main.jobs_per_source", mock_jobs_per_source)
    stats_command(None)
    captured = capsys.readouterr()

    assert captured.out == (
        "There are 6 jobs\n"
        "Company Kamileg | Quantity 3\n"
        "Company Angjel | Quantity 2\n"
        "On site | Quantity 2\n"
        "Remote | Quantity 4\n"
        "Source arbeitnow | Quantity 2\n"
        "Source remotive | Quantity 4\n"
    )
