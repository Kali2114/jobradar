import os

import requests
from dotenv import load_dotenv

load_dotenv(verbose=True)

api_key = os.getenv("API_KEY")
api_id = os.getenv("API_ID")

ARBEITNOW_URL = "https://www.arbeitnow.com/api/job-board-api"
REMOTIVE_URL = "https://remotive.com/api/remote-jobs"
ADZUNA_URL = f"https://api.adzuna.com/v1/api/jobs/pl/search/1?app_id={api_id}&app_key={api_key}&results_per_page=20"
JOBICY_URL = "https://jobicy.com/api/jobs?order=newest"
REMOTEOK_URL = "https://remoteok.com/api"


def _fetch_jobs(url, key):
    response = requests.get(url, timeout=5)
    response.raise_for_status()
    jobs = response.json()[key]
    return jobs


def fetch_remoteok_jobs():
    response = requests.get(REMOTEOK_URL, timeout=5)
    response.raise_for_status()
    jobs = response.json()[1:]
    return jobs


def fetch_arbeitnow_jobs():
    return _fetch_jobs(ARBEITNOW_URL, "data")


def fetch_remotive_jobs():
    return _fetch_jobs(REMOTIVE_URL, "jobs")


def fetch_adzuna_jobs(keyword=None):
    if keyword is not None:
        search = f"&what={keyword}"
    else:
        search = ""
    return _fetch_jobs(f"{ADZUNA_URL}{search}", "results")


def fetch_jobicy_jobs():
    return _fetch_jobs(JOBICY_URL, "jobs")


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


def normalize_adzuna_job(raw_job):
    return {
        "external_id": raw_job["id"],
        "company": raw_job["company"]["display_name"],
        "title": raw_job["title"],
        "remote": False,
        "url": raw_job["redirect_url"],
        "location": raw_job["location"]["display_name"],
        "source": "adzuna",
    }


def normalize_jobicy_job(raw_job):
    return {
        "external_id": str(raw_job["id"]),
        "company": raw_job["companyName"],
        "title": raw_job["jobTitle"],
        "remote": True,
        "url": raw_job["url"],
        "location": raw_job["jobGeo"],
        "source": "jobicy",
    }


def normalize_remoteok_job(raw_job):
    return {
        "external_id": raw_job["id"],
        "company": raw_job["company"],
        "title": raw_job["position"],
        "remote": True,
        "url": raw_job["url"],
        "location": raw_job["location"],
        "source": "remoteok",
    }


def _safe_fetch_jobs(fetch, normalize, source):
    errors = []
    try:
        jobs = [normalize(job) for job in fetch()]
    except (requests.exceptions.RequestException, KeyError) as e:
        errors.append(f"{type(e).__name__}: Error with {source} jobs")
        jobs = []
    return errors, jobs


def fetch_all_jobs(keyword=None):
    arbeitnow_errors, arbeitnow_jobs = _safe_fetch_jobs(
        fetch_arbeitnow_jobs, normalize_arbeitnow_job, source="arbeitnow"
    )
    remotive_errors, remotive_jobs = _safe_fetch_jobs(
        fetch_remotive_jobs, normalize_remotive_job, source="remotive"
    )
    jobicy_errors, jobicy_jobs = _safe_fetch_jobs(
        fetch_jobicy_jobs, normalize_jobicy_job, source="jobicy"
    )

    def fetch_adzuna_with_keyword():
        return fetch_adzuna_jobs(keyword=keyword)

    adzuna_errors, adzuna_jobs = _safe_fetch_jobs(
        fetch_adzuna_with_keyword, normalize_adzuna_job, source="adzuna"
    )
    remoteok_errors, remoteok_jobs = _safe_fetch_jobs(
        fetch_remoteok_jobs, normalize_remoteok_job, source="remoteok"
    )

    return (
        [
            *arbeitnow_errors,
            *remotive_errors,
            *adzuna_errors,
            *jobicy_errors,
            *remoteok_errors,
        ],
        [*arbeitnow_jobs, *remotive_jobs, *adzuna_jobs, *jobicy_jobs, *remoteok_jobs],
    )
