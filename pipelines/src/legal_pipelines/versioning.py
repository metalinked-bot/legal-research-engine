"""Versioning stage: maintain point-in-time version chains (spec sections 6 & 3.F).

Never overwrites an existing version. New versions link to the prior one via
``supersedes_document_id`` and carry distinct effective dates so historical and
current law are never conflated.
"""

from __future__ import annotations

from typing import Any

from .app import app


@app.task(name="versioning.record_version")
def record_version(
    citation: str,
    new_document_id: str,
    effective_from: str | None = None,
    responsible_public_law: str | None = None,
) -> dict[str, Any]:
    """Record a new version of a provision without overwriting old ones.

    TODO: look up the current version for ``citation``, set its effective_to,
    set the new version's supersedes_document_id + effective_from, and persist.
    """

    return {
        "citation": citation,
        "new_document_id": new_document_id,
        "effective_from": effective_from,
        "responsible_public_law": responsible_public_law,
        "note": "version chaining requires the Postgres version store",
    }
