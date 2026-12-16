"""Tests for 1_ingestion/ and the ClinicalTrials.gov design-field parser."""
import json
from datetime import date

import pandas as pd
import pytest
import requests
from sqlalchemy import create_engine, text

import deploy_schema
from helpers import FakeResponse, load_script

openfda = load_script("1_ingestion/ingest_openfda_approvals.py")
chembl = load_script("1_ingestion/ingest_chembl_drugs.py")
seed = load_script("1_ingestion/ingest_clinicaltrials.py")
trial_design = load_script("2_enrichment/enrich_trial_design.py")


# --- openFDA ---------------------------------------------------------------

@pytest.mark.parametrize(
    "raw, expected",
    [
        ("20220621", date(2022, 6, 21)),
        ("2022-06-21", date(2022, 6, 21)),
        ("20220621T000000", date(2022, 6, 21)),
        ("", None),
        (None, None),
        ("not a date", None),
    ],
)
def test_openfda_parse_fda_date(raw, expected):
    assert openfda.parse_fda_date(raw) == expected


def test_fetch_fda_approvals_builds_generic_name_query(monkeypatch):
    seen = {}

    def fake_get(url, timeout):
        seen["url"] = url
        return FakeResponse(200, {"results": [{"application_number": "NDA209637"}]})

    monkeypatch.setattr(openfda.requests, "get", fake_get)

    results = openfda.fetch_fda_approvals("insulin glargine")

    assert results == [{"application_number": "NDA209637"}]
    assert 'openfda.generic_name:"insulin+glargine"' in seen["url"]


@pytest.mark.parametrize(
    "behaviour",
    [
        lambda url, timeout: FakeResponse(404),
        lambda url, timeout: FakeResponse(500),
        lambda url, timeout: (_ for _ in ()).throw(requests.exceptions.ConnectionError("offline")),
    ],
    ids=["not-found", "server-error", "connection-error"],
)
def test_fetch_fda_approvals_returns_empty_list_on_failure(monkeypatch, behaviour):
    monkeypatch.setattr(openfda.requests, "get", behaviour)
    assert openfda.fetch_fda_approvals("semaglutide") == []


# --- ChEMBL ----------------------------------------------------------------

def test_fetch_chembl_molecule_prefers_exact_pref_name(monkeypatch):
    molecules = [
        "unexpected string entry",
        {"pref_name": "SEMAGLUTIDE SODIUM", "molecule_chembl_id": "CHEMBL_SALT"},
        {"pref_name": "Semaglutide", "molecule_chembl_id": "CHEMBL2108724"},
    ]
    monkeypatch.setattr(
        chembl.requests, "get", lambda url, timeout: FakeResponse(200, {"molecules": molecules})
    )

    mol = chembl.fetch_chembl_molecule("semaglutide")

    assert mol["molecule_chembl_id"] == "CHEMBL2108724"


def test_fetch_chembl_molecule_falls_back_to_first_dict(monkeypatch):
    molecules = [None, {"pref_name": "OTHER", "molecule_chembl_id": "CHEMBL1"}]
    monkeypatch.setattr(
        chembl.requests, "get", lambda url, timeout: FakeResponse(200, {"molecules": molecules})
    )

    assert chembl.fetch_chembl_molecule("semaglutide")["molecule_chembl_id"] == "CHEMBL1"


def test_fetch_chembl_molecule_returns_none_when_empty_or_failing(monkeypatch):
    monkeypatch.setattr(
        chembl.requests, "get", lambda url, timeout: FakeResponse(200, {"molecules": []})
    )
    assert chembl.fetch_chembl_molecule("semaglutide") is None

    monkeypatch.setattr(chembl.requests, "get", lambda url, timeout: FakeResponse(503))
    assert chembl.fetch_chembl_molecule("semaglutide") is None


# --- Seed trial data (Parquet + warehouse) ---------------------------------

def test_build_seed_trials_is_deterministic():
    first = seed.build_seed_trials()
    second = seed.build_seed_trials()

    assert len(first) == 150
    pd.testing.assert_frame_equal(first, second)
    assert first["nct_id"].str.match(r"^NCT\d{8}$").all()


