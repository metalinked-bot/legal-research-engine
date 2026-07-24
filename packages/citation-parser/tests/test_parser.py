from citation_parser import extract_citations, resolve_citation
from legal_schema import CitationType


def test_usc_with_subsections() -> None:
    c = resolve_citation("18 U.S.C. § 1030(a)(2)")
    assert c is not None
    assert c.citation_type is CitationType.USC
    assert c.normalized == "18 U.S.C. 1030"
    assert c.pin_cite == "(a)(2)"
    assert c.resource_uri == "law://us/usc/18/1030"


def test_cfr() -> None:
    c = resolve_citation("42 CFR 482.13")
    assert c is not None
    assert c.citation_type is CitationType.CFR
    assert c.normalized == "42 CFR 482.13"
    assert c.resource_uri == "law://us/cfr/42/482.13"


def test_us_reports() -> None:
    c = resolve_citation("410 U.S. 113")
    assert c is not None
    assert c.citation_type is CitationType.US_REPORTS
    assert c.resource_uri == "law://us/case/410-us-113"


def test_public_law() -> None:
    c = resolve_citation("Pub. L. No. 117-58")
    assert c is not None
    assert c.citation_type is CitationType.PUBLIC_LAW
    assert c.resource_uri == "law://us/public-law/117-58"


def test_westlaw() -> None:
    c = resolve_citation("2024 WL 1234567")
    assert c is not None
    assert c.citation_type is CitationType.WESTLAW


def test_extract_multiple() -> None:
    text = "See 18 U.S.C. 1030 and 410 U.S. 113; cf. 89 FR 12345."
    cites = extract_citations(text)
    kinds = {c.citation_type for c in cites}
    assert CitationType.USC in kinds
    assert CitationType.US_REPORTS in kinds
    assert CitationType.FEDERAL_REGISTER in kinds


def test_no_match() -> None:
    assert resolve_citation("this is not a citation") is None
