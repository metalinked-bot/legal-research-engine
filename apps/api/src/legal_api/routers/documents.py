"""Document retrieval, history, citations, and version comparison (spec section 11)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from legal_schema import LegalDocument

from ..config import get_settings
from ..schemas import (
    CitationList,
    CompareRequest,
    CompareResponse,
    DocumentHistory,
    ResponseMeta,
)
from ..services import LegalService, get_service

router = APIRouter(prefix="/v1", tags=["documents"])


def _empty_meta() -> ResponseMeta:
    return ResponseMeta(disclaimer=get_settings().legal_disclaimer)


@router.get("/documents/{document_id}", response_model=LegalDocument)
def get_document(document_id: str, service: LegalService = Depends(get_service)) -> LegalDocument:
    """Fetch a single normalized document by id.

    TODO: load from Postgres. Returns 404 until the corpus is populated.
    """

    raise HTTPException(status_code=404, detail=f"document '{document_id}' not found")


@router.get("/documents/{document_id}/history", response_model=DocumentHistory)
def get_history(document_id: str, service: LegalService = Depends(get_service)) -> DocumentHistory:
    """Return all preserved versions of a provision (spec section 3.F / 6).

    TODO: query the version chain (supersedes/superseded_by).
    """

    return DocumentHistory(document_id=document_id, versions=[])


@router.get("/documents/{document_id}/citations", response_model=CitationList)
def get_citations(document_id: str, service: LegalService = Depends(get_service)) -> CitationList:
    """Return outbound + inbound citations (the citation graph)."""

    return CitationList(document_id=document_id)


@router.post("/compare", response_model=CompareResponse)
def compare_versions(
    req: CompareRequest, service: LegalService = Depends(get_service)
) -> CompareResponse:
    """Side-by-side / redline comparison of two versions (spec section 3.F).

    TODO: load both versions, compute a redline, and attach the responsible
    public law + effective date.
    """

    return CompareResponse(
        citation=req.citation,
        version_a=None,
        version_b=None,
        redline=None,
        responsible_public_law=None,
        effective_date=None,
        meta=_empty_meta(),
    )
