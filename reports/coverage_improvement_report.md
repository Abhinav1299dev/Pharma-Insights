# Coverage Improvement Report
**Date:** 2026-02-09
**Context:** Quick-win improvements for trial-indication linking

---

## Summary

| Metric | Before | After | Diff |
|--------|--------|---------|------|
| **Trials with Indication** | 25,006 | **25,852** | **+846** |
| **Trial-Indication Links** | 29,762 | **30,633** | **+871** |
| **Coverage** | 76.2% | **78.8%** | **+2.6 PP** |

---

## Quick Win 1: Additional Synonyms

**Result: +630 trials, +655 links**

| Indication | New Links | Example Synonyms |
|-----------|-----------|-------------------|
| Type 2 Diabetes Mellitus | +231 | "Type2 Diabetes Mellitus", "DM Type 2", "Non-Insulin Dependent DM" |
| Prediabetes | +180 | "Insulin Resistance" (139x), "Glucose Metabolism Disorders" |
| Type 1 Diabetes Mellitus | +80 | "Type1 Diabetes Mellitus", "DM Type 1", "Insulin Dependent DM" |
| NASH / MASH | +80 | "Nonalcoholic Steatohepatitis (NASH)", "MASH (...)" |
| Non-alcoholic Fatty Liver Disease | +69 | "NAFLD (...)", "MASLD (...)", "MAFLD (...)" |
| Obesity | +8 | "BMI", "Obesity Hypoventilation Syndrome" |
| Overweight | +7 | "Overweight and Obesity", "Obese or Overweight" |

**Biggest gain:** "Insulin Resistance" as a prediabetes synonym (+139 trials) and parenthesized variants of NASH/NAFLD.

---

## Quick Win 2: Heuristic for Generic "Diabetes"

**870 trials** had only "Diabetes Mellitus" / "Diabetes" as the condition, without a type specification.

| Assignment Method | Trials | Of Which T2DM | Of Which T1DM |
|-------------------|--------|-----------|-----------|
| Via co-conditions (Obesity, MetSyn...) | 38 | 35 | 3 |
| Via interventions (Metformin, SGLT2...) | 173 | 130 | 43 |
| Via fallback (Phase4 + industry sponsor) | 5 | 5 | 0 |
| **Total assigned** | **216** | **170** | **46** |
| Ambiguous (not assigned) | 654 | - | - |

**Result: +216 trials (170x T2DM, 46x T1DM)**

The 654 unassigned trials conservatively remain unmapped - they have neither unambiguous co-conditions nor diabetes-specific interventions.

---

## Updated Indication Distribution

| Indication | Trials | Change |
|-----------|--------|-----------|
| Obesity | 10,953 | +8 |
| Type 2 Diabetes Mellitus | 9,114 | +401 |
| Type 1 Diabetes Mellitus | 3,387 | +126 |
| Overweight | 2,203 | +7 |
| Metabolic Syndrome | 1,701 | -- |
| Non-alcoholic Fatty Liver Disease | 1,185 | +69 |
| Prediabetes | 865 | +180 |
| NASH / MASH | 571 | +80 |
| Diabetic Kidney Disease | 227 | -- |
| Gestational Diabetes | 188 | -- |
| Diabetic Neuropathy | 154 | -- |
| Diabetic Retinopathy | 85 | -- |

---

## Remaining Gap: 6,959 Trials (21.2%)

| Category | Estimated Count | Action |
|-----------|-------------------|--------|
| Co-morbidity (cardio, onco, infectious disease) | ~4,000 | Correctly unmatched, out of scope |
| Rare diseases (Prader-Willi, Celiac...) | ~800 | Correctly unmatched |
| Ambiguous diabetes (no type identifiable) | ~654 | Conservatively unmapped |
| Healthy volunteers / PK studies | ~400 | Correctly unmatched |
| Lifestyle/behavioral (Exercise, Diet) | ~500 | Correctly unmatched |
| Other | ~600 | Miscellaneous |

**Conclusion:** The remaining 21.2% are overwhelmingly trials whose primary indication lies outside our diabetes/obesity scope. The achievable coverage with the given 12 indications is approx. 80% - we are now at 78.8% and therefore close to the maximum.

---

## Files

| File | Description |
|-------|-------------|
| `coverage_quickwins.py` | Quick-win matching script |
| `coverage_improvement_report.md` | This report |

---

*Trial-indication coverage: 76.2% -> 78.8% (+846 trials)*
