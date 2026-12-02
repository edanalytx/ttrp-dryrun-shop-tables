# TTRP Data Science & ML starter

This repo is your workspace for one backlog family. Every backlog in the family continues here, on its own branch.
Keep the repo **public**: TTRP reviews the exact commit you hand in.

## What is inside

| Path | What it is |
| --- | --- |
| `data/raw/` | Made-up data for a wholesale shop: 12 months of customers, orders and order lines, and the same orders as an event export. Do not change it. |
| `src/load.py` | A working example: reads the orders, checks the keys, stops with the file and row on bad input. An example, not a solution. |
| `tests/test_load.py` | Example tests with small hand-made files. Write yours the same way. |
| `Makefile` | `make setup`, `make doctor`, `make data`, `make test`. Add your own targets. |
| `.ttrp/`, `.github/workflows/ttrp.yml` | The TTRP check. It runs your tests on GitHub on every push. Do not change these. |
| `docs/reflections/` | One reflection per backlog. |

## Set up on your laptop (Windows first)

1. Install **Python 3.12** from python.org. Tick **"Add python.exe to PATH"** during install.
2. Install **Git** from git-scm.com. It includes **Git Bash**: use it for every command below.
3. Install **make** in Git Bash: `winget install ezwinports.make` (macOS and Linux already have it).
4. Clone your repo and open it:
   ```bash
   git clone https://github.com/<your-account>/<your-repo>.git
   cd <your-repo>
   ```
5. Run `make setup`, then `make doctor`. Fix every line marked **FIX**, then run `make doctor` again.
6. Run `make data`, then `make test`. Both should finish without errors.

**Laptop setup not working today?** Open the repo on GitHub → **Code** → **Codespaces** → **Create codespace**. Everything is installed for you. Fix your laptop later; the free Codespaces hours are limited.

## How you work on each backlog

1. Start a branch for the backlog (the board shows its name).
2. Build and test on your laptop: `make test` often.
3. Push. GitHub Actions runs the **TTRP check** on a clean machine. Wait for the **green tick** on your commit.
4. Hand in that commit on the board. TTRP checks the green run and the locked files first (free), then reviews your work against each point of the backlog.

The check prints a line like `TTRP-TESTS passed=12 failed=0`. A hand-in needs at least one passing test and no failing test.

## Rules
- Use only the made-up data in `data/raw/`.
- Never commit passwords, keys or tokens.
- AI tools are allowed. Use the card's **Copy AI context** button, ask for hints first, and make sure you can explain every line you hand in.

## Dataset

Run `make data` to build `data/processed/customer_month.parquet`, then `make test`.
