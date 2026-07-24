"""legal_connectors: source connectors + a registry of available connectors.

Each connector implements :class:`base.LegalSourceConnector`. The
``CONNECTORS`` mapping lets the ingest pipeline and health-check jobs discover
connectors by their registry slug.
"""

from __future__ import annotations

from .base import (
    HealthReport,
    LegalSourceConnector,
    RawDocument,
    ValidationIssue,
    ValidationResult,
)
from .california import (
    CaliforniaCourtsConnector,
    CaliforniaLegislatureConnector,
)
from .congress import CongressConnector
from .courtlistener import CourtListenerConnector
from .ecfr import EcfrConnector
from .federal_register import FederalRegisterConnector
from .govinfo import GovInfoConnector
from .pacer import PacerConnector
from .recap import RecapConnector
from .regulations_gov import RegulationsGovConnector
from .supreme_court import SupremeCourtConnector
from .uscode_olrc import UsCodeOlrcConnector

CONNECTORS: dict[str, type[LegalSourceConnector]] = {
    UsCodeOlrcConnector.source_key: UsCodeOlrcConnector,
    GovInfoConnector.source_key: GovInfoConnector,
    CongressConnector.source_key: CongressConnector,
    EcfrConnector.source_key: EcfrConnector,
    FederalRegisterConnector.source_key: FederalRegisterConnector,
    RegulationsGovConnector.source_key: RegulationsGovConnector,
    SupremeCourtConnector.source_key: SupremeCourtConnector,
    CourtListenerConnector.source_key: CourtListenerConnector,
    RecapConnector.source_key: RecapConnector,
    PacerConnector.source_key: PacerConnector,
    CaliforniaLegislatureConnector.source_key: CaliforniaLegislatureConnector,
    CaliforniaCourtsConnector.source_key: CaliforniaCourtsConnector,
}


def get_connector(source_key: str) -> LegalSourceConnector | None:
    """Instantiate a connector by its registry slug, or return None."""

    cls = CONNECTORS.get(source_key)
    return cls() if cls else None


__all__ = [
    "CONNECTORS",
    "CaliforniaCourtsConnector",
    "CaliforniaLegislatureConnector",
    "CongressConnector",
    "CourtListenerConnector",
    "EcfrConnector",
    "FederalRegisterConnector",
    "GovInfoConnector",
    "HealthReport",
    "LegalSourceConnector",
    "PacerConnector",
    "RawDocument",
    "RecapConnector",
    "RegulationsGovConnector",
    "SupremeCourtConnector",
    "UsCodeOlrcConnector",
    "ValidationIssue",
    "ValidationResult",
    "get_connector",
]
