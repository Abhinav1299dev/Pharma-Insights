"""Tests for the warehouse schema in deploy_schema.py."""
from sqlalchemy import create_engine, inspect

import deploy_schema
from helpers import load_script

seed = load_script("1_ingestion/ingest_clinicaltrials.py")


def test_schema_defines_every_table_that_is_dropped():
    metadata = deploy_schema.build_metadata()
    assert set(metadata.tables) == set(deploy_schema.DROP_TABLES)


def test_link_tables_use_composite_primary_keys_and_foreign_keys():
    tables = deploy_schema.build_metadata().tables

    expected = {
        "drug_trials": ({"drug_id", "trial_id"}, {"drugs.drug_id", "trials.trial_id"}),
        "trial_indications": ({"trial_id", "indication_id"}, {"trials.trial_id", "indications.indication_id"}),
        "drug_indications": ({"drug_id", "indication_id"}, {"drugs.drug_id", "indications.indication_id"}),
    }
    for name, (pk, fks) in expected.items():
        table = tables[name]
        assert {c.name for c in table.primary_key.columns} == pk
        assert {fk.target_fullname for fk in table.foreign_keys} == fks


def test_seed_columns_match_schema():
    tables = deploy_schema.build_metadata().tables

    trial_cols = {c.name for c in tables["trials"].columns}
    assert set(seed.TRIAL_COLUMNS) <= trial_cols
    assert set(seed.CLINICAL_TRIALS_COLUMNS) == {c.name for c in tables["clinical_trials"].columns}


def test_schema_can_be_created_in_a_fresh_database():
    engine = create_engine("sqlite://")
    deploy_schema.build_metadata().create_all(engine)

    assert set(inspect(engine).get_table_names()) == set(deploy_schema.DROP_TABLES)
