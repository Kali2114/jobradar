import sqlite3
from argparse import ArgumentParser
import sys

import requests

from db import init_db, save_jobs, list_jobs
from api import fetch_jobs


KEYWORD = "manager"


def fetch_command():
    try:
        jobs = fetch_jobs()
    except (requests.exceptions.RequestException, KeyError) as e:
        sys.exit(f"Could not fetch jobs: {e}")
    try:
        quantity = save_jobs(jobs)
    except (sqlite3.Error, KeyError) as e:
        sys.exit(f"Could not save jobs: {e}")
    print(f"Saved {quantity} new jobs")


def list_command():
    counter = 0
    jobs = list_jobs()
    lower_keyword = KEYWORD.lower()
    for job in jobs:
        remote = "Remote" if job["remote"] else "On site"
        if lower_keyword in job["title"].lower():
            print(f"{job["title"]} | {job["company"]} | {job["location"]} | {remote}")
            counter += 1
    print(f"Found {counter} jobs")


def main():
    parser = ArgumentParser(prog="Job Radar")

    subparsers = parser.add_subparsers(help="Job Radar", dest="command", required=True)
    fetch_parser = subparsers.add_parser("fetch", help="Fetch jobs")
    jobs_list = subparsers.add_parser("list", help="List jobs")
    jobs_list.set_defaults(func=list_command)
    fetch_parser.set_defaults(func=fetch_command)
    args = parser.parse_args()
    init_db()
    args.func()


if __name__ == "__main__":
    main()