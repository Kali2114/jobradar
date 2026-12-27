# jobradar

A command-line tool that fetches job offers from several job-board APIs ([Arbeitnow](https://www.arbeitnow.com/), [Remotive](https://remotive.com/), [Jobicy](https://jobicy.com/), [Remote OK](https://remoteok.com/), [Himalayas](https://himalayas.app/) and [Adzuna](https://www.adzuna.pl/), which has offers from Poland), normalizes them to one common format, stores them in a local SQLite database and lets you search them and see what's new since the last run.

## Features

- **fetch**: download the current job offers from all sources and save them to the database (duplicates are skipped per source). If one source is down, the offers from the others are still saved and a `WARNING` line tells you which source failed and the type of error (never the request URL, so API keys do not leak into the output); `fetch` stops with an error only when every source fails
  - `--keyword`: search Adzuna for this word (the other sources ignore it); Adzuna returns up to 20 offers per fetch
- **list**: show the saved offers
  - `--keyword`: filter by a word in the job title (case-insensitive)
  - `--new`: show only the offers added by the latest `fetch`
- **stats**: total number of offers, the top 5 companies, remote vs on-site split, and offers per source

## Requirements

- Python 3.12+
- A free [Adzuna API](https://developer.adzuna.com/) account (the other sources need no key)

## Installation

```bash
git clone https://github.com/Kali2114/jobradar.git
cd jobradar
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project folder with your Adzuna keys (it is in `.gitignore`, never commit it):

```
API_ID=your_adzuna_app_id
API_KEY=your_adzuna_app_key
```

## Usage

```bash
python main.py fetch                        # fetch and save new offers
python main.py fetch --keyword python       # Adzuna offers only for "python"
python main.py list                         # list all saved offers
python main.py list --keyword python        # only offers with "python" in the title
python main.py list --new                   # only offers from the latest fetch
python main.py list --new --keyword manager # options can be combined
python main.py stats                        # summary statistics
python main.py -h                           # help
```

Example output of `fetch` when one source is down:

```
WARNING: ReadTimeout: Error with remotive jobs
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

| field | type | Arbeitnow | Remotive | Adzuna | Jobicy | Remote OK | Himalayas |
|---|---|---|---|---|---|---|---|
| `external_id` | str | `slug` | `id` (converted to text) | `id` | `id` (converted to text) | `id` | `guid` (link to the offer) |
| `title` | str | `title` | `title` | `title` | `jobTitle` | `position` | `title` |
| `company` | str | `company_name` | `company_name` | `company.display_name` | `companyName` | `company` | `companyName` |
| `location` | str | `location` | `candidate_required_location` | `location.display_name` | `jobGeo` | `location` (can be empty) | `locationRestrictions` joined with `", "` (can be empty) |
| `remote` | bool | `remote` | always `True` | always `False` (Adzuna has no remote flag) | always `True` | always `True` | always `True` |
| `url` | str | `url` | `url` | `redirect_url` | `url` | `url` | `applicationLink` |
| `source` | str | `"arbeitnow"` | `"remotive"` | `"adzuna"` | `"jobicy"` | `"remoteok"` | `"himalayas"` |

`fetch_all_jobs()` collects offers from every source and returns a pair `(errors, jobs)`: a list of messages for the sources that failed, and the normalized offers from the ones that worked. A failing source (network error, bad HTTP status, unexpected response shape) does not stop the others, and the rest of the app only ever sees the common format. The database treats the pair `(external_id, source)` as unique, so two boards can use the same id without clashing.

The boards are listed in `fetch_all_jobs()` as a `sources` list of `(fetch, normalize, name)` tuples. A loop sends each one through the `_safe_fetch_jobs()` helper, which fetches, normalizes and catches errors for one board, and collects the results. Adding a new job board means writing one fetch function and one normalizer, and adding one entry to `sources`.

Jobicy listings are credited to [Jobicy](https://jobicy.com/): every offer keeps `source` `"jobicy"` and its original Jobicy URL, as their API terms ask. The same goes for Remote OK: offers keep `source` `"remoteok"` and link back to the offer page on Remote OK. Himalayas offers keep `source` `"himalayas"` and use the `applicationLink` the API provides, which leads to the offer page on [Himalayas](https://himalayas.app/), as their API terms ask. For now only the first page (20 newest offers) is fetched from Himalayas.

Remote OK is the one source that does not fit the shared fetch helper: its API returns a plain list instead of an object with a key, and the first element is a legal notice, not an offer. `fetch_remoteok_jobs()` has its own small fetch that drops that first element.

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

The test suite (137 tests) never touches the network or your real database: the API is replaced with mocks and every database test runs on a temporary SQLite file.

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
- [python-dotenv](https://pypi.org/project/python-dotenv/): loading API keys from `.env`
- `sqlite3`: built-in database
- `argparse`: built-in command-line parsing
- [pytest](https://docs.pytest.org/): tests, with `unittest.mock` for mocking
- [black](https://black.readthedocs.io/) and [ruff](https://docs.astral.sh/ruff/): formatting and linting, run by [pre-commit](https://pre-commit.com/)

## Roadmap

- tests for argument parsing in `main()`
- `stats --limit N`
- fetching more pages from the API (cursor pagination for Himalayas)
- more job boards (The Muse, We Work Remotely)
- detect remote offers from Adzuna (title/description)
- REST API with FastAPI
