# Pharma Pipeline Intelligence — Status Report

**Date:** February 9, 2026
**Project:** Competitive Intelligence Dashboard — Diabetes & Obesity Drug Pipeline
**Status:** Phase 3 complete + Documentation page finished

---

## What Was Built

A complete data engineering and analytics project that loads clinical trial data from public APIs into an Azure SQL database, links it, and visualizes it as an interactive Streamlit dashboard.

**Focus:** 43 drugs in the diabetes & obesity area, 22 mechanism-of-action classes, 13 indications.

---

## Project Phases

### Phase 0 — API Validation
- Tested the ClinicalTrials.gov API v2 (endpoints, pagination, field availability)
- Result: The API returns structured JSON, 1,000 studies per page

### Phase 1 — Data Engineering
- Set up **Azure SQL Serverless** (West Europe, ~5 EUR/month)
- Created **7 normalized tables** (drugs, trials, companies, indications, drug_trials, trial_indications, approvals)
- Loaded **32,811 clinical trials** from ClinicalTrials.gov
- **43 drugs** with INN names, MoA classes, modalities
- **6,023 sponsors** classified into 4 types (academic, biotech, big_pharma, government)
- **Entity linking:** Drug-trial coverage optimized from 76.2% to **78.8%**
- **13 indications** normalized from free-text condition fields

### Phase 2 — Dashboard
Streamlit dashboard with 4 interactive pages:

| Page | Function |
|-------|----------|
| **Pipeline Overview** | 43 drugs as a filterable table, phase distribution chart |
| **Competitive Landscape** | MoA x Indication heatmap, trend lines, hot/cold zones |
| **Trial Analytics** | Status donuts, stacked area charts, top sponsors, termination rates |
| **Drug Deep Dive** | Single drug with indications, trial timeline, FDA approvals |

- 10+ Plotly chart types
- 4 interactive filters (MoA, Indication, Phase, Sponsor Type)
- CSV export per tab
- ~20 SQL queries, all cached (1h TTL)

### Phase 3 — External Data Sources Validated
3 APIs successfully validated against 5 test drugs:

| Source | Data | Status |
|--------|-------|--------|
| **NHS OpenPrescribing** | UK prescriptions, monthly since Dec 2020 | 5/5 drugs validated |
| **FDA FAERS (openFDA)** | Adverse event reports, trends | 5/5 drugs validated |
| **CMS Medicare Part D** | US drug spending 2019-2023 | 5/5 drugs validated |

All APIs are free of charge and can be used without authentication.

### Documentation Page — "How It Works"
- Dedicated Streamlit page with a **teal/emerald color scheme** (visually distinct from the blue dashboard)
- 5 sections: Architecture Overview, Data Engineering, Dashboard & Visualization, External Data Sources, Key Design Decisions
- Per section: What It Does, How It Works, Domain Intelligence, Key Metrics, Challenges Solved, PoC vs. Production, Numbers at a Glance
- Linked in the navigation on all pages

---

## Tech Stack

| Component | Technology |
|------------|-------------|
| Database | Azure SQL Serverless (Gen5, 1 vCore) |
| Backend | Python 3.12, pyodbc, pandas, requests |
| Frontend | Streamlit, Plotly |
| APIs | ClinicalTrials.gov v2, openFDA, NHS OpenPrescribing, CMS Medicare |
| Hosting | Streamlit Community Cloud (planned) |

---

## Project Structure

```
pharma_pipeline/
  deploy_schema.py              # Create DB schema
  ingest_clinicaltrials.py      # ClinicalTrials.gov ETL
  ingest_chembl_drugs.py        # Load ChEMBL drug master
  ingest_additional_drug_classes.py # Load missing drugs in a supplementary run
  ingest_openfda_approvals.py   # Load FDA approvals
  phase1_*.py                   # Entity linking scripts
  coverage_quickwins.py         # Coverage optimization
  *.md                          # Reports (Loading, Completion, Coverage, Market/Safety)

  pharma-pipeline-dashboard/
    app.py                      # Main page with KPI overview
    pages/
      0_How_It_Works.py         # Architecture & methodology docs (teal theme)
      1_Pipeline_Overview.py    # Drug table
      2_Competitive_Landscape.py # Heatmap & trends
      3_Trial_Analytics.py      # Trial analysis
      4_Drug_Deep_Dive.py       # Single-drug view
    utils/
      db.py                     # DB connection
      queries.py                # ~20 SQL queries
      charts.py                 # 10+ Plotly charts
    requirements.txt
    Dockerfile
    README.md
```

---

## Costs

| Item | Cost |
|--------|--------|
| Azure SQL Serverless | ~5 EUR/month (auto-pause) |
| All APIs | 0 EUR (free) |
| Hosting (Streamlit Cloud) | 0 EUR |
| **Total Year 1** | **~60 EUR** |

Comparison with an enterprise solution: >50,000 EUR/year (Cortellis, GlobalData, dedicated infrastructure)

---

## Next Steps (optional)

- [ ] Load external API data into the database (NHS, FAERS, CMS tables)
- [ ] Deploy to Streamlit Community Cloud
- [ ] Initialize Git repository
- [ ] Update README.md for GitHub
- [ ] Add further indications/drugs
