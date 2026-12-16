# Phase 1: Data Loading Report
**Project:** Pharma Pipeline Intelligence (Diabetes & Obesity)
**Date:** 2026-02-09
**Status:** COMPLETE

---

## Executive Summary

| Metric | Value |
|--------|------|
| **Trials loaded** | 32,811 |
| **Drugs in master** | 31 |
| **Drug-trial links** | 6,184 |
| **FDA Approval Records** | 1,219 |
| **Indications (seed)** | 13 |
| **Tables created** | 13 |
| **Indexes created** | 15 |

---

## 1. Azure SQL Database

- **Server:** Azure SQL Database (server name omitted)
- **Database:** pharma_pipeline_db
- **Tier:** General Purpose, Serverless Gen5, 1 vCore
- **Auto-Pause:** 60 minutes of inactivity
- **Region:** West Europe
- **13 tables**, 15 indexes, 3 junction tables

---

## 2. ClinicalTrials.gov Ingest

### Trials per Condition (before deduplication)
| Condition | Trials |
|-----------|--------|
| Diabetes Mellitus, Type 2 | 11,373 |
| Obesity | 14,043 |
| Overweight | 13,235 |
| Metabolic Syndrome | 5,711 |
| Diabetes Mellitus, Type 1 | 4,436 |
| NASH (Steatohepatitis) | 1,736 |
| NAFLD | 1,657 |
| **Total (deduplicated)** | **32,811** |

### Breakdown by Status
| Status | Count |
|--------|-------|
| completed | 20,584 |
| unknown | 4,138 |
| recruiting | 3,150 |
| terminated | 1,508 |
| active_not_recruiting | 1,145 |
| not_yet_recruiting | 1,136 |
| withdrawn | 774 |
| enrolling_by_invitation | 284 |
| suspended | 92 |

### Breakdown by Phase
| Phase | Count |
|-------|-------|
| n/a (observational etc.) | 21,907 |
| Phase 2 | 2,570 |
| Phase 4 | 2,445 |
| Phase 3 | 2,434 |
| Phase 1 | 2,144 |
| Phase 1/2 | 608 |
| Phase 2/3 | 398 |
| Early Phase 1 | 305 |

### Breakdown by Study Type
| Type | Count |
|------|-------|
| Interventional | 26,074 |
| Observational | 6,702 |
| Expanded Access | 35 |

### Top 10 Sponsors
| # | Sponsor | Trials |
|---|---------|--------|
| 1 | Novo Nordisk A/S | 920 |
| 2 | AstraZeneca | 411 |
| 3 | Eli Lilly and Company | 384 |
| 4 | Sanofi | 297 |
| 5 | NIDDK (NIH) | 234 |
| 6 | Merck Sharp & Dohme | 223 |
| 7 | University of Colorado | 216 |
| 8 | Mayo Clinic | 189 |
| 9 | Massachusetts General Hospital | 186 |
| 10 | Cairo University | 180 |

### Time Range
- **Oldest trial:** 1957-01-01
- **Newest trial:** 2030-04-15 (planned)
- **Last update:** 2026-02-06

### Quality Indicators
- **Stale Trials** (>12 months without an update + completion date passed): **1,125**
- **Trials with results:** **4,555** (13.9%)

---

## 3. ChEMBL Drug Entity Master

### 31 Drugs Loaded

| MoA Class | Drugs | ChEMBL Match |
|------------|-------|--------------|
| GLP-1 Receptor Agonist | semaglutide, liraglutide, dulaglutide, exenatide | 2/4 |
| GIP/GLP-1 Dual Agonist | tirzepatide | 1/1 |
| SGLT2 Inhibitor | empagliflozin, dapagliflozin, canagliflozin, ertugliflozin | 4/4 |
| SGLT1/SGLT2 Inhibitor | sotagliflozin | 1/1 |
| DPP-4 Inhibitor | sitagliptin, linagliptin, saxagliptin, alogliptin, vildagliptin | 3/5 |
| Biguanide | metformin | 1/1 |
| TZD (PPAR-gamma) | pioglitazone, rosiglitazone | 2/2 |
| Insulin (various) | glargine, lispro, aspart, degludec, icodec | 5/5 |
| Oral GLP-1 (Pipeline) | orforglipron, danuglipron | 2/2 |
| Triple/Dual Agonist (Pipeline) | retatrutide, survodutide, cagrilintide, pemvidutide | 4/4 |
| NASH | resmetirom, obeticholic acid | 1/2 |

