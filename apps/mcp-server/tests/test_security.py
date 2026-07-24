import pytest
from legal_mcp.security import (
    ToolValidationError,
    clamp_limit,
    require_pacer_approval,
    validate_as_of,
    validate_jurisdiction,
)


def test_clamp_limit() -> None:
    assert clamp_limit(1000) <= 25
    assert clamp_limit(None) >= 1


def test_validate_jurisdiction() -> None:
    assert validate_jurisdiction("US") == "US"
    assert validate_jurisdiction("US-9") == "US-9"
    with pytest.raises(ToolValidationError):
        validate_jurisdiction("France")


def test_validate_as_of() -> None:
    assert validate_as_of(None) is None
    assert validate_as_of("2018-01-01") is not None
    with pytest.raises(ToolValidationError):
        validate_as_of("01/01/2018")


def test_pacer_requires_approval_by_default() -> None:
    with pytest.raises(ToolValidationError):
        require_pacer_approval(approved=False)
