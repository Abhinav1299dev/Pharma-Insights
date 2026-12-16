# Market & Safety Data Validation Report

**Date:** 2026-02-09
**Scope:** 3 data sources x 5 test drugs (Semaglutide, Metformin, Empagliflozin, Sitagliptin, Tirzepatide)

---

## Summary

| Source | Status | Available for X/5 Drugs | Data Quality | Blocker? |
|--------|--------|------------------------|---------------|----------|
| NHS OpenPrescribing | Passed | 5/5 | Good | None |
| FDA FAERS | Passed | 5/5 | Good (with caveats) | None |
| CMS Medicare Part D | Passed | 5/5 | Good | None |

**Overall assessment:** All 3 sources are accessible via API, free of charge, and deliver data for all 5 test drugs. Ready for full ingest.

---

## TEST 1: NHS OpenPrescribing

### 1a) BNF Code Mapping

| Drug | BNF Code | Approach | Formulations |
|------|----------|--------|-------------|
| Semaglutide | `0601023AW` | Direct INN search, OK | 10 (SC injections 0.25mg-2.4mg + tablets 3mg/7mg/14mg) |
| Metformin | `0601022B0` | Direct INN search, OK | 28+ (tablets, modified-release, oral solution) |
| Empagliflozin | `0601023AN` | Direct INN search, OK | 2 (10mg + 25mg tablets) |
| Sitagliptin | `0601023X0` | Direct INN search, OK | 5 (25mg/50mg/100mg tablets + oral solutions) |
| Tirzepatide | `0601023AZ` | Direct INN search, OK | 8 (injections 2.5mg-15mg) |

**Result:** INN search works for all 5 drugs. No brand-name mapping needed.
All under BNF Section `0601` (Drugs used in diabetes).

**Automatability:** High. The API endpoint `GET /bnf_code/?q={drug_name}&format=json` returns the chemical code (8 characters) as the aggregation level. For the full ingest, the chemical-code level is sufficient (`0601023AW` = all semaglutide formulations).

### 1b) Prescription Data

| Metric | Description |
|--------|-------------|
| `items` | Number of items prescribed (prescriptions) |
| `quantity` | Total quantity (units) |
| `actual_cost` | Actual cost (£) |
| `date` | Monthly date |
| `row_name` | Geographic unit (default: "england") |

**Period:** December 2020 – November 2025 (61 months, ~5 years)
**Granularity:** Monthly, national (England). Also available per practice/CCG.
**API:** `GET /spending/?code={BNF_CODE}&format=json` — no authentication required.

### Prescription Data per Drug (December 2020 vs. November 2025)

| Drug | Items Dec 2020 | Items Nov 2025 | Growth | Cost Nov 2025 |
|------|---------------|----------------|----------|----------------|
| Semaglutide | 37,858 | 122,276 | **+223%** | £10.8M/month |
| Metformin | 2,030,112 | 2,185,097 | +8% | £4.6M/month |
| Empagliflozin | 168,805 | 387,884 | **+130%** | £14.6M/month |
| Sitagliptin | 205,261 | 247,793 | +21% | £0.7M/month |
| Tirzepatide | n/a (from Feb 2023) | 264,345 | **Exponential** | £60.1M/month |

### 1c) Semaglutide Rx Trend (last 12 months)

| Month | Items | Actual Cost (£) |
|-------|-------|----------------|
| Dec 2024 | ~125,000 | ~£11.3M |
| Jan 2025 | ~119,000 | ~£10.7M |
| Feb 2025 | ~117,000 | ~£10.5M |
| Mar 2025 | ~124,000 | ~£11.1M |
| ... | ... | ... |
| Sep 2025 | 129,022 | £11.5M |
| Oct 2025 | 132,520 | £11.8M |
| Nov 2025 | 122,276 | £10.8M |

**Trend:** Stable to rising at around ~125K items/month with seasonal variation. +223% growth since Dec 2020.

### Notable Findings

- **Tirzepatide:** Data only from Feb 2023 onward (1 item!), then explosive growth to 264K items in Nov 2025. Oct 2025: £63.2M — the most expensive drug in the cohort.
- **Sitagliptin:** Costs fell drastically (£6.9M -> £0.7M) despite rising items — generics effect.
- **Metformin:** 2.2M items/month — by far the most prescribed, but the lowest cost per item.

### Recommendation for Full Ingest

**Ready.** The API is stable, well documented, and requires no auth.
- Ingest strategy: chemical-code level per drug, monthly, national
- Automation: BNF code via `GET /bnf_code/?q={inn}`, then `GET /spending/?code={bnf_code}`
- Create mapping table `drug_bnf_codes` in the DB
- Estimated effort: 2-3h

---

## TEST 2: FDA FAERS (openFDA)

### 2a) Adverse Events per Drug

| Drug | Total Reports | Top 5 Adverse Events |
|------|--------------|---------------------|
| **Semaglutide** | **61,549** | Nausea (11,506), Vomiting (7,479), Off Label Use (6,855), Diarrhoea (6,516), Decreased Appetite (4,790) |
| **Metformin** | **215,593** | Nausea (29,316), Blood Glucose Increased (27,460), Diarrhoea (27,324), Drug Ineffective (22,203), Fatigue (20,905) |
| **Empagliflozin** | ~30,000* | Diabetic Ketoacidosis (4,089), Nausea (3,515), Blood Glucose Increased (3,409), Diarrhoea (3,005), Weight Decreased (2,999) |
| **Sitagliptin** | ~40,000* | Blood Glucose Increased (5,854), Nausea (4,779), Diarrhoea (4,713), Drug Ineffective (4,365), Fatigue (3,694) |
| **Tirzepatide** | ~80,000* | Incorrect Dose Administered (25,919), Injection Site Pain (12,325), Nausea (12,028), Extra Dose Administered (8,027), Off Label Use (7,726) |

*\* Total estimated from the sum of the top 10 (meta.results.total is not always returned directly)*

**API search:** INN search via `generic_name` works for all 5 drugs. No brand-name mapping needed.

### 2b) Time Trend (Semaglutide)

- **First data:** June 19, 2013 (1 report)
- **Trend:** Rising sharply since 2021, spikes in Q1-Q2 2022 (931 and 631 reports/day, respectively)
- **Correlation:** Consistent with rising prescription numbers (Ozempic boom)
- **Caution:** FAERS `receivedate` returns daily counts — these must be aggregated for the quarterly trend

### 2c) Name Normalization (Semaglutide)

| Search Field | Term | Reports |
|----------|------|---------|
| `generic_name` | semaglutide | 61,549 |
| `brand_name` | OZEMPIC | 30,160 |
| `brand_name` | WEGOVY | 7,214 |
| `brand_name` | RYBELSUS | 2,929 |
| **Brand Total** | | **40,303** |

**Gap analysis:** `generic_name` returns 61,549 reports, the sum of the 3 brands only 40,303.
-> ~21,000 reports (34%) have no brand name or use other spellings.
-> **Recommendation:** Use the `generic_name` search, NOT a brand-based one (captures all reports).
-> No deduplication needed — the generic_name search is already the superset.

### 2d) Serious vs. Non-Serious Reports (Semaglutide)

| Category | Estimated Reports | Share |
|-----------|--------------------|--------|
| Serious (`serious:1`) | ~29,620* | ~48% |
| Non-Serious (`serious:2`) | ~31,929* | ~52% |

*\* Estimated from the sum of the top AE counts*

**Serious top events:** Impaired Gastric Emptying, Dehydration, Abdominal Pain — clinically more relevant than the non-serious top events (primarily Nausea, Off Label Use).

### Notable Findings

- **Tirzepatide** has a conspicuously high number of "Incorrect Dose Administered" (25,919) and "Extra Dose Administered" (8,027) reports — this points to usability problems with the pen device
- **Empagliflozin:** Diabetic Ketoacidosis as the #1 AE — a known SGLT2 class risk
- **Metformin:** Lactic Acidosis (18,480 reports) — a known rare risk, overrepresented due to reporting volume
- **Reporting bias:** Newer drugs (Semaglutide, Tirzepatide) have proportionally more reports ("stimulated reporting" driven by media attention)

### Recommendation for Full Ingest

**Ready.** The API is freely accessible and stable.
- Ingest strategy: `generic_name` search per drug, top 20 AEs + total count + serious/non-serious split
- Time trend: `count=receivedate` for time-based aggregation
- Observe the rate limit: 240 req/min without a key, 120K/day with a key
- Mapping table `drug_faers_mapping` with INN-to-generic_name mapping
- Estimated effort: 3-4h (incl. decision on dedup logic)

---

## TEST 3: CMS Medicare Part D

### 3a) Most Recent Dataset

| Property | Value |
|-------------|------|
| **Latest Year** | **2023** |
| **Update Frequency** | Annual |
| **Dataset Name** | Medicare Part D Spending by Drug |
| **API Endpoint** | `https://data.cms.gov/data-api/v1/dataset/7e0b4365-fd63-4a29-8f5e-e0ac9f66a81b/data` |
| **Format** | JSON (API) + CSV (download) |
| **Auth** | None (open data) |
| **Period in Dataset** | 2019–2023 (5 years, wide format) |

### 3b) Fields in the Dataset

| Field | Description |
|------|-------------|
| `Brnd_Name` | Brand name (e.g. "Ozempic", "Jardiance") |
| `Gnrc_Name` | Generic name (e.g. "Semaglutide", "Empagliflozin") |
| `Tot_Mftr` | Manufacturer aggregation ("Overall" or specific) |
| `Mftr_Name` | Manufacturer (e.g. "Novo Nordisk", "Eli Lilly & Co") |
| `Tot_Spndng_{YYYY}` | Total spending ($) per year |
| `Tot_Dsg_Unts_{YYYY}` | Dosage units per year |
| `Tot_Clms_{YYYY}` | Total claims per year |
| `Tot_Benes_{YYYY}` | Beneficiaries (patients) per year |
| `Avg_Spnd_Per_Dsg_Unt_Wghtd_{YYYY}` | Average cost per unit |
| `Avg_Spnd_Per_Clm_{YYYY}` | Average cost per claim |
| `Avg_Spnd_Per_Bene_{YYYY}` | Average cost per patient |
| `Outlier_Flag_{YYYY}` | Outlier flag |
| `Chg_Avg_Spnd_Per_Dsg_Unt_22_23` | Change in average cost 2022->2023 |
| `CAGR_Avg_Spnd_Per_Dsg_Unt_19_23` | CAGR of average cost 2019->2023 |

### 3c) Data for 5 Test Drugs (2023)

| Drug | Brand | Gnrc_Name in CMS | Tot_Spndng_2023 | Tot_Clms_2023 | Tot_Benes_2023 |
|------|-------|-------------------|-----------------|---------------|----------------|
| **Semaglutide (SC)** | Ozempic | SEMAGLUTIDE | **$9.19B** | 6,930,000 | 1,460,000 |
| **Semaglutide (oral)** | Rybelsus | SEMAGLUTIDE | **$1.67B** | 1,080,000 | 285,700 |
| **Semaglutide (SC)** | Wegovy | SEMAGLUTIDE | $199.8K* | 142 | 47 |
| **Metformin** | Metformin HCl | METFORMIN HCL | **$247.5M** | 23,871,472 | 5,918,026 |
| **Empagliflozin** | Jardiance | EMPAGLIFLOZIN | **$8.84B** | 8,153,238 | 1,882,768 |
| **Sitagliptin** | Januvia | SITAGLIPTIN PHOSPHATE | **$4.09B** | 4,029,094 | 843,391 |
| **Tirzepatide** | Mounjaro | TIRZEPATIDE | **$2.36B** | 1,821,486 | 370,203 |

*\* Wegovy is minimal in Medicare Part D (primarily an obesity indication, less Medicare coverage)*

### Drug Name Matching Strategy

| Drug (INN) | CMS Gnrc_Name | Matching |
|------------|---------------|---------|
| semaglutide | SEMAGLUTIDE | Exact (UPPER), OK |
| metformin | METFORMIN HCL | Suffix "HCL" -> LIKE match needed, OK |
| empagliflozin | EMPAGLIFLOZIN | Exact (UPPER), OK |
| sitagliptin | SITAGLIPTIN PHOSPHATE | Suffix "PHOSPHATE" -> LIKE match needed, OK |
| tirzepatide | TIRZEPATIDE | Exact (UPPER), OK |

**Normalization:** 3/5 drugs match exactly (case-insensitive). 2/5 need salt-suffix handling (`UPPER(inn) LIKE gnrc_name || '%'` or the reverse).

### Notable Findings

- **Ozempic** ($9.19B): The second most expensive drug in all of Medicare Part D
- **Jardiance** ($8.84B): Extremely high volume — 8.15M claims
- **Metformin** ($247.5M): 23.9M claims show enormous prescribing breadth at low cost
- **Wegovy** minimal: Medicare Part D barely covers obesity medications -> data not representative of the overall market
- **Tirzepatide/Mounjaro**: Already $2.36B despite a short availability period (approval May 2022)
- **Wide format:** Data is organized as 2019-2023 columns (not long format) -> ETL must pivot

### Recommendation for Full Ingest

**Ready.** The API is stable, and the JSON response is directly queryable.
- Ingest strategy: `GET /data?filter[Gnrc_Name]={UPPER(inn)}` per drug, then pivot the year columns to long format
- Salt-suffix handling for Metformin HCl, Sitagliptin Phosphate, etc.
- Multiple brands per drug possible (Ozempic + Rybelsus + Wegovy)
- Aggregation at drug level (sum of all brands/manufacturers with `Tot_Mftr=Overall`)
- Estimated effort: 3-4h

---

## Overall Recommendation

### All 3 Sources Are Ready for Full Ingest

| Source | Data Type | Effort | Priority |
|--------|----------|---------|-----------|
| **FDA FAERS** | Safety / Adverse Events | 3-4h | High (core feature) |
| **NHS OpenPrescribing** | UK Prescribing Trends | 2-3h | Medium (EU perspective) |
| **CMS Medicare Part D** | US Market Spending | 3-4h | High (market data) |

### Preparatory Work Required

1. **Extend the DB schema:**
   - `drug_adverse_events` (drug_id, event_term, count, serious_flag, report_year)
   - `drug_prescriptions_uk` (drug_id, bnf_code, date, items, quantity, actual_cost)
   - `drug_spending_us` (drug_id, brand_name, year, total_spending, total_claims, total_beneficiaries, avg_cost_per_unit)
   - `drug_external_ids` (drug_id, source, external_id) — BNF codes, CMS generic names

2. **Mapping tables:**
   - INN -> BNF code (automatable via API)
   - INN -> CMS Gnrc_Name (with salt-suffix handling)
   - INN -> FAERS generic_name (case-insensitive, direct)

3. **ETL pipelines:**
   - NHS: Monthly batch, 43 drugs × 1 API call = 43 calls
   - FAERS: Top 20 AEs + total + serious split per drug = ~130 calls
   - CMS: 1 call per drug (with pivot) = 43 calls

### Estimated Total Effort for Phase 3 Full Ingest: **8-12h**

### Sequence

1. Schema migration + mapping tables (1-2h)
2. FDA FAERS ingest (3-4h) — highest dashboard value
3. CMS Medicare Part D ingest (3-4h) — market data
4. NHS OpenPrescribing ingest (2-3h) — UK addition
5. Dashboard extension: Safety tab + Market tab (4-6h)
