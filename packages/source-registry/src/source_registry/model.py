"""Source registry row model (spec section 13, Phase 1).

One row per candidate legal data source. This is the backbone of the
federal-source audit and the per-state discovery checklist: it captures
coverage, access mechanics, and compliance for each source so connectors can be
prioritized and monitored.
"""

from __future__ import annotations

from enum import StrEnum

from legal_schema.enums import Branch, SourceType
from pydantic import BaseModel, Field


class DataFormat(StrEnum):
    XML = "xml"
    JSON = "json"
    HTML = "html"
    PDF = "pdf"
    CSV = "csv"
    RSS = "rss"
    BULK = "bulk"
    MIXED = "mixed"


class AccessMethod(StrEnum):
    API = "api"
    BULK_DOWNLOAD = "bulk_download"
    RSS = "rss"
    SCRAPING = "scraping"
    MCP = "mcp"


class Priority(StrEnum):
    P0 = "p0"  # MVP-critical
    P1 = "p1"
    P2 = "p2"
    P3 = "p3"


class TestStatus(StrEnum):
    UNTESTED = "untested"
    SAMPLED = "sampled"
    VALIDATED = "validated"
    FAILING = "failing"


class SourceRecord(BaseModel):
    """A single candidate source and everything needed to evaluate it."""

    key: str = Field(description="Stable slug, matches the connector directory name.")
    jurisdiction: str = Field(description="e.g. 'US', 'US-CA'.")
    branch: Branch | None = None
    material_types: list[str] = Field(
        default_factory=list, description="e.g. ['statute', 'opinion']."
    )
    source_name: str

    source_type: SourceType
    api_available: bool = False
    bulk_available: bool = False
    access_methods: list[AccessMethod] = Field(default_factory=list)
    data_formats: list[DataFormat] = Field(default_factory=list)

    date_coverage: str | None = Field(default=None, description="e.g. '1994-present'.")
    update_frequency: str | None = None
    point_in_time_support: bool = False
    stable_identifiers: bool = False
    citation_metadata: bool = False
    full_text_available: bool = False

    rate_limits: str | None = None
    authentication: str | None = Field(default=None, description="e.g. 'api_key', 'none', 'oauth'.")
    cost: str | None = Field(default=None, description="e.g. 'free', 'per_page'.")
    terms_of_use: str | None = None
    redistribution_rights: str | None = None
    privacy_concerns: str | None = None

    historical_completeness: str | None = None
    connector_difficulty: str | None = Field(default=None, description="low | medium | high.")
    priority: Priority = Priority.P2
    test_status: TestStatus = TestStatus.UNTESTED

    base_url: str | None = None
    docs_url: str | None = None
    notes: str | None = None
