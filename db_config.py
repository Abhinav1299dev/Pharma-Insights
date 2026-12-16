import os
from sqlalchemy import create_engine

# --- PHARMA INSIGHTS: NATIVE ARCH LINUX POSTGRESQL LINK ---
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "postgres")
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "pharma_insights_db")

# NOTE: For local development, you can use environment variables to override these values.
# Example:
#   export DB_PASSWORD=postgres
#   export DB_NAME=pharma_insights_db

# ODBC connection string for the scripts that still target the original SQL Server
# database through pyodbc (2_enrichment, 3_linking, 4_patent_loe, 5_safety, 6_pricing,
# coverage_quickwins.py). Set AZURE_SQL_CONN_STR (see .env.example) to run them.
CONN_STR = os.environ.get("AZURE_SQL_CONN_STR", "")

def get_db_engine():
    """Generates an optimized processing engine string linking directly to local storage."""
    connection_url = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    return create_engine(
        connection_url,
        pool_size=5,
        max_overflow=10,
        pool_pre_ping=True
    )

def get_db_connection():
    """Returns a direct connection to the database instance."""
    return get_db_engine().connect()

