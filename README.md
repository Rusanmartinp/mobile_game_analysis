# Mobile Game Analytics

A modular portfolio project using the **Cookie Cats** mobile-game A/B testing dataset. It implements CSV ingestion, data validation, PostgreSQL storage, product KPIs, statistical testing, and an interactive Streamlit dashboard.

## Business questions

- How many game rounds do players complete?
- What are Day 1 and Day 7 retention rates?
- Does moving the first in-game gate from level 30 to level 40 change retention?
- Is the difference statistically significant and what is its effect size?

## Key results

Excluding one extreme outlier (49,854 rounds), 90,188 players:

| Metric | gate_30 | gate_40 | p-value |
|---|---|---|---|
| Day 1 retention | 44.82% | 44.23% | 0.074 |
| Day 7 retention | 19.02% | 18.20% | 0.0016 |

**Recommendation:** keep the gate at level 30.

**Limitations:** the group split (44,699 vs 45,489) fails a 50/50 sample ratio check (p = 0.0085), so the assignment process should be verified. The data has no revenue or cohort dates.

## Dataset

Each row represents one player. Expected columns:

| Column | Meaning |
|---|---|
| `userid` | Unique player ID |
| `version` | `gate_30` (control) or `gate_40` (treatment) |
| `sum_gamerounds` | Number of rounds played in the first 14 days |
| `retention_1` | Returned on Day 1 |
| `retention_7` | Returned on Day 7 |

Download Cookie Cats from [Kaggle](https://www.kaggle.com/datasets/mursideyarkin/mobile-games-ab-testing-cookie-cats) and save the CSV as `data/raw/cookie_cats.csv`. The dataset is intentionally excluded from Git; verify its license and attribution before redistribution.

## Stack

Python 3.12, PostgreSQL, pandas, NumPy, SciPy, statsmodels, SQLAlchemy, psycopg, Streamlit, Plotly, pytest, Ruff.

## Project structure

```text
mobile-game-analytics/
├── data/raw/                  # Local source CSV, excluded from Git
├── data/processed/            # Local outputs, excluded from Git
├── sql/                       # Reference SQL schema and KPI queries
├── src/mobile_game_analytics/
│   ├── analytics/             # KPIs, SQL queries, A/B test statistics
│   ├── dashboard/             # Streamlit dashboard
│   ├── ingestion/             # CSV loading and validation
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   └── cli.py
├── tests/
├── .env.example
└── pyproject.toml
```

## Setup on Ubuntu

Prerequisites: Python 3.12, PostgreSQL, Git. No Docker is required.

```bash
git clone https://github.com/YOUR_USERNAME/mobile-game-analytics.git
cd mobile-game-analytics

python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e ".[dev]"
cp .env.example .env
```

Create a dedicated PostgreSQL role and database:

```bash
sudo -u postgres psql
```

```sql
CREATE USER game_analytics WITH PASSWORD 'replace_with_a_secure_password';
CREATE DATABASE mobile_game_analytics OWNER game_analytics;
\q
```

Edit `.env` with your actual database credentials. Do not commit `.env`.

Download the dataset into `data/raw/cookie_cats.csv`, then run:

```bash
python -m mobile_game_analytics.cli init-db
python -m mobile_game_analytics.cli ingest --file data/raw/cookie_cats.csv
python -m mobile_game_analytics.cli report
python -m mobile_game_analytics.cli experiment --metric retention_7
```

Launch the dashboard:

```bash
streamlit run src/mobile_game_analytics/dashboard/app.py
```

Run tests and quality checks:

```bash
pytest
ruff check .
ruff format --check .
```

## Statistical methodology

The primary analysis compares independent player groups on a binary retention outcome using a two-sided two-proportion z-test. It reports control and treatment rates, absolute lift (percentage-point difference), relative lift, p-value, and a 95% confidence interval for treatment minus control.

The interpretation assumes randomized assignment and independent players. Statistical significance does not establish practical or commercial value. This dataset has no revenue, payer conversion, acquisition channel, or session-level event data, so monetization and lifetime value cannot be evaluated.

## Roadmap

- Event-level data model and monetization analytics

## License

MIT for this repository's code. Dataset rights remain with its original owner.
