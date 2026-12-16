import sys
from db_config import get_db_engine
from sqlalchemy import MetaData, Table, Column, Integer, String, Float, Date, Text, Boolean, DateTime, ForeignKey, JSON, func

# Tables dropped before re-creation so FK types are rebuilt consistently.
DROP_TABLES = [
    'approvals', 'drug_indications', 'trial_indications', 'drug_trials',
    'trials', 'indications', 'companies', 'safety_events',
    'clinical_trials', 'drugs'
]


def build_metadata():
    """Return the SQLAlchemy MetaData describing the local warehouse tables."""
    metadata = MetaData()

    # Core Drug Registry
    Table('drugs', metadata,
        Column('drug_id', Integer, primary_key=True, autoincrement=True),
        Column('inn', String(255), nullable=False, unique=True),
        Column('drug_name', String(255), nullable=False),
        Column('originator_company_id', Integer, ForeignKey('companies.company_id')),
        Column('chembl_id', String(100)),
        Column('atc_code', String(50)),
        Column('modality', String(100)),
        Column('brand_names', Text),
        Column('moa_class', String(255)),
        Column('targets', JSON),
        Column('first_approval_date', Date),
        Column('highest_phase', String(50)),
        Column('max_phase_reached', String(50)),
        Column('created_at', DateTime, server_default=func.now()),
        Column('updated_at', DateTime, onupdate=func.now())
    )

    # Clinical Trials
    Table('trials', metadata,
        Column('trial_id', String(50), primary_key=True),
        Column('nct_id', String(50), nullable=True, unique=True),
        Column('title', Text),
        Column('overall_status', String(100)),
        Column('phase', String(50)),
        Column('study_type', String(100)),
        Column('status', String(100)),
        Column('has_results', Boolean, default=False),
        Column('is_stale', Boolean, default=False),
        Column('raw_conditions', Text),
        Column('raw_interventions', Text),
        Column('lead_sponsor_name', String(255)),
        Column('sponsor_company_id', Integer, ForeignKey('companies.company_id')),
        Column('start_date', Date),
        Column('completion_date', Date),
        Column('enrollment', Integer),
        Column('why_stopped', Text),
        Column('created_at', DateTime, server_default=func.now()),
        Column('updated_at', DateTime, onupdate=func.now())
    )

    # Sponsor Companies
    Table('companies', metadata,
        Column('company_id', Integer, primary_key=True, autoincrement=True),
        Column('name', String(255), nullable=False, unique=True),
        Column('aliases', Text),
        Column('company_type', String(100)),
        Column('is_public', Boolean, default=False),
        Column('created_at', DateTime, server_default=func.now()),
        Column('updated_at', DateTime, onupdate=func.now())
    )

    # Indications
    Table('indications', metadata,
        Column('indication_id', Integer, primary_key=True, autoincrement=True),
        Column('name', String(255), nullable=False, unique=True),
        Column('description', Text)
    )

    # Drug-Trial Linking
    Table('drug_trials', metadata,
        Column('drug_id', Integer, ForeignKey('drugs.drug_id'), primary_key=True),
        Column('trial_id', String(50), ForeignKey('trials.trial_id'), primary_key=True),
        Column('role', String(100))
    )

    # Trial-Indication Mapping
    Table('trial_indications', metadata,
        Column('trial_id', String(50), ForeignKey('trials.trial_id'), primary_key=True),
        Column('indication_id', Integer, ForeignKey('indications.indication_id'), primary_key=True)
    )

    # Drug-Indication Mapping
    Table('drug_indications', metadata,
        Column('drug_id', Integer, ForeignKey('drugs.drug_id'), primary_key=True),
        Column('indication_id', Integer, ForeignKey('indications.indication_id'), primary_key=True),
        Column('status', String(100)),
        Column('phase', String(100))
    )

    # FDA Approvals
    Table('approvals', metadata,
        Column('approval_id', Integer, primary_key=True, autoincrement=True),
        Column('drug_id', Integer, ForeignKey('drugs.drug_id')),
        Column('country', String(10)),
        Column('agency', String(50)),
        Column('application_number', String(100)),
        Column('approval_date', Date),
        Column('review_type', String(100)),
        Column('created_at', DateTime, server_default=func.now())
    )

    # Local safety and auxiliary tables
    Table('clinical_trials', metadata,
        Column('nct_id', String(50), primary_key=True),
        Column('title', Text),
        Column('status', String(100)),
        Column('enrollment_count', Integer),
        Column('sponsor_type', String(100)),
        Column('start_date', Date),
        Column('completion_date', Date)
    )

    Table('safety_events', metadata,
        Column('event_id', Integer, primary_key=True, autoincrement=True),
        Column('drug_id', Integer, ForeignKey('drugs.drug_id')),
        Column('adverse_effect', String(255)),
        Column('reported_cases', Integer)
    )

    return metadata


def build_local_tables():
    print("🛠️  Deploying analytical relational tables to local Postgres schema...")
    engine = get_db_engine()

    # Drop any legacy tables first so FK types are rebuilt consistently.
    with engine.begin() as conn:
        for table in DROP_TABLES:
            conn.exec_driver_sql(f"DROP TABLE IF EXISTS {table} CASCADE")

    # Some older runs may have left behind a `drugs` table with a different PK type.
    # Re-creating it from scratch avoids incompatible foreign-key definitions.
    with engine.begin() as conn:
        conn.exec_driver_sql("DROP TABLE IF EXISTS public.drugs CASCADE")

    build_metadata().create_all(engine)
    print("✅ Local database layer tables instantiated flawlessly inside 'pharma_insights_db'!")

if __name__ == "__main__":
    build_local_tables()

