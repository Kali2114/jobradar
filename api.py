import os

import requests
from dotenv import load_dotenv

load_dotenv(verbose=True)

api_key = os.getenv("API_KEY")
api_id = os.getenv("API_ID")

ARBEITNOW_URL = "https://www.arbeitnow.com/api/job-board-api"
REMOTIVE_URL = "https://remotive.com/api/remote-jobs"
ADZUNA_URL = f"https://api.adzuna.com/v1/api/jobs/pl/search/1?app_id={api_id}&app_key={api_key}&results_per_page=20"


def _fetch_jobs(url, key):
    response = requests.get(url, timeout=5)
    response.raise_for_status()
    jobs = response.json()[key]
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


def fetch_all_jobs(keyword=None):
    errors = []
    try:
        arbeitnow_jobs = [
            normalize_arbeitnow_job(job) for job in fetch_arbeitnow_jobs()
        ]
    except (requests.exceptions.RequestException, KeyError) as e:
        errors.append(f"{type(e).__name__}: Error with arbeitnow jobs")
        arbeitnow_jobs = []
    try:
        remotive_jobs = [normalize_remotive_job(job) for job in fetch_remotive_jobs()]
    except (requests.exceptions.RequestException, KeyError) as e:
        errors.append(f"{type(e).__name__}: Error with remotive jobs")
        remotive_jobs = []
    try:
        adzuna_jobs = [
            normalize_adzuna_job(job) for job in fetch_adzuna_jobs(keyword=keyword)
        ]
    except (requests.exceptions.RequestException, KeyError) as e:
        errors.append(f"{type(e).__name__}: Error with adzuna jobs")
        adzuna_jobs = []
    return (errors, [*arbeitnow_jobs, *remotive_jobs, *adzuna_jobs])
