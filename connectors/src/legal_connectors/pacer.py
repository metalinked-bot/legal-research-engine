"""PACER connector (stub).

Opt-in, user-initiated federal court records. This connector must NEVER incur
per-page fees without explicit user approval and must NEVER retrieve sealed or
access-restricted material (spec sections 10 & 17). Disabled unless
``PACER_ENABLED`` is set. See connectors/pacer/README.md.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from typing import Any

from legal_schema import LegalDocument

from .base import LegalSourceConnector, RawDocument


class PacerAccessError(RuntimeError):
    """Raised when PACER access is attempted without approval/enablement."""


class PacerConnector(LegalSourceConnector):
    source_key = "pacer"

    def __init__(self, *, client: Any | None = None, enabled: bool = False) -> None:
        super().__init__(client=client)
        self.enabled = enabled

    def _guard(self) -> None:
        if not self.enabled:
            raise PacerAccessError(
                "PACER is opt-in and billed per page. Enable explicitly and obtain "
                "user approval before any retrieval."
            )

    def discover_updates(self, since: datetime | None) -> Iterable[str]:
        # Discovery via the (free) PACER Case Locator is allowed; document
        # retrieval is not, until approved.
        return []

    def fetch_document(self, source_id: str) -> RawDocument:
        self._guard()
        # TODO: retrieve only the specific, user-approved document; reject sealed.
        raise NotImplementedError("pacer fetch not implemented")

    def parse_document(self, raw_document: RawDocument) -> dict[str, Any]:
        raise NotImplementedError("pacer parse not implemented")

    def normalize_document(self, parsed_document: dict[str, Any]) -> LegalDocument:
        raise NotImplementedError("pacer normalize not implemented")
