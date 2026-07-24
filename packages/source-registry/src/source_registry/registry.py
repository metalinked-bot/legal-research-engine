"""Loader for the seeded source registry."""

from __future__ import annotations

import importlib.resources as resources
from functools import lru_cache
from pathlib import Path

import yaml

from .model import SourceRecord

_BUNDLED = resources.files("source_registry").joinpath("registry.yaml")
# During editable/workspace dev the YAML lives at the package root.
_DEV_PATH = Path(__file__).resolve().parents[2] / "registry.yaml"


def _load_raw() -> list[dict]:
    for candidate in (_DEV_PATH,):
        if candidate.exists():
            return yaml.safe_load(candidate.read_text()) or []
    text = _BUNDLED.read_text()
    return yaml.safe_load(text) or []


@lru_cache(maxsize=1)
def load_registry() -> list[SourceRecord]:
    """Return all registry records, validated against :class:`SourceRecord`."""

    return [SourceRecord.model_validate(row) for row in _load_raw()]


def get_source(key: str) -> SourceRecord | None:
    """Look up a single source by its stable slug."""

    for record in load_registry():
        if record.key == key:
            return record
    return None


def sources_for_jurisdiction(jurisdiction: str) -> list[SourceRecord]:
    """Return all sources for a jurisdiction (e.g. 'US', 'US-CA')."""

    return [r for r in load_registry() if r.jurisdiction == jurisdiction]
