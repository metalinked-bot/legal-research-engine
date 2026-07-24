"""Celery application for ingestion pipelines.

Run a worker with:  celery -A legal_pipelines.app worker -l info

The task graph mirrors spec section 5:
    ingest -> normalize (+ privacy scan) -> citation-extraction -> versioning -> indexing
"""

from __future__ import annotations

import os

from celery import Celery

app = Celery(
    "legal_pipelines",
    broker=os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/1"),
    backend=os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/2"),
)

app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_track_started=True,
    timezone="UTC",
)

# Ensure task modules are imported so Celery registers them.
app.autodiscover_tasks(
    [
        "legal_pipelines.ingest",
        "legal_pipelines.normalize",
        "legal_pipelines.citation_extraction",
        "legal_pipelines.versioning",
        "legal_pipelines.indexing",
    ]
)