**Not found in ChEMBL (added manually):** semaglutide, exenatide, sitagliptin, linagliptin, obeticholic acid
-> The API search did not return an exact match. These drugs were inserted manually using known data.

### Drug-Trial Links: 6,184

| # | Drug | Linked Trials |
|---|------|-------------------|
| 1 | metformin | 1,292 |
| 2 | semaglutide | 479 |
| 3 | insulin glargine | 477 |
| 4 | sitagliptin | 417 |
| 5 | insulin aspart | 408 |
| 6 | liraglutide | 396 |
| 7 | pioglitazone | 371 |
| 8 | dapagliflozin | 321 |
| 9 | empagliflozin | 257 |
| 10 | exenatide | 233 |

**All 31 drugs** have at least one trial link.

---

## 4. openFDA Approval Records

**1,219 FDA Approval Records** for 21 approved drugs.

### Drugs with FDA Approvals (21)
alogliptin, canagliflozin, dapagliflozin, dulaglutide, empagliflozin, ertugliflozin, exenatide, insulin aspart, insulin degludec, insulin glargine, insulin lispro, linagliptin, liraglutide, metformin, pioglitazone, resmetirom, saxagliptin, semaglutide, sitagliptin, sotagliflozin, tirzepatide

### Drugs without FDA Data (10, expected)
| Drug | Reason |
|------|-------|
| cagrilintide | Pipeline (Phase 3) |
| danuglipron | Pipeline (Phase 3) |
| insulin icodec | Not yet FDA-approved |
| obeticholic acid | Withdrawn/rejected |
| orforglipron | Pipeline (Phase 3) |
| pemvidutide | Pipeline (Phase 2) |
| retatrutide | Pipeline (Phase 3) |
| rosiglitazone | Older API data missing |
| survodutide | Pipeline (Phase 3) |
| vildagliptin | Not approved in the USA |

---

## 5. Database Overview

| Table | Rows | Status |
|---------|------|--------|
| trials | 32,811 | Loaded |
| drugs | 31 | Loaded |
| drug_trials | 6,184 | Loaded |
| indications | 13 | Seeded |
| approvals | 1,219 | Loaded |
| companies | 0 | Pending (Phase 2) |
| drug_indications | 0 | Pending (Phase 2) |
| trial_indications | 0 | Pending (Phase 2) |
| patents | 0 | Pending (Phase 2, Orange Book) |
| market_data | 0 | Pending (Phase 5) |
| predictions | 0 | Pending (Phase 3) |
| nlp_signals | 0 | Pending (Phase 4) |
| alerts | 0 | Pending (Phase 6) |

---

## 6. Next Steps (Phase 2 Preparation)

1. **Company Resolution:** Normalize sponsor names from trials -> companies table
2. **Trial-Indications Linking:** `raw_conditions` from trials -> `trial_indications` junction
3. **Drug-Indications Linking:** Based on approval data + trial data
4. **Orange Book Parsing:** Patent/exclusivity data for approved drugs
5. **UMLS Crosswalks:** As soon as the API key is available -> add RxNorm CUI, MeSH, MedDRA
6. **Stale Trial Dashboard:** 1,125 stale trials identified -> Phase 2 visualization

---

## Files

| File | Description |
|-------|-------------|
| `deploy_schema.py` | Schema deployment script |
| `ingest_clinicaltrials.py` | ClinicalTrials.gov full ingest |
| `ingest_chembl_drugs.py` | ChEMBL drug master + trial linking |
| `ingest_openfda_approvals.py` | openFDA approval data |
| `schema_stats.sql` | SQL queries for DB statistics |
| `phase1_loading_report.md` | This report |

---

*Generated: 2026-02-09 | Phase 1: Data Model & Entity Resolution*
