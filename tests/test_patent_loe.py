"""Tests for 4_patent_loe/: Orange Book parsing/matching and biologic exclusivity dates."""
from datetime import date

import pytest

from helpers import load_script

orange = load_script("4_patent_loe/phase2b_ingest_orange_book.py")
purple = load_script("4_patent_loe/phase2b_ingest_purple_book.py")


# --- Orange Book -----------------------------------------------------------

@pytest.mark.parametrize(
    "raw, expected",
    [
        ("Jun 21, 2022", date(2022, 6, 21)),
        ("June 21, 2022", date(2022, 6, 21)),
        ("06/21/2022", date(2022, 6, 21)),
        ("2022-06-21", date(2022, 6, 21)),
        (" Dec 5, 2031 ", date(2031, 12, 5)),
        ("Approved Prior to Jan 1, 1982", date(1982, 1, 1)),
        ("", None),
        (None, None),
        (float("nan"), None),
        ("sometime soon", None),
    ],
)
def test_orange_book_parse_date(raw, expected):
    assert orange.parse_date(raw) == expected


@pytest.mark.parametrize(
    "ingredient, expected",
    [
        ("Metformin Hydrochloride", "METFORMIN"),
        ("SITAGLIPTIN PHOSPHATE", "SITAGLIPTIN"),
        ("  semaglutide ", "SEMAGLUTIDE"),
        ("DAPAGLIFLOZIN PROPANEDIOL", "DAPAGLIFLOZIN"),
    ],
)
def test_strip_salts(ingredient, expected):
    assert orange.strip_salts(ingredient) == expected


OUR_DRUGS = [("1", "metformin"), ("2", "sitagliptin"), ("3", "empagliflozin")]


def test_match_drugs_splits_combination_products():
    matched = orange.match_drugs("SITAGLIPTIN PHOSPHATE; METFORMIN HYDROCHLORIDE", OUR_DRUGS)
    assert sorted(matched) == ["1", "2"]


def test_match_drugs_deduplicates_and_handles_missing_values():
    assert orange.match_drugs("METFORMIN HCL; METFORMIN HYDROCHLORIDE", OUR_DRUGS) == ["1"]
    assert orange.match_drugs("LIRAGLUTIDE", OUR_DRUGS) == []
    assert orange.match_drugs(float("nan"), OUR_DRUGS) == []


# --- Purple Book (biologics) -----------------------------------------------

@pytest.mark.parametrize(
    "raw, expected",
    [
        ("20140918", date(2014, 9, 18)),
        (20140918, date(2014, 9, 18)),
        ("2014091", None),
        ("20141399", None),
        (None, None),
    ],
)
def test_purple_book_parse_fda_date(raw, expected):
    assert purple.parse_fda_date(raw) == expected


def test_find_original_approval_uses_first_orig_submission():
    submissions = [
        {"submission_type": "SUPPL", "submission_status_date": "20200101"},
        {"submission_type": "ORIG", "submission_status_date": "20140918"},
        {"submission_type": "ORIG", "submission_status_date": "20990101"},
    ]
    assert purple.find_original_approval(submissions) == date(2014, 9, 18)
    assert purple.find_original_approval([{"submission_type": "SUPPL"}]) is None
    assert purple.find_original_approval([]) is None


def test_bpcia_exclusivity_dates_from_first_licensure():
    approved = date(2014, 9, 18)

    assert purple.add_years(approved, purple.BPCIA_YEARS) == date(2026, 9, 18)
    assert purple.add_years(approved, purple.BPCIA_DATA_EXCLUSIVITY_YEARS) == date(2018, 9, 18)
    # Leap-day approvals land on a leap day again for 4- and 12-year offsets.
    assert purple.add_years(date(2016, 2, 29), purple.BPCIA_YEARS) == date(2028, 2, 29)


def test_add_years_moves_leap_day_to_28_february_in_common_years():
    assert purple.add_years(date(2016, 2, 29), 1) == date(2017, 2, 28)
    # 2100 is not a leap year even though it is divisible by 4.
    assert purple.add_years(date(2096, 2, 29), purple.BPCIA_DATA_EXCLUSIVITY_YEARS) == date(2100, 2, 28)
