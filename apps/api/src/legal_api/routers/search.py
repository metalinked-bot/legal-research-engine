"""Search + question-answering endpoints (spec section 11)."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from ..schemas import (
    AnswerSection,
    QuestionRequest,
    QuestionResponse,
    ResearchPacket,
    ResearchPacketRequest,
    SearchRequest,
    SearchResponse,
)
from ..services import LegalService, get_service

router = APIRouter(prefix="/v1", tags=["search"])


@router.post("/search", response_model=SearchResponse)
def search(req: SearchRequest, service: LegalService = Depends(get_service)) -> SearchResponse:
    """Hybrid keyword + semantic search with authority-aware reranking."""

    return service.search(req)


@router.post("/questions", response_model=QuestionResponse)
def answer_question(
    req: QuestionRequest, service: LegalService = Depends(get_service)
) -> QuestionResponse:
    """Source-grounded question answering (spec section 8, steps 6-7).

    The model (when configured) receives ONLY retrieved passages + metadata and
    must distinguish governing text, controlling vs persuasive authority, and
    conflicts. Until a corpus + LLM are configured this returns an empty,
    safeguard-compliant answer rather than an ungrounded narrative.
    """

    search_result = service.search(
        SearchRequest(query=req.question, jurisdiction=req.jurisdiction, as_of=req.as_of)
    )
    meta = search_result.meta
    meta.uncertainty = (
        meta.uncertainty
        or "Answer synthesis is not enabled in this deployment; showing retrieved authorities only."
    )
    return QuestionResponse(
        question=req.question,
        issue=None,
        sections=[
            AnswerSection(
                label="retrieved_authorities",
                text="Source-grounded synthesis is disabled; see authorities.",
                authorities=search_result.authorities,
            )
        ],
        citations=search_result.authorities,
        meta=meta,
    )


@router.post("/research-packets", response_model=ResearchPacket)
def build_research_packet(
    req: ResearchPacketRequest, service: LegalService = Depends(get_service)
) -> ResearchPacket:
    """Assemble a structured research packet (spec section 3.G)."""

    search_result = service.search(
        SearchRequest(query=req.question, jurisdiction=req.jurisdiction, as_of=req.as_of)
    )
    return ResearchPacket(
        issue=req.question,
        search_terms=[req.question],
        statutes_and_regulations=[],
        controlling_cases=[],
        persuasive_cases=[],
        quotations=[],
        unresolved_questions=["Corpus not populated; packet assembly is a stub in the scaffold."],
        bibliography=[],
        meta=search_result.meta,
    )
