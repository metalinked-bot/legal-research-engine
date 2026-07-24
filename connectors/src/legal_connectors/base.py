"""The connector interface every legal source must implement (spec section 12).

A connector is responsible for turning one external source into validated
:class:`legal_schema.LegalDocument` objects, and for reporting its own health so
the repository can monitor sources continuously (spec section 13, Phase 6).

The pipeline calls the five lifecycle methods in order:

    discover_updates -> fetch_document -> parse_document
        -> normalize_document -> validate_document
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable, Iterator
from datetime import UTC, datetime
from typing import Any

from legal_schema import LegalDocument
from pydantic import BaseModel, Field
from source_registry import SourceRecord, get_source


class RawDocument(BaseModel):
    """A fetched, not-yet-parsed source payload.

    The raw bytes/text are preserved verbatim (spec section 6: "Preserve original
    source files") and hashed for integrity before any transformation.
    """

    source_id: str
    content_type: str = "application/octet-stream"
    content: bytes | str
    retrieved_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    url: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class ValidationIssue(BaseModel):
    level: str  # "error" | "warning"
    field: str | None = None
    message: str


class ValidationResult(BaseModel):
    ok: bool
    issues: list[ValidationIssue] = Field(default_factory=list)


class HealthReport(BaseModel):
    """Per-connector health snapshot (spec section 13, Phase 6)."""

    connector: str
    reachable: bool
    checked_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    latest_document_at: datetime | None = None
    document_count: int | None = None
    schema_ok: bool = True
    errors: list[str] = Field(default_factory=list)
    notes: str | None = None


class LegalSourceConnector(ABC):
    """Common interface for all source connectors.

    Subclasses set :attr:`source_key` to their registry slug so metadata
    (authority level, license, rate limits) is looked up from the source
    registry rather than duplicated.
    """

    #: Registry slug (matches a key in packages/source-registry/registry.yaml).
    source_key: str = "abstract"

    def __init__(self, *, client: Any | None = None) -> None:
        self.client = client

    @property
    def registry_record(self) -> SourceRecord | None:
        """The registry metadata for this connector's source."""

        return get_source(self.source_key)

    @abstractmethod
    def discover_updates(self, since: datetime | None) -> Iterable[str]:
        """Yield source-specific ids of documents new or changed since ``since``."""

    @abstractmethod
    def fetch_document(self, source_id: str) -> RawDocument:
        """Retrieve one document's raw payload, preserving the original bytes."""

    @abstractmethod
    def parse_document(self, raw_document: RawDocument) -> dict[str, Any]:
        """Parse the raw payload into an intermediate structured dict."""

    @abstractmethod
    def normalize_document(self, parsed_document: dict[str, Any]) -> LegalDocument:
        """Map the parsed structure onto the canonical ``LegalDocument``."""

    def validate_document(self, normalized_document: LegalDocument) -> ValidationResult:
        """Validate a normalized document.

        The base implementation enforces the cross-cutting invariants every
        source must satisfy; subclasses may extend it with source-specific rules.
        """

        issues: list[ValidationIssue] = []
        doc = normalized_document
        if not doc.document_id:
            issues.append(ValidationIssue(level="error", field="document_id", message="required"))
        if not doc.text and not doc.sections:
            issues.append(
                ValidationIssue(level="warning", field="text", message="empty document body")
            )
        if doc.content_hash is None:
            issues.append(
                ValidationIssue(level="warning", field="content_hash", message="missing hash")
            )
        # Historical vs current law must never be conflated.
        if (
            doc.version.effective_from
            and doc.version.effective_to
            and doc.version.effective_from > doc.version.effective_to
        ):
            issues.append(
                ValidationIssue(
                    level="error", field="version", message="effective_from after effective_to"
                )
            )
        return ValidationResult(ok=not any(i.level == "error" for i in issues), issues=issues)

    def health_report(self) -> HealthReport:
        """Return a health snapshot. Subclasses should probe the live source.

        The base stub reports reachability based on registry presence only.
        """

        record = self.registry_record
        return HealthReport(
            connector=self.source_key,
            reachable=record is not None,
            notes="stub health report; override to probe the live source",
        )

    def run(
        self, since: datetime | None = None
    ) -> Iterator[tuple[LegalDocument, ValidationResult]]:
        """Convenience driver that runs the full lifecycle for each update.

        Used by the ingest pipeline; yields (document, validation) pairs.
        """

        for source_id in self.discover_updates(since):
            raw = self.fetch_document(source_id)
            parsed = self.parse_document(raw)
            doc = self.normalize_document(parsed)
            yield doc, self.validate_document(doc)
