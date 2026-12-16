"""Tests for 3_linking/: sponsor resolution and indication matching."""
import pytest

from helpers import load_script

companies = load_script("3_linking/phase1_company_resolution.py")
trial_links = load_script("3_linking/phase1_trial_indication_linking.py")
drug_links = load_script("3_linking/phase1_drug_indication_linking.py")


# --- Sponsor normalisation and resolution ----------------------------------

@pytest.mark.parametrize(
    "raw, expected",
    [
        ("Pfizer Inc.", "Pfizer"),
        ("Novo Nordisk A/S", "Novo Nordisk"),
        ("  Bayer AG  ", "Bayer"),
        ("Acme Pharmaceuticals, Inc.", "Acme"),
        ("Zealand Pharma", "Zealand Pharma"),
    ],
)
def test_normalize_name_strips_legal_and_industry_suffixes(raw, expected):
    assert companies.normalize_name(raw) == expected


@pytest.mark.parametrize(
    "name, canonical, expected",
    [
        ("Novo Nordisk A/S", "Novo Nordisk", "big_pharma"),
        ("National Institute of Diabetes and Digestive and Kidney Diseases (NIDDK)", None, "government"),
        ("NIH Clinical Center", None, "government"),  # government patterns win over "clinic"
        ("University of Copenhagen", None, "academic"),
        ("Charite University, Berlin, Germany", None, "academic"),
        ("Altimmune, Inc.", "Altimmune", "biotech"),
    ],
)
def test_classify_company(name, canonical, expected):
    assert companies.classify_company(name, canonical) == expected


@pytest.mark.parametrize(
    "name, expected",
    [
        ("St. Francis Hospital", "academic"),        # "nci" inside "Francis"
        ("Nihon University", "academic"),            # "nih" inside "Nihon"
        ("NCI Cancer Therapy Evaluation Program", "government"),
        ("National Institutes of Health Clinical Center (CC)", "government"),
    ],
)
def test_classify_company_matches_acronyms_as_whole_words(name, expected):
    assert companies.classify_company(name) == expected


def test_build_variant_lookup_is_lowercased_and_complete():
    lookup = companies.build_variant_lookup()

    assert lookup["novo nordisk a/s"] == "Novo Nordisk"
    assert lookup["genentech, inc."] == "Roche"
    total_variants = sum(len(v) for v in companies.COMPANY_NORMALIZATION.values())
    assert len(lookup) == total_variants
    assert all(key == key.lower() for key in lookup)


@pytest.mark.parametrize(
    "sponsor, expected",
    [
        ("ELI LILLY AND COMPANY", "Eli Lilly"),           # exact variant, case-insensitive
        ("Amgen Inc", "Amgen"),                           # matches after suffix stripping
        ("Novo Nordisk Pharma GmbH, Germany", "Novo Nordisk"),  # partial match on a variant
        ("Small Startup Therapeutics", None),
    ],
)
def test_resolve_canonical_name(sponsor, expected):
    lookup = companies.build_variant_lookup()
    assert companies.resolve_canonical_name(sponsor, lookup) == expected


# --- Trial condition -> indication -----------------------------------------

@pytest.mark.parametrize(
    "condition, expected",
    [
        ("  t2dm ", ["Type 2 Diabetes Mellitus"]),
        ("Diabetes Mellitus, Type 1", ["Type 1 Diabetes Mellitus"]),
        ("Severe Obesity in Adolescents", ["Obesity"]),
        ("Obesity and Metabolic Syndrome", ["Obesity", "Metabolic Syndrome"]),
        ("Impaired Glucose Tolerance", ["Prediabetes"]),
        ("Hypertension", []),
    ],
)
def test_match_condition_to_indications(condition, expected):
    assert trial_links.match_condition_to_indications(condition) == expected


@pytest.mark.parametrize(
    "condition, expected",
    [
        ("Non-alcoholic steatohepatitis with fibrosis", ["NASH / MASH"]),
        ("Nonalcoholic Steatohepatitis (NASH) in adults", ["NASH / MASH"]),
        ("Non-alcoholic fatty liver disease in obesity", ["Obesity", "Non-alcoholic Fatty Liver Disease"]),
        ("Alcoholic Steatohepatitis", []),
    ],
)
def test_non_alcoholic_wording_is_not_excluded(condition, expected):
    assert trial_links.match_condition_to_indications(condition) == expected


def test_match_condition_respects_exclusions():
    # "Fatty Liver" is a contains-pattern for NAFLD, but alcoholic disease is excluded.
    assert trial_links.match_condition_to_indications("Alcoholic Fatty Liver Disease") == []
    assert trial_links.match_condition_to_indications("Fatty Liver Disease") == [
        "Non-alcoholic Fatty Liver Disease"
    ]


def test_exact_synonyms_match_their_own_indication():
    for indication, rules in trial_links.INDICATION_SYNONYMS.items():
        for synonym in rules["exact"]:
            assert indication in trial_links.match_condition_to_indications(synonym), synonym


# --- ChEMBL MeSH heading -> indication -------------------------------------

def test_match_mesh_to_indication():
    known = {"Type 2 Diabetes Mellitus": 1, "Obesity": 2}

    assert drug_links.match_mesh_to_indication("Diabetes Mellitus, Type 2", known) == "Type 2 Diabetes Mellitus"
    assert drug_links.match_mesh_to_indication("Obesity, Morbid", known) == "Obesity"
    # Recognised keyword, but the indication is not in our table.
    assert drug_links.match_mesh_to_indication("Diabetic Retinopathy", known) is None
    assert drug_links.match_mesh_to_indication("Hypertension", known) is None
