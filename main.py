import requests


API_URL = "https://www.arbeitnow.com/api/job-board-api"

response = requests.get(API_URL, timeout=5)


jobs = response.json()["data"]

for job in jobs:
    remote = "Remote" if job["remote"] else "On site"
    print(f"{job["title"]} | {job["company_name"]} | {job["location"]} | {remote}")
print(f"Found {len(jobs)} jobs")