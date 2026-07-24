"""Citation resolution + quote verification endpoints (spec section 11)."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from ..schemas import (
    CitationResolution,
    QuoteVerifyRequest,
    QuoteVerifyResponse,
)
from ..services import LegalService, get_service

router = APIRouter(prefix="/v1", tags=["citations"])


@router.get("/citations/{citation:path}", response_model=CitationResolution)
def resolve_citation(
    citation: str, service: LegalService = Depends(get_service)
) -> CitationResolution:
    """Deterministically resolve a citation, bypassing semantic search.

    Handles ``18 U.S.C. § 1030``, ``42 CFR 482.13``, ``410 U.S. 113``,
    ``2024 WL ...``, public-law numbers, and docket numbers.
    """

    return service.resolve_citation(citation)


@router.post("/quotes/verify", response_model=QuoteVerifyResponse)
def verify_quote(
    req: QuoteVerifyRequest, service: LegalService = Depends(get_service)
) -> QuoteVerifyResponse:
    """Verify a quotation appears verbatim in the cited source (spec section 7)."""

    verified = service.verify_quote(req.quote, req.document_id, req.pin_cite)
    return QuoteVerifyResponse(
        verified=verified,
        document_id=req.document_id,
        matched_text=None,
        message=(
            None
            if verified
            else "Could not verify against a stored source. The corpus may not be "
            "populated; never rely on an unverified quote."
        ),
    )
