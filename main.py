import requests


API_URL = "https://www.arbeitnow.com/api/job-board-api"
KEYWORD = "manager"

response = requests.get(API_URL, timeout=5)


jobs = response.json()["data"]
counter = 0
lower_keyword = KEYWORD.lower()
for job in jobs:
    remote = "Remote" if job["remote"] else "On site"
    if lower_keyword in job["title"].lower():
        print(f"{job["title"]} | {job["company_name"]} | {job["location"]} | {remote}")
        counter += 1
print(f"Found {counter} jobs")