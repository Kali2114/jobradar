import requests

ARBEITNOW_URL = "https://www.arbeitnow.com/api/job-board-api"
REMOTIVE_URL = "https://remotive.com/api/remote-jobs"


def _fetch_jobs(url, key):
    response = requests.get(url, timeout=5)
    response.raise_for_status()
    jobs = response.json()[key]
    return jobs


def fetch_arbeitnow_jobs():
    return _fetch_jobs(ARBEITNOW_URL, "data")


def fetch_remotive_jobs():
    return _fetch_jobs(REMOTIVE_URL, "jobs")


def normalize_arbeitnow_job(raw_job):
    return {
        "external_id": raw_job["slug"],
        "company": raw_job["company_name"],
        "title": raw_job["title"],
        "remote": raw_job["remote"],
        "url": raw_job["url"],
        "location": raw_job["location"],
        "source": "arbeitnow",
    }


def normalize_remotive_job(raw_job):
    return {
        "external_id": str(raw_job["id"]),
        "company": raw_job["company_name"],
        "title": raw_job["title"],
        "remote": True,
        "url": raw_job["url"],
        "location": raw_job["candidate_required_location"],
        "source": "remotive",
    }


def fetch_all_jobs():
    errors = []
    try:
        arbeitnow_jobs = [
            normalize_arbeitnow_job(job) for job in fetch_arbeitnow_jobs()
        ]
    except (requests.exceptions.RequestException, KeyError) as e:
        errors.append(f"{e}: Error with arbeitnow jobs")
        arbeitnow_jobs = []
    try:
        remotive_jobs = [normalize_remotive_job(job) for job in fetch_remotive_jobs()]
    except (requests.exceptions.RequestException, KeyError) as e:
        errors.append(f"{e}: Error with remotive jobs")
        remotive_jobs = []
    return (errors, [*arbeitnow_jobs, *remotive_jobs])
