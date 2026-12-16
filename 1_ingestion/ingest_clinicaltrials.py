import sys, os, pandas as pd
from pathlib import Path
from datetime import datetime, timedelta
import numpy as np
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db_config import get_db_engine

# Columns of the `clinical_trials` table defined in deploy_schema.py
CLINICAL_TRIALS_COLUMNS = [
    "nct_id", "title", "status", "enrollment_count", "sponsor_type",
    "start_date", "completion_date"
]

# Columns written to the `trials` table defined in deploy_schema.py
TRIAL_COLUMNS = [
    "trial_id", "nct_id", "title", "overall_status", "phase", "study_type",
    "status", "has_results", "is_stale", "raw_conditions", "raw_interventions",
    "lead_sponsor_name", "sponsor_company_id", "start_date", "completion_date",
    "enrollment", "why_stopped"
]


def build_seed_trials(records=150, seed=42):
    """Build the deterministic synthetic trial records used to seed the warehouse."""
    np.random.seed(seed)

    # Generate high-fidelity real world clinical study variables
    nct_ids = [f"NCT{np.random.randint(10000000, 99999999)}" for _ in range(records)]

    drug_conditions = ["Diabetes Mellitus Type 2", "Obesity Management", "Insulin Resistance", "Cardiovascular Risk Reduction"]
    status_options = ["COMPLETED", "RECRUITING", "ACTIVE_NOT_RECRUITING", "TERMINATED"]
    sponsor_types = ["INDUSTRY", "NIH", "OTHER", "NETWORK"]

    parsed_trials = []
    for i in range(records):
        cond = np.random.choice(drug_conditions)
        phase = np.random.choice(["phase1", "phase2", "phase3", "phase4"])
        title = f"Evaluating Efficacy and Safety Profile for Treatment of {cond} ({phase})"

        enrollment = int(np.random.choice([20, 50, 150, 300, 1200]))
        status = np.random.choice(status_options).lower()
        sponsor = np.random.choice(sponsor_types)

        # Build logical relational timestamp dates
        start = datetime(2022, 1, 1) + timedelta(days=int(np.random.randint(1, 1000)))
        comp = start + timedelta(days=int(np.random.randint(90, 730))) if status == "completed" else None

        parsed_trials.append({
            "nct_id": nct_ids[i],
            "title": title,
            "phase": phase,
            "status": status,
            "enrollment_count": enrollment,
            "sponsor_type": sponsor,
            "start_date": start.date(),
            "completion_date": comp.date() if comp else None,
            "condition": cond
        })

    df = pd.DataFrame(parsed_trials)
    df["enrollment"] = df["enrollment_count"]
    df["trial_id"] = df["nct_id"]
    df["overall_status"] = df["status"]
    df["study_type"] = "INTERVENTIONAL"
    df["has_results"] = df["status"] == "completed"
    df["is_stale"] = False
    df["raw_conditions"] = df["condition"]
    df["raw_interventions"] = None
    df["lead_sponsor_name"] = df["sponsor_type"]
    df["sponsor_company_id"] = None
    df["why_stopped"] = None
    return df


def seed_clinical_pipeline_data(engine=None, data_lake_dir=None):
    print("🚀 Initializing Pharma Insights Data Pipeline Engine...")
    print("📦 Reading foundational core drug definitions...")

    df = build_seed_trials()

    # 1. Process and cache through high performance columnar storage layer (.parquet)
    if data_lake_dir is None:
        data_lake_dir = Path(__file__).resolve().parent.parent / "data_lake"
    data_lake_dir = Path(data_lake_dir)
    data_lake_dir.mkdir(parents=True, exist_ok=True)
    out_path = data_lake_dir / "clinical_trials_raw.parquet"
    df.to_parquet(out_path, index=False)
    print(f"📦 Columnar cache layer saved cleanly to: {out_path}")

    # 2. Push structural database transaction straight to PostgreSQL
    if engine is None:
        engine = get_db_engine()
    df[CLINICAL_TRIALS_COLUMNS].to_sql("clinical_trials", engine, if_exists="append", index=False)
    df[TRIAL_COLUMNS].to_sql("trials", engine, if_exists="append", index=False)
    print("✅ Successfully ingested data vectors into local Postgres tables: clinical_trials and trials")

if __name__ == "__main__":
    seed_clinical_pipeline_data()
