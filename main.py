import requests


API_URL = "https://www.arbeitnow.com/api/job-board-api"

response = requests.get(API_URL, timeout=5)

print(response.status_code)
print(response.json())