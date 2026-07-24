"""source_registry: catalog of candidate legal data sources."""

from __future__ import annotations

from .model import (
    AccessMethod,
    DataFormat,
    Priority,
    SourceRecord,
    TestStatus,
)
from .registry import get_source, load_registry, sources_for_jurisdiction

__all__ = [
    "AccessMethod",
    "DataFormat",
    "Priority",
    "SourceRecord",
    "TestStatus",
    "get_source",
    "load_registry",
    "sources_for_jurisdiction",
]
