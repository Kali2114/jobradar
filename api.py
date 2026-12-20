import requests

ARBEITNOW_URL = "https://www.arbeitnow.com/api/job-board-api"


def fetch_arbeitnow_jobs():
    response = requests.get(ARBEITNOW_URL, timeout=5)
    response.raise_for_status()
    jobs = response.json()["data"]
    return jobs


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
    return [normalize_arbeitnow_job(job) for job in fetch_arbeitnow_jobs()]
