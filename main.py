import sqlite3
from argparse import ArgumentParser
import sys

import requests

from db import init_db, save_jobs, list_jobs, list_new_jobs
from api import fetch_jobs


def show_jobs(jobs, keyword=None):
    counter = 0
    if keyword is not None:
        lower_keyword = keyword.lower()
    for job in jobs:
        remote = "Remote" if job["remote"] else "On site"
        if keyword is None or lower_keyword in job["title"].lower():
            print(f"{job["title"]} | {job["company"]} | {job["location"]} | {remote}")
            counter += 1
    return counter


def fetch_command(args):
    try:
        jobs = fetch_jobs()
    except (requests.exceptions.RequestException, KeyError) as e:
        sys.exit(f"Could not fetch jobs: {e}")
    try:
        quantity = save_jobs(jobs)
    except (sqlite3.Error, KeyError) as e:
        sys.exit(f"Could not save jobs: {e}")
    print(f"Saved {quantity} new jobs")


def list_command(args):
    if args.new:
        jobs = list_new_jobs()
    else:
        jobs = list_jobs()
    count = show_jobs(jobs, args.keyword)
    print(f"Found {count} jobs")


def main():
    parser = ArgumentParser(prog="Job Radar")

    subparsers = parser.add_subparsers(help="Job Radar", dest="command", required=True)
    fetch_parser = subparsers.add_parser("fetch", help="Fetch jobs")
    jobs_list = subparsers.add_parser("list", help="List jobs")
    jobs_list.add_argument("--keyword", help="Job keyword")
    jobs_list.add_argument("--new", help="Only new jobs", action="store_true")
    jobs_list.set_defaults(func=list_command)
    fetch_parser.set_defaults(func=fetch_command)
    args = parser.parse_args()
    init_db()
    args.func(args)


if __name__ == "__main__":
    main()