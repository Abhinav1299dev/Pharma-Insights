# Phase 1 Completion Report: Entity Linking & Company Resolution
**Project:** Pharma Pipeline Intelligence (Diabetes & Obesity)
**Date:** 2026-02-09
**Status:** PHASE 1 FULLY COMPLETE

---

## 1. Executive Summary

| Linking Type | Coverage | Links |
|-------------|----------|-------|
| Trial -> Indication | **76.2%** (25,006 / 32,811) | 29,762 |
| Drug -> Indication | **100%** (43 / 43) | 238 |
| Trial -> Company | **100%** (32,811 / 32,811) | 32,811 |
| Fully Linked Drugs (Drug->Trial->Ind->Company) | **100%** (43 / 43) | - |

### Database Overview

| Table | Rows | Status |
|---------|------|--------|
| trials | 32,811 | Loaded |
| drugs | 43 | Loaded |
| drug_trials | 6,766 | Loaded |
| indications | 13 | Loaded |
| trial_indications | 29,762 | NEW |
| drug_indications | 238 | NEW |
| approvals | 1,678 | Loaded |
| companies | 6,023 | NEW |
| patents | 0 | Phase 2 |
| market_data | 0 | Phase 5 |
| predictions | 0 | Phase 3 |
| nlp_signals | 0 | Phase 4 |
| alerts | 0 | Phase 6 |

---

## 2. Trial-Indication Breakdown

| Indication | Trials | % of Total |
|-----------|--------|------------|
| Obesity | 10,945 | 33.4% |
| Type 2 Diabetes Mellitus | 8,713 | 26.6% |
| Type 1 Diabetes Mellitus | 3,261 | 9.9% |
| Overweight | 2,196 | 6.7% |
| Metabolic Syndrome | 1,701 | 5.2% |
| Non-alcoholic Fatty Liver Disease | 1,116 | 3.4% |
| Prediabetes | 685 | 2.1% |
| NASH / MASH | 491 | 1.5% |
| Diabetic Kidney Disease | 227 | 0.7% |
| Gestational Diabetes | 188 | 0.6% |
| Diabetic Neuropathy | 154 | 0.5% |
| Diabetic Retinopathy | 85 | 0.3% |

**23.8% not assigned:** Trials with co-conditions such as "Cardiovascular Disease", "Hypertension", "Heart Failure", etc. that fall outside our scope. These trials are still in the DB (e.g. CVOTs for diabetes drugs).

### Top Unmatched Conditions (for later scope expansion)
- Diabetes/Diabetes Mellitus (without type): 2,316x - edge case, often T2DM
- Hypertension: 797x
- Insulin Resistance: 693x
- Cardiovascular Diseases: 746x
- Polycystic Ovary Syndrome: 259x

---

## 3. Drug-Indication Matrix

### Approved Drugs (with at least 1 approved indication)

| Drug | T2DM | T1DM | Obesity | NASH | Other |
|------|------|------|---------|------|---------|
| semaglutide | P4 | P4 | P4 | P4 | DKD, MetSyn, Prediab |
| tirzepatide | V P4 | P4 | V P4 | P4 | NAFLD, Overweight |
| liraglutide | V P4 | P4 | V P4 | P4 | GDM, DKD, MetSyn |
| empagliflozin | P4 | P4 | P4 | P4 | DKD, NAFLD, MetSyn |
| dapagliflozin | P4 | P4 | P4 | P3 | DKD, NAFLD, MetSyn |
| metformin | P4 | P4 | P4 | P4 | All 12 indications |
| insulin glargine | V P4 | V P4 | P4 | P2 | GDM, NAFLD |
| sitagliptin | P4 | P4 | P4 | P4 | DKD, MetSyn |

*V = approved, P1-P4 = highest investigational phase*

### Pipeline Drugs (investigational only)

| Drug | MoA | Key Indications | Highest Phase |
|------|-----|-----------------|----------------|
| retatrutide | GLP-1/GIP/Glucagon Triple | T2DM, Obesity | Phase 3 |
| survodutide | GLP-1/Glucagon Dual | T2DM, Obesity, NASH | Phase 3 |
| orforglipron | Oral GLP-1 (Small Mol.) | T2DM, Obesity | Phase 3 |
| cagrilintide | Amylin Analogue | T2DM, Obesity | Phase 3 |
| pemvidutide | GLP-1/Glucagon Dual | Obesity, NASH, NAFLD | Phase 2 |
| danuglipron | Oral GLP-1 (Small Mol.) | T2DM, Obesity | Phase 2 |

---

## 4. Company Breakdown

### Companies by Type
| Type | Count | Trials |
|------|-------|--------|
| Academic | 2,280 | 18,627 |
| Biotech/Industry | 3,590 | 9,468 |
| Big Pharma | 17 | 3,565 |
| Government | 136 | 1,151 |

### Top 20 Companies by Trial Count

| # | Company | Type | Trials |
|---|---------|------|--------|
| 1 | Novo Nordisk | Big Pharma | 920 |
| 2 | AstraZeneca | Big Pharma | 412 |
| 3 | Eli Lilly | Big Pharma | 384 |
| 4 | Sanofi | Big Pharma | 315 |
| 5 | NIDDK (NIH) | Government | 234 |
| 6 | Merck (MSD) | Big Pharma | 226 |
| 7 | Univ. of Colorado | Academic | 216 |
| 8 | Mayo Clinic | Academic | 189 |
| 9 | GSK | Big Pharma | 188 |
| 10 | Novartis | Big Pharma | 186 |
| 11 | Mass. General Hospital | Academic | 186 |
| 12 | Cairo University | Academic | 180 |
| 13 | Pfizer | Big Pharma | 178 |
| 14 | Boehringer Ingelheim | Big Pharma | 171 |
| 15 | Yale University | Academic | 164 |
| 16 | AP-HP Paris | Academic | 163 |
| 17 | Univ. of Aarhus | Academic | 153 |
| 18 | Washington Univ. | Academic | 153 |
| 19 | Maastricht UMC | Academic | 151 |
| 20 | Assiut University | Academic | 149 |

---

## 5. Competitive Landscape Preview (Top 20)

| MoA Class | Indication | Phase | Drugs | Trials |
|-----------|-----------|-------|-------|--------|
| Biguanide | T2DM | Phase 3 | 1 | 247 |
| DPP-4 Inhibitor | T2DM | Phase 3 | 5 | 235 |
| Biguanide | T2DM | Phase 4 | 1 | 171 |
| GLP-1 RA | T2DM | Phase 3 | 4 | 169 |
| Insulin (Basal) | T2DM | Phase 3 | 1 | 129 |
| DPP-4 Inhibitor | T2DM | Phase 4 | 5 | 122 |
| Insulin (Basal) | T2DM | Phase 4 | 1 | 111 |
| SGLT2 Inhibitor | T2DM | Phase 4 | 4 | 106 |
| SGLT2 Inhibitor | T2DM | Phase 3 | 5 | 102 |
| GLP-1 RA | T2DM | Phase 4 | 4 | 96 |
| GLP-1 RA | T2DM | Phase 1 | 4 | 96 |
| Biguanide | T2DM | Phase 1 | 1 | 86 |
| Insulin (Rapid) | T1DM | Phase 1 | 2 | 84 |
| Insulin (Rapid) | T2DM | Phase 4 | 2 | 78 |
| Insulin (Rapid) | T2DM | Phase 3 | 2 | 76 |
| Sulfonylurea | T2DM | Phase 3 | 4 | 74 |
| TZD (PPAR-gamma) | T2DM | Phase 3 | 2 | 74 |
| Sulfonylurea | T2DM | Phase 4 | 4 | 72 |
| Biguanide | T2DM | Phase 2 | 1 | 69 |
| TZD (PPAR-gamma) | T2DM | Phase 4 | 2 | 66 |

---

## 6. Data Quality Issues & Recommendations

### Known Gaps
1. **Trial-Indication Gap (23.8%):** Trials with only generic conditions ("Diabetes", "Diabetes Mellitus"). Solution: heuristic assignment based on co-conditions and interventions.
2. **ChEMBL Gaps:** 5 drugs without a ChEMBL ID (semaglutide, exenatide, sitagliptin, linagliptin, obeticholic acid). The API search returned no exact match. These can be added manually.
3. **Patent Data:** Still empty. Orange Book download + parsing in Phase 2.
4. **UMLS Crosswalks:** Still pending (API key requested). RxNorm, MedDRA, SNOMED fields are NULL.

### Data Quality
- **Trial Data:** High quality. All fields from ClinicalTrials.gov are present.
- **Drug Data:** 26/43 drugs with ChEMBL ATC codes. Good MoA/target coverage.
- **Approval Data:** 1,678 FDA records for 21 drugs. EU/EMA still missing.
- **Company Data:** 100% trial coverage. Big Pharma correctly normalized.

### Recommendations for Phase 2
1. Build Stale Trial Dashboard (1,125 trials identified)
2. Load Orange Book patent data
3. Competitive Density Heatmap (MoA x Indication)
4. Pipeline Status Dashboard
5. UMLS integration as soon as the key is available

---

## 7. Files

| File | Description |
|-------|-------------|
| `phase1_trial_indication_linking.py` | Task 1: Trial->Indication |
| `phase1_drug_indication_linking.py` | Task 2: Drug->Indication |
| `phase1_company_resolution.py` | Task 3: Company Resolution |
| `phase1_completion_report.md` | This report |

---

*Phase 1: Data Model & Entity Resolution - COMPLETE*
*Next step: Phase 2 - Pipeline Tracking & Competitive Intelligence*
