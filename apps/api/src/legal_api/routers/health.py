"""Health + source-status endpoints."""

from __future__ import annotations

from fastapi import APIRouter
from legal_connectors import CONNECTORS, get_connector
from source_registry import load_registry

router = APIRouter(tags=["health"])


@router.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/v1/sources")
def list_sources() -> list[dict[str, object]]:
    """List catalogued sources and their authority level (spec section 4)."""

    return [
        {
            "key": r.key,
            "jurisdiction": r.jurisdiction,
            "source_name": r.source_name,
            "source_type": r.source_type.value,
            "priority": r.priority.value,
            "test_status": r.test_status.value,
            "has_connector": r.key in CONNECTORS,
        }
        for r in load_registry()
    ]


@router.get("/v1/sources/health")
def sources_health() -> list[dict[str, object]]:
    """Per-connector health reports (spec section 13, Phase 6)."""

    reports = []
    for key in CONNECTORS:
        connector = get_connector(key)
        if connector is None:
            continue
        reports.append(connector.health_report().model_dump(mode="json"))
    return reports
