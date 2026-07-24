"""legal_pipelines: Celery ingestion pipelines.

Stage modules (mirroring spec section 5 and the pipelines/ directories):
    ingest -> normalize (+ privacy) -> citation_extraction -> versioning -> indexing
"""

from __future__ import annotations

from .app import app

__all__ = ["app"]
