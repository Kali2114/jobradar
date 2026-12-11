import sqlite3
import sys

import requests

from db import init_db, save_jobs


API_URL = "https://www.arbeitnow.com/api/job-board-api"
KEYWORD = "manager"


init_db()


try:
    response = requests.get(API_URL, timeout=5)
    response.raise_for_status()
    jobs = response.json()["data"]
except (requests.exceptions.RequestException, KeyError) as e:
    sys.exit(f"Could not fetch jobs: {e}")

try:
    save_jobs(jobs)
except (sqlite3.Error, KeyError) as e:
    sys.exit(f"Could not save jobs: {e}")


counter = 0
lower_keyword = KEYWORD.lower()
for job in jobs:
    remote = "Remote" if job["remote"] else "On site"
    if lower_keyword in job["title"].lower():
        print(f"{job["title"]} | {job["company_name"]} | {job["location"]} | {remote}")
        counter += 1
print(f"Found {counter} jobs")