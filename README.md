# jobradar

A command-line tool that fetches job offers from several job-board APIs ([Arbeitnow](https://www.arbeitnow.com/) and [Remotive](https://remotive.com/)), normalizes them to one common format, stores them in a local SQLite database and lets you search them and see what's new since the last run.

## Features

- **fetch**: download the current job offers from all sources and save them to the database (duplicates are skipped per source). If one source is down, the offers from the others are still saved and a `WARNING` line tells you which source failed and why; `fetch` stops with an error only when every source fails
- **list**: show the saved offers
  - `--keyword`: filter by a word in the job title (case-insensitive)
  - `--new`: show only the offers added by the latest `fetch`
- **stats**: total number of offers, the top 5 companies, remote vs on-site split, and offers per source

## Requirements

- Python 3.12+
- No API key needed

## Installation

```bash
git clone https://github.com/Kali2114/jobradar.git
cd jobradar
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python main.py fetch                        # fetch and save new offers
python main.py list                         # list all saved offers
python main.py list --keyword python        # only offers with "python" in the title
python main.py list --new                   # only offers from the latest fetch
python main.py list --new --keyword manager # options can be combined
python main.py stats                        # summary statistics
python main.py -h                           # help
```

Example output of `fetch` when one source is down:

```
WARNING: HTTPSConnectionPool(host='remotive.com', port=443): Read timed out. (read timeout=5): Error with remotive jobs
Saved 12 new jobs
```

Example output of `stats`:

```
There are 348 jobs
Company wppmedia | Quantity 22
Company Nebius | Quantity 7
Company Alan | Quantity 6
Company coni+partner AG | Quantity 6
Company Auto1Group | Quantity 4
On site | Quantity 313
Remote | Quantity 35
Source arbeitnow | Quantity 334
Source remotive | Quantity 14
```

The database is created automatically as `jobs.db` in the project folder.

## How sources work

Every job board returns offers in its own shape (`company_name` vs `company`, a numeric `id` vs a text `slug`, an explicit `remote` flag or none at all). Each source has two small functions in `api.py`:

- a **fetch** function that downloads the raw list of offers,
- a **normalize** function that turns one raw offer into the common format:

| field | type | Arbeitnow | Remotive |
|---|---|---|---|
| `external_id` | str | `slug` | `id` (converted to text) |
| `title` | str | `title` | `title` |
| `company` | str | `company_name` | `company_name` |
| `location` | str | `location` | `candidate_required_location` |
| `remote` | bool | `remote` | always `True` |
| `url` | str | `url` | `url` |
| `source` | str | `"arbeitnow"` | `"remotive"` |

`fetch_all_jobs()` collects offers from every source and returns a pair `(errors, jobs)`: a list of messages for the sources that failed, and the normalized offers from the ones that worked. A failing source (network error, bad HTTP status, unexpected response shape) does not stop the others, and the rest of the app only ever sees the common format. The database treats the pair `(external_id, source)` as unique, so two boards can use the same id without clashing.

Adding a new job board means adding one fetch function, one normalizer and one more source in `fetch_all_jobs()`.

> If you have a `jobs.db` from an older version, delete it before the first `fetch`: the table schema changed (`slug` became `external_id`, and a `source` column was added).

## Development

Install the development tools (pytest, black, ruff, pre-commit) and enable the git hook:

```bash
pip install -r requirements-dev.txt
pre-commit install
```

Run the tests:

```bash
pytest
```

The test suite (51 tests) never touches the network or your real database: the API is replaced with mocks and every database test runs on a temporary SQLite file.

On every commit, pre-commit runs **black** (formatting) and **ruff** (linting, import sorting). To check the whole project by hand:

```bash
pre-commit run --all-files
```

## Project structure

| File | Responsibility |
|---|---|
| `api.py` | fetching offers from each job board and normalizing them to a common format |
| `db.py` | SQLite schema, saving and querying offers |
| `main.py` | CLI (argparse), output and error handling |
| `tests/` | pytest tests for all three modules, shared fixtures in `conftest.py` |

## Built with

- [requests](https://requests.readthedocs.io/): HTTP requests
- `sqlite3`: built-in database
- `argparse`: built-in command-line parsing
- [pytest](https://docs.pytest.org/): tests, with `unittest.mock` for mocking
- [black](https://black.readthedocs.io/) and [ruff](https://docs.astral.sh/ruff/): formatting and linting, run by [pre-commit](https://pre-commit.com/)

## Roadmap

- tests for argument parsing in `main()`
- `stats --limit N`
- fetching more pages from the API
- more job boards (RemoteOK, Himalayas, Jobicy)
- REST API with FastAPI
