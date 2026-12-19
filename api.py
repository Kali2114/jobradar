import requests


API_URL = "https://www.arbeitnow.com/api/job-board-api"


def fetch_jobs():
    response = requests.get(API_URL, timeout=5)
    response.raise_for_status()
    jobs = response.json()["data"]
    return jobs

