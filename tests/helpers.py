"""Helpers for loading pipeline scripts and faking I/O in tests."""
import importlib.util
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent


def load_script(relative_path):
    """Import a pipeline script by file path.

    The pipeline folders (``1_ingestion/``, ``3_linking/`` ...) start with a digit,
    so they cannot be imported as regular packages.
    """
    path = ROOT / relative_path
    module_name = "pipeline_" + path.stem
    if module_name in sys.modules:
        return sys.modules[module_name]
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


class FakeResponse:
    """Minimal stand-in for ``requests.Response``."""

    def __init__(self, status_code=200, payload=None, text=""):
        self.status_code = status_code
        self._payload = payload
        self.text = text

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.exceptions.HTTPError(f"{self.status_code} Error")


class RecordingCursor:
    """DB-API cursor double that records every ``execute`` call."""

    def __init__(self, rowcount=1):
        self.calls = []
        self.rowcount = rowcount

    def execute(self, sql, *params):
        self.calls.append((sql, params))
