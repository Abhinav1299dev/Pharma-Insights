# Pharma Insights – Healthcare Analytics Platform

[![CI](https://github.com/Abhinav1299dev/Pharma-Insights/actions/workflows/ci.yml/badge.svg)](https://github.com/Abhinav1299dev/Pharma-Insights/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-warehouse-4169E1?logo=postgresql&logoColor=white)
![Parquet](https://img.shields.io/badge/Apache%20Parquet-storage-50ABF1?logo=apache&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-FF4B4B?logo=streamlit&logoColor=white)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**An open-source healthcare analytics and clinical intelligence platform built natively on Linux, shifting heavy data architectures from legacy cloud pipelines to local PostgreSQL engines and high-performance Parquet storage layers.**

Track focused clinical vectors across targeted therapeutic classes, compute operational KPIs, and explore healthcare business intelligence metrics through an interactive web-based dashboard application.

---

## Why This Exists

Commercial pharmaceutical intelligence engines often cost thousands of dollars per year and deliver rigid, static reporting. This project demonstrates that high-performance clinical business intelligence can be built locally using open-source Python tooling, a relational warehouse, and a modern dashboard layer.

**What it delivers:**
- Trial status, sponsor activity, enrollment and phase-progression views for diabetes and obesity programs, built from ClinicalTrials.gov records.
- Dynamic data orchestration pipelines that convert raw records into local Parquet-backed analytics assets.
- Live operational KPI monitoring directly from a local PostgreSQL database layer.
- A browser-based dashboard for exploring competitive, safety, pricing, and patent-related signals.

---

## The Core Performance Matrix

| Component Layer | Technology Stack | Project Scope / Architecture |
|-----------------|------------------|------------------------------|
| **Data Ingestion** | Python | Context-isolated API ingestion and ETL modules |
| **Local Cache** | Apache Parquet | Snappy-compressed, columnar storage for efficient local analysis |
| **Warehouse** | PostgreSQL | Relational data repository with custom schema design and indexing |
| **Visual UI** | Streamlit | Interactive dashboard with Plotly-based analytics views |

---

## Interactive Dashboard Views

The modular web application serves localized analytics interfaces directly in your browser:

| Dashboard View | Functional Purpose & KPI Outputs |
|----------------|----------------------------------|
| **Pipeline Overview** | Monitors trial distributions across active, stalled, and completed programs |
| **Competitive Landscape** | Highlights overlapping therapeutic areas, sponsors, and market intensity |
| **Trial Analytics** | Displays enrollment trends, maturity signals, and trial progression patterns |
| **Drug Deep Dive** | Provides detailed drug-level views across trials, safety, and market context |
| **Market Intelligence** | Combines pricing and utilization signals across key healthcare markets |
| **Safety Profile** | Surfaces adverse event patterns and safety-related signal trends |
| **Patent & LOE** | Tracks exclusivity windows, patent status, and loss-of-exclusivity timing |
| **ML Predictions** | Shows model-based probability estimates for clinical development transitions |
| **How It Works** | Documents the system architecture, workflow, and methodology |

---

## Data Engineering Architecture

The platform processes healthcare data through a modular, high-responsiveness pipeline flow designed for local execution.

### Pipeline Phases

```text
0. Schema          deploy_schema.py           → local PostgreSQL tables
1. Ingestion       1_ingestion/               → seed trial data, ChEMBL, openFDA
2. Enrichment      2_enrichment/              → RxNorm/UMLS, ClinicalTrials.gov v2 trial design
3. Linking         3_linking/                 → Company resolution and drug-indication mapping
4. Patent & LOE    4_patent_loe/              → Orange Book, Purple Book, and exclusivity logic
5. Safety          5_safety/                  → openFDA FAERS adverse event ingestion
6. Pricing         6_pricing/                 → CMS Medicare Part D and NHS OpenPrescribing
7. ML              pharma-pipeline-ml/        → feature engineering and model training
8. Dashboard       pharma-pipeline-dashboard/ → Streamlit analytics application
```

### Database Migration Status

The project is moving from SQL Server to a local PostgreSQL warehouse, and the migration is not complete yet:

| Uses PostgreSQL (`db_config.get_db_engine`) | Still uses SQL Server (pyodbc + T-SQL) |
|---------------------------------------------|----------------------------------------|
| `deploy_schema.py`, `1_ingestion/`, the Streamlit dashboard | `2_enrichment/`, `3_linking/`, `4_patent_loe/`, `5_safety/`, `6_pricing/`, `coverage_quickwins.py`, `pharma-pipeline-ml/` |

The SQL Server scripts read their ODBC connection string from the `AZURE_SQL_CONN_STR` environment variable (see [.env.example](.env.example)).

The dashboard's Patent & LOE, Safety, Market Intelligence and ML Predictions pages read tables (`loe_summary`, `ob_patents`, `adverse_events`, `spending_us`, `prescriptions_uk`, `ml_predictions`, ...) that only the SQL Server scripts create, so on a PostgreSQL-only setup those pages have no data until the scripts are ported.

### Local Execution Flow

#### 1. Database Initialization
Ensure your local PostgreSQL service is running and that the target database exists.

If you prefer Docker, start a local Postgres container instead:

```bash
docker run -d --name pharma_insights_postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=pharma_insights_db -p 5432:5432 postgres:15
```

Or, with a native PostgreSQL install, start the service and create the database:

```bash
sudo systemctl start postgresql
sudo -u postgres psql -c "CREATE DATABASE pharma_insights_db;"
```

Export local Postgres credentials before running the schema deployment:

```bash
export DB_USER=postgres
export DB_PASSWORD=postgres
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=pharma_insights_db
```

#### 2. Environment Activation & Schema Deployment
Activate your Python environment and build the relational tables in PostgreSQL:

```bash
source .venv/bin/activate
python deploy_schema.py
```

#### 3. Pipeline Extraction Execution
Seed the warehouse and the Parquet cache (`data_lake/clinical_trials_raw.parquet`). This script generates 150 synthetic, reproducible trial records (fixed random seed) rather than calling the ClinicalTrials.gov API:

```bash
python 1_ingestion/ingest_clinicaltrials.py
```

#### 4. Launch the Analytics Dashboard
Start the Streamlit application to explore the data interactively:

```bash
streamlit run pharma-pipeline-dashboard/app.py
```

---

## Project Structure

```text
Pharma-Insights/
├── 1_ingestion/                  # Phase 1: data ingestion pipelines
├── 2_enrichment/                 # Phase 2: enrichment and feature preparation
├── 3_linking/                    # Phase 3: entity resolution and linking
├── 4_patent_loe/                 # Phase 4: patent and exclusivity workflows
├── 5_safety/                     # Phase 5: safety event ingestion
├── 6_pricing/                    # Phase 6: pricing and market signals
├── pharma-pipeline-ml/           # Phase 7: feature engineering and ML training
├── pharma-pipeline-dashboard/    # Phase 8: Streamlit dashboard application
├── data_lake/                    # Parquet cache written by the seed script
├── reports/                      # Generated analyses and status documentation
├── tests/                        # Offline pytest suite (no database or API keys needed)
├── deploy_schema.py              # Creates the local PostgreSQL schema
├── db_config.py                  # Central database connection settings
├── requirements-dev.txt          # Test and lint dependencies
└── schema_stats.sql              # Database overview queries
```

---

## Local Setup

### Prerequisites

- Python 3.11+
- PostgreSQL installed and running locally
- A virtual environment for the project

### Installation

```bash
git clone https://github.com/Abhinav1299dev/Pharma-Insights.git
cd Pharma-Insights
python -m venv .venv
source .venv/bin/activate
pip install -r pharma-pipeline-dashboard/requirements.txt
pip install requests pyarrow   # used by the ingestion scripts
```

The SQL Server based scripts additionally need `pyodbc` and an ODBC driver; the ML scripts have their own [requirements file](pharma-pipeline-ml/requirements.txt).

### Configuration

[db_config.py](db_config.py) reads the PostgreSQL connection from the `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` and `DB_NAME` environment variables and falls back to the local defaults shown in [.env.example](.env.example). The variables are read from the shell environment; export them before running the scripts.

### Run the Pipeline

```bash
python deploy_schema.py
python 1_ingestion/ingest_clinicaltrials.py
```

---

## Tests

The test suite runs offline: it needs no database and no API keys. HTTP calls are replaced with fakes, and the schema and seed-data tests use a temporary SQLite database.

```bash
pip install -r requirements-dev.txt
pytest
```

The tests cover date parsing for FDA and Orange Book sources, ChEMBL and openFDA lookups, biologic exclusivity dates, sponsor-name normalisation and resolution, condition-to-indication matching, CMS and NHS pricing parsing, FAERS quarterly aggregation and retry handling, ClinicalTrials.gov design-field extraction, and the warehouse schema. GitHub Actions runs `ruff check .` and `pytest` on pushes to `main` and on pull requests.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Database | Local PostgreSQL |
| Data Engineering | Python, pandas, SQLAlchemy, psycopg2, pyodbc |
| Storage | Apache Parquet |
| Dashboard | Streamlit, Plotly |
| ML | scikit-learn, XGBoost, MLflow |
| Testing | pytest, ruff, GitHub Actions |

---

## License

Released under the MIT License; see [LICENSE](LICENSE). Intended for research, portfolio, and educational use.

---

Built with PostgreSQL, Parquet, Streamlit, and Python for local-first healthcare analytics.
