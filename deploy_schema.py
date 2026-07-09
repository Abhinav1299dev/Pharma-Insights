import sys
from db_config import get_db_engine
from sqlalchemy import MetaData, Table, Column, Integer, String, Float, Date, Text

def build_local_tables():
    print("🛠️  Deploying analytical relational tables to local Postgres schema...")
    engine = get_db_engine()
    metadata = MetaData()

    # Table 1: Core Drug Registry
    Table('drugs', metadata,
        Column('drug_id', String(50), primary_key=True),
        Column('drug_name', String(255), nullable=False),
        Column('moa_class', String(255)),
        Column('max_phase_reached', String(50))
    )

    # Table 2: Clinical Trials
    Table('clinical_trials', metadata,
        Column('nct_id', String(50), primary_key=True),
        Column('title', Text),
        Column('status', String(100)),
        Column('enrollment_count', Integer),
        Column('sponsor_type', String(100)),
        Column('start_date', Date),
        Column('completion_date', Date)
    )

    # Table 3: Safety Metrics & Adverse Events
    Table('safety_events', metadata,
        Column('event_id', Integer, primary_key=True, autoincrement=True),
        Column('drug_id', String(50)),
        Column('adverse_effect', String(255)),
        Column('reported_cases', Integer)
    )

    # Instantiate all structural layers in PostgreSQL
    metadata.create_all(engine)
    print("✅ Local database layer tables instantiated flawlessly inside 'pharma_insights_db'!")

if __name__ == "__main__":
    build_local_tables()

