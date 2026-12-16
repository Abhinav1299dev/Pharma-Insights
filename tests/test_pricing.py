"""Tests for 6_pricing/: CMS Medicare Part D and NHS OpenPrescribing ingest."""
import pytest

from helpers import RecordingCursor, load_script

cms = load_script("6_pricing/phase3_ingest_cms.py")
nhs = load_script("6_pricing/phase3_ingest_nhs.py")


# --- CMS number parsing ----------------------------------------------------

@pytest.mark.parametrize(
    "raw, expected",
    [
        ("1,234.50", 1234.5),
        ("$99", 99.0),
        (" 12 ", 12.0),
        (42, 42.0),
        ("", None),
        (None, None),
        ("null", None),
        ("Suppressed", None),
        ("n/a", None),
    ],
)
def test_parse_number(raw, expected):
    assert cms.parse_number(raw) == expected


def test_parse_int_truncates_and_passes_through_missing():
    assert cms.parse_int("1,000") == 1000
    assert cms.parse_int("12.7") == 12
    assert cms.parse_int("suppressed") is None


# --- CMS wide-to-long pivot ------------------------------------------------

def test_pivot_and_insert_emits_one_row_per_year_with_data():
    record = {
        "Brnd_Name": "Januvia",
        "Gnrc_Name": "Sitagliptin Phosphate",
        "Mftr_Name": "Merck Sharp & Dohme",
        "Tot_Spndng_2019": "$3,500,000.25",
        "Tot_Clms_2019": "10,000",
        "Avg_Spnd_Per_Clm_2019": "350.00",
        "Tot_Spndng_2021": "4000000",
        # 2020, 2022 and 2023 have no values and must be skipped
        "Tot_Spndng_2022": "",
    }
    cursor = RecordingCursor()

    inserted = cms.pivot_and_insert(cursor, drug_id=3, records=[record], cms_name="SITAGLIPTIN")

    assert inserted == 2
    rows = [params for _, params in cursor.calls]
    # MERGE key: (drug_id, brand_name, year)
    assert [row[:3] for row in rows] == [(3, "Januvia", 2019), (3, "Januvia", 2021)]
    first = rows[0]
    spending, units, claims, benes, cpu, cpc, cpb, generic, manufacturer = first[3:12]
    assert spending == 3500000.25
    assert units is None
    assert claims == 10000
    assert benes is None
    assert cpc == 350.0
    assert generic == "Sitagliptin Phosphate"
    assert manufacturer == "Merck Sharp & Dohme"


def test_pivot_and_insert_defaults_brand_and_manufacturer():
    cursor = RecordingCursor()

    cms.pivot_and_insert(cursor, 3, [{"Tot_Benes_2023": "50"}], cms_name="METFORMIN HCL")

    (_, params), = cursor.calls
    assert params[:3] == (3, "Unknown", 2023)
    assert params[10:12] == ("METFORMIN HCL", "Unknown")


# --- CMS search strategy ---------------------------------------------------

def _fake_cms(responses):
    """api_get double that answers by URL substring and records the queries."""
    seen = []

    def fake_api_get(url):
        seen.append(url)
        for needle, data in responses.items():
            if needle in url:
                return data
        return []

    return fake_api_get, seen


def test_search_cms_uses_exact_generic_name_first(monkeypatch, no_sleep):
    fake, seen = _fake_cms({"Gnrc_Name]=SEMAGLUTIDE": [{"Gnrc_Name": "SEMAGLUTIDE"}]})
    monkeypatch.setattr(cms, "api_get", fake)

    data, name = cms.search_cms("semaglutide")

    assert name == "SEMAGLUTIDE"
    assert data == [{"Gnrc_Name": "SEMAGLUTIDE"}]
    assert len(seen) == 1


def test_search_cms_falls_back_to_known_salt_names(monkeypatch, no_sleep):
    fake, seen = _fake_cms({"Gnrc_Name]=METFORMIN HYDROCHLORIDE": [{"Gnrc_Name": "METFORMIN HYDROCHLORIDE"}]})
    monkeypatch.setattr(cms, "api_get", fake)

    data, name = cms.search_cms("metformin")

    assert name == "METFORMIN HYDROCHLORIDE"
    assert [u.split("=", 1)[1] for u in seen] == ["METFORMIN", "METFORMIN HCL", "METFORMIN HYDROCHLORIDE"]


def test_search_cms_keyword_fallback_filters_unrelated_rows(monkeypatch, no_sleep):
    keyword_rows = [
        {"Gnrc_Name": "Tirzepatide"},
        {"Gnrc_Name": "Insulin Glargine"},
    ]
    fake, _ = _fake_cms({"keyword=TIRZEPATIDE": keyword_rows})
    monkeypatch.setattr(cms, "api_get", fake)

    data, name = cms.search_cms("tirzepatide")

    assert data == [{"Gnrc_Name": "Tirzepatide"}]
    assert name == "Tirzepatide"


def test_search_cms_returns_none_when_nothing_matches(monkeypatch, no_sleep):
    fake, _ = _fake_cms({})
    monkeypatch.setattr(cms, "api_get", fake)

    assert cms.search_cms("unknownide") == (None, None)


# --- NHS OpenPrescribing ---------------------------------------------------

def test_find_bnf_code_returns_first_chemical_level_code(monkeypatch):
    payload = [
        {"id": "0601", "name": "Drugs used in diabetes"},
        {"id": "0601022B0", "name": "Metformin hydrochloride"},
        {"id": "0601022B0AA", "name": "Metformin 500mg tablets"},
    ]
    monkeypatch.setattr(nhs, "api_get", lambda url: payload)

    assert nhs.find_bnf_code("metformin") == "0601022B0"


def test_find_bnf_code_returns_none_without_usable_codes(monkeypatch):
    monkeypatch.setattr(nhs, "api_get", lambda url: [{"id": "0601", "name": "Drugs used in diabetes"}])
    assert nhs.find_bnf_code("metformin") is None

    monkeypatch.setattr(nhs, "api_get", lambda url: None)
    assert nhs.find_bnf_code("metformin") is None