def test_build_seed_trials_dates_and_results_follow_status():
    df = seed.build_seed_trials()
    completed = df["status"] == "completed"

    assert set(df["status"]) <= {"completed", "recruiting", "active_not_recruiting", "terminated"}
    assert df.loc[completed, "completion_date"].notna().all()
    assert df.loc[~completed, "completion_date"].isna().all()
    assert (df.loc[completed, "completion_date"] > df.loc[completed, "start_date"]).all()
    assert (df["has_results"] == completed).all()


def test_build_seed_trials_has_every_column_written_to_the_warehouse():
    df = seed.build_seed_trials()

    missing = set(seed.TRIAL_COLUMNS + seed.CLINICAL_TRIALS_COLUMNS) - set(df.columns)
    assert not missing
    assert set(df["phase"]) <= {"phase1", "phase2", "phase3", "phase4"}
    # The phase in the title and the phase column come from the same draw.
    assert all(f"({p})" in t for p, t in zip(df["phase"], df["title"]))


def test_seed_writes_parquet_and_loads_schema_tables(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'warehouse.db'}")
    deploy_schema.build_metadata().create_all(engine)

    seed.seed_clinical_pipeline_data(engine=engine, data_lake_dir=tmp_path / "lake")

    cached = pd.read_parquet(tmp_path / "lake" / "clinical_trials_raw.parquet")
    assert len(cached) == 150
    with engine.connect() as conn:
        assert conn.execute(text("SELECT COUNT(*) FROM clinical_trials")).scalar() == 150
        assert conn.execute(text("SELECT COUNT(*) FROM trials")).scalar() == 150
        assert conn.execute(
            text("SELECT COUNT(*) FROM trials WHERE phase IS NULL OR trial_id != nct_id")
        ).scalar() == 0


# --- ClinicalTrials.gov design fields --------------------------------------

def _study(**overrides):
    protocol = {
        "identificationModule": {"nctId": "NCT01234567"},
        "designModule": {
            "designInfo": {
                "allocation": "RANDOMIZED",
                "interventionModel": "PARALLEL",
                "primaryPurpose": "TREATMENT",
                "maskingInfo": {"masking": "DOUBLE", "whoMasked": ["PARTICIPANT", "INVESTIGATOR"]},
            },
            "enrollmentInfo": {"type": "ACTUAL"},
        },
        "eligibilityModule": {
            "minimumAge": "18 Years",
            "maximumAge": "75 Years",
            "sex": "ALL",
            "healthyVolunteers": False,
        },
        "armsInterventionsModule": {
            "armGroups": [{"type": "EXPERIMENTAL"}, {"type": "PLACEBO_COMPARATOR"}],
            "interventions": [{"type": "DRUG"}, {"type": "DRUG"}, {"type": "BEHAVIORAL"}],
        },
        "outcomesModule": {
            "primaryOutcomes": [{"measure": "Change in HbA1c"}],
            "secondaryOutcomes": [{"measure": "Body weight"}, {"measure": "FPG"}],
        },
        "oversightModule": {"oversightHasDmc": True},
    }
    protocol.update(overrides)
    return {"protocolSection": protocol}


def test_extract_design_fields_maps_api_payload():
    fields = trial_design.extract_design_fields(_study())

    assert fields["nct_id"] == "NCT01234567"
    assert fields["allocation"] == "RANDOMIZED"
    assert fields["masking"] == "DOUBLE"
    assert json.loads(fields["who_masked"]) == ["PARTICIPANT", "INVESTIGATOR"]
    assert fields["number_of_arms"] == 2
    assert fields["has_placebo"] == 1
    assert json.loads(fields["intervention_types"]) == ["BEHAVIORAL", "DRUG"]
    assert fields["has_dmc"] == 1
    assert fields["healthy_volunteers"] == 0
    assert fields["n_primary_outcomes"] == 1
    assert fields["n_secondary_outcomes"] == 2
    assert json.loads(fields["primary_outcome_measures"]) == ["Change in HbA1c"]
    assert fields["enrollment_type"] == "ACTUAL"


def test_extract_design_fields_keeps_unknown_flags_as_null():
    fields = trial_design.extract_design_fields(
        _study(armsInterventionsModule={}, oversightModule={}, eligibilityModule={})
    )

    assert fields["number_of_arms"] is None
    assert fields["has_placebo"] is None
    assert fields["intervention_types"] is None
    assert fields["has_dmc"] is None
    assert fields["healthy_volunteers"] is None


def test_extract_design_fields_requires_nct_id():
    assert trial_design.extract_design_fields(_study(identificationModule={})) is None
