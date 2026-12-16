"""Pytest configuration shared by all tests.

The tests never open a database connection or call a remote API. Database
drivers that are not installed are replaced with empty stub modules (the scripts
import them at module level), and network calls are patched in the tests.
"""
import importlib
import sys
import types

import pytest

for _driver in ("pyodbc", "psycopg2"):
    try:
        importlib.import_module(_driver)
    except ImportError:
        _stub = types.ModuleType(_driver)
        _stub.IntegrityError = type("IntegrityError", (Exception,), {})
        sys.modules[_driver] = _stub


@pytest.fixture
def no_sleep(monkeypatch):
    """Make retry/back-off sleeps instant and record the requested durations."""
    waits = []
    monkeypatch.setattr("time.sleep", lambda seconds: waits.append(seconds))
    return waits
