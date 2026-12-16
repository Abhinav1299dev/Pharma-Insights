"""Tests for 5_safety/phase3_ingest_faers.py (openFDA adverse event ingest)."""
from helpers import FakeResponse, RecordingCursor, load_script

faers = load_script("5_safety/phase3_ingest_faers.py")


def test_aggregate_to_quarters_sums_daily_counts_per_quarter():
    results = [
        {"time": "20230105", "count": 3},
        {"time": "20230331", "count": 2},
        {"time": "20230401", "count": 7},
        {"time": "20230930", "count": 1},
        {"time": "20231231", "count": 4},
        {"time": "20240215", "count": 5},
    ]

    assert faers.aggregate_to_quarters(results) == {
        "2023-01-01": 5,
        "2023-04-01": 7,
        "2023-07-01": 1,
        "2023-10-01": 4,
        "2024-01-01": 5,
    }


def test_aggregate_to_quarters_skips_malformed_rows():
    results = [
        {"time": "2023", "count": 10},
        {"time": "abcd0101", "count": 10},
        {"count": 10},
        {"time": "20230615"},  # missing count counts as zero
        {"time": "20230616", "count": 2},
    ]

    assert faers.aggregate_to_quarters(results) == {"2023-04-01": 2}


def test_api_get_returns_none_for_404_without_retrying(monkeypatch, no_sleep):
    calls = []

    def fake_get(url, timeout):
        calls.append(url)
        return FakeResponse(404)

    monkeypatch.setattr(faers.requests, "get", fake_get)

    assert faers.api_get("https://api.fda.gov/drug/event.json") is None
    assert len(calls) == 1
    assert no_sleep == []


def test_api_get_backs_off_on_rate_limit_then_succeeds(monkeypatch, no_sleep):
    responses = iter([FakeResponse(429), FakeResponse(200, {"results": []})])
    monkeypatch.setattr(faers.requests, "get", lambda url, timeout: next(responses))

    assert faers.api_get("https://api.fda.gov/drug/event.json") == {"results": []}
    assert no_sleep == [30]


def test_api_get_gives_up_after_max_retries(monkeypatch, no_sleep):
    monkeypatch.setattr(faers.requests, "get", lambda url, timeout: FakeResponse(500))

    assert faers.api_get("https://api.fda.gov/drug/event.json") is None
    assert no_sleep == [1, 2]  # exponential back-off, no sleep after the last attempt


def test_load_ae_trends_writes_one_row_per_quarter(monkeypatch):
    payload = {"results": [
        {"time": "20220110", "count": 4},
        {"time": "20220220", "count": 6},
        {"time": "20220705", "count": 1},
    ]}
    requested = []

    def fake_api_get(url):
        requested.append(url)
        return payload

    monkeypatch.setattr(faers, "api_get", fake_api_get)
    cursor = RecordingCursor()

    inserted = faers.load_ae_trends(cursor, drug_id=7, inn="semaglutide")

    assert inserted == 2
    assert 'generic_name:"semaglutide"' in requested[0]
    assert "serious:1" not in requested[0]
    written = {params[1]: params[2] for _, params in cursor.calls}
    assert written == {"2022-01-01": 10, "2022-07-01": 1}


def test_load_serious_aes_counts_only_updated_rows(monkeypatch):
    payload = {"results": [{"term": "NAUSEA", "count": 12}, {"term": "", "count": 3}]}
    monkeypatch.setattr(faers, "api_get", lambda url: payload)

    assert faers.load_serious_aes(RecordingCursor(rowcount=1), 7, "semaglutide") == 1
    assert faers.load_serious_aes(RecordingCursor(rowcount=0), 7, "semaglutide") == 0
