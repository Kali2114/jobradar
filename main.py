import sqlite3
import sys
from argparse import ArgumentParser

from api import fetch_all_jobs
from db import (
    count_jobs,
    init_db,
    jobs_per_remote,
    jobs_per_source,
    list_jobs,
    list_new_jobs,
    save_jobs,
    top_five_companies,
)


def _check_remote(job):
    return "Remote" if job["remote"] else "On site"


def show_jobs(jobs, keyword=None):
    counter = 0
    if keyword is not None:
        lower_keyword = keyword.lower()
    for job in jobs:
        remote = _check_remote(job)
        if keyword is None or lower_keyword in job["title"].lower():
            print(f"{job['title']} | {job['company']} | {job['location']} | {remote}")
            counter += 1
    return counter


def fetch_command(args):
    errors, jobs = fetch_all_jobs(args.keyword)
    if not jobs and errors:
        format_error = " ".join(errors)
        sys.exit(f"WARNING: {format_error}")
    for error in errors:
        print(f"WARNING: {error}")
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


def stats_command(args):
    print(f"There are {count_jobs()} jobs")
    for row in top_five_companies():
        print(f"Company {row['company']} | Quantity {row['quantity']}")
    for row in jobs_per_remote():
        remote = _check_remote(row)
        print(f"{remote} | Quantity {row['quantity']}")
    for row in jobs_per_source():
        print(f"Source {row['source']} | Quantity {row['quantity']}")


def main():
    parser = ArgumentParser(prog="Job Radar")

    subparsers = parser.add_subparsers(help="Job Radar", dest="command", required=True)
    fetch_parser = subparsers.add_parser("fetch", help="Fetch jobs")
    list_parser = subparsers.add_parser("list", help="List jobs")
    stats_parser = subparsers.add_parser("stats", help="Show stats")
    list_parser.add_argument("--keyword", help="Job keyword")
    list_parser.add_argument("--new", help="Only new jobs", action="store_true")
    list_parser.set_defaults(func=list_command)
    fetch_parser.add_argument("--keyword", help="Search keyword for Adzuna")
    fetch_parser.set_defaults(func=fetch_command)
    stats_parser.set_defaults(func=stats_command)
    args = parser.parse_args()
    init_db()
    args.func(args)


if __name__ == "__main__":
    main()
