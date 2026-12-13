import pytest

from main import _check_remote, show_jobs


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
