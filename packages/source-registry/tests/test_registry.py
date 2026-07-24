from source_registry import get_source, load_registry, sources_for_jurisdiction


def test_registry_loads_and_validates() -> None:
    records = load_registry()
    assert len(records) >= 13
    keys = {r.key for r in records}
    # A few MVP-critical federal sources must be present.
    for expected in {"uscode-olrc", "ecfr", "supreme-court", "courtlistener", "govinfo"}:
        assert expected in keys


def test_california_present() -> None:
    ca = sources_for_jurisdiction("US-CA")
    assert any(r.key == "california-legislature" for r in ca)


def test_pacer_is_opt_in_per_page() -> None:
    pacer = get_source("pacer")
    assert pacer is not None
    assert pacer.cost == "per_page"
