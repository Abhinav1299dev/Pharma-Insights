import os
import sqlalchemy
from sqlalchemy import create_engine

# --- PHARMA INSIGHTS: NATIVE ARCH LINUX POSTGRESQL LINK ---
DB_USER = "postgres"
DB_PASSWORD = "your_master_postgres_password"  # ⚠️ Use your actual system Postgres password
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "pharma_insights_db"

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

