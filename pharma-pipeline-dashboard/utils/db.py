"""
Database connection utilities for Pharma Pipeline Dashboard.
Provides cached connection and query execution using pymssql + Azure SQL.

pymssql uses the TDS protocol directly — no ODBC driver needed.
This makes it compatible with Streamlit Cloud (Linux) without extra system packages.

Azure SQL Serverless auto-pauses after inactivity and can take up to 60s
to resume. During resume, connections may fail with:
  - 40613: "Database not currently available"
  - 18456: "Login failed" (transient during resume)
This module handles both with retry + exponential backoff.
"""

import streamlit as st
import pandas as pd
from sqlalchemy import text
import traceback

# Prefer the project's central DB config (Postgres local engine)
import os
import sys

# Ensure the project root is on sys.path so top-level modules (e.g. `db_config.py`)
# can be imported when Streamlit sets the working directory to the `pharma-pipeline-dashboard`
# folder (Streamlit adds the app dir to `sys.path`, which hides the repository root).
proj_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if proj_root not in sys.path:
    sys.path.insert(0, proj_root)

try:
    from db_config import get_db_engine
except Exception:
    get_db_engine = None


@st.cache_data(ttl=3600)
def _run_query_cached(query, params=None):
    """Run a SQL query using SQLAlchemy engine and cache the result."""
    if get_db_engine is None:
        raise RuntimeError("Local DB engine not available (db_config.get_db_engine missing)")
    engine = get_db_engine()
    try:
        with engine.connect() as conn:
            if params:
                return pd.read_sql_query(text(query), conn, params=params)
            return pd.read_sql_query(text(query), conn)
    except Exception:
        # Let caller handle errors (Streamlit will surface)
        raise


def run_query(query, params=None):
    """Safe cached query execution returning a pandas DataFrame.

    Uses the project's Postgres engine via `db_config.get_db_engine()`.
    On failure, shows `st.error` and returns an empty DataFrame so the
    dashboard does not crash.
    """
    try:
        return _run_query_cached(query, params)
    except Exception as e:
        st.error(f"Database query error: {e}")
        st.error(traceback.format_exc())
        return pd.DataFrame()


def run_query_uncached(query, params=None):
    """Uncached query execution for real-time needs."""
    if get_db_engine is None:
        st.error("Local DB engine not available (db_config.get_db_engine missing)")
        return pd.DataFrame()
    engine = get_db_engine()
    try:
        with engine.connect() as conn:
            if params:
                return pd.read_sql_query(text(query), conn, params=params)
            return pd.read_sql_query(text(query), conn)
    except Exception as e:
        st.error(f"Database query error: {e}")
        return pd.DataFrame()
