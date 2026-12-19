# jobradar

A command-line tool that fetches job offers from the [Arbeitnow](https://www.arbeitnow.com/) job-board API, stores them in a local SQLite database and lets you search them and see what's new since the last run.

## Features

- **fetch**: download the current job offers and save them to the database (duplicates are skipped)
- **list**: show the saved offers
  - `--keyword`: filter by a word in the job title (case-insensitive)
  - `--new`: show only the offers added by the latest `fetch`
- **stats**: total number of offers, remote vs on-site split, and the top 5 companies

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

Example output of `stats`:

```
There are 300 jobs
Company caronsale | Quantity 18
Company Bjak | Quantity 9
Company mirakllabs | Quantity 8
Company coni+partner AG | Quantity 8
Company Nebius | Quantity 8
On site | Quantity 283
Remote | Quantity 17
```

The database is created automatically as `jobs.db` in the project folder.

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

The test suite (37 tests) never touches the network or your real database: the API is replaced with mocks and every database test runs on a temporary SQLite file.

On every commit, pre-commit runs **black** (formatting) and **ruff** (linting, import sorting). To check the whole project by hand:

```bash
pre-commit run --all-files
```

## Project structure

| File | Responsibility |
|---|---|
| `api.py` | fetching offers from the Arbeitnow API |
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
- more job boards, normalized to one common format
- REST API with FastAPI
