import pytest
from legal_connectors import CONNECTORS, PacerConnector, get_connector
from legal_connectors.pacer import PacerAccessError


def test_all_connectors_have_registry_records() -> None:
    # Every connector's source_key should resolve in the source registry.
    for key, cls in CONNECTORS.items():
        connector = cls() if cls is not PacerConnector else cls()
        assert connector.registry_record is not None, f"{key} missing registry record"


def test_get_connector() -> None:
    c = get_connector("ecfr")
    assert c is not None
    assert c.source_key == "ecfr"
    assert get_connector("does-not-exist") is None


def test_pacer_guarded_by_default() -> None:
    with pytest.raises(PacerAccessError):
        PacerConnector().fetch_document("anything")
