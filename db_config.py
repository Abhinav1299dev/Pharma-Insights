import os
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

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

def get_db_url():
    """Build the PostgreSQL URL from the DB_* settings.

    URL.create escapes the credentials, so a password containing characters
    such as @, : or / still produces a valid connection URL.
    """
    return URL.create(
        "postgresql+psycopg2",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=int(DB_PORT),
        database=DB_NAME,
    )

def get_db_engine():
    """Generates an optimized processing engine string linking directly to local storage."""
    return create_engine(
        get_db_url(),
        pool_size=5,
        max_overflow=10,
        pool_pre_ping=True
    )

def get_db_connection():
    """Returns a direct connection to the database instance."""
    return get_db_engine().connect()

