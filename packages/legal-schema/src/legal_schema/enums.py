"""Controlled vocabularies shared across the entire platform.

Keeping these enumerations in one place guarantees connectors, pipelines, the
search index, the API, and the MCP server all speak the same language.
"""

from __future__ import annotations

from enum import StrEnum


class SourceType(StrEnum):
    """Authority classification for a source (spec section 4 hierarchy).

    The system prefers the highest available level and always surfaces the
    status to the user. A trusted mirror must never silently replace an
    available official source.
    """

    OFFICIAL = "official"  # official and current
    OFFICIAL_HISTORICAL = "official_historical"
    OFFICIAL_DOCKET = "official_docket"
    TRUSTED_MIRROR = "trusted_mirror"
    SECONDARY = "secondary"  # secondary or explanatory material


class Branch(StrEnum):
    """Branch of government that produced the document."""

    LEGISLATIVE = "legislative"
    EXECUTIVE = "executive"
    JUDICIAL = "judicial"
    ADMINISTRATIVE = "administrative"


class DocumentType(StrEnum):
    """The kind of legal material a document represents."""

    STATUTE = "statute"
    STATUTE_SECTION = "statute_section"
    REGULATION = "regulation"
    REGULATION_SECTION = "regulation_section"
    CONSTITUTION = "constitution"
    OPINION = "opinion"
    SLIP_OPINION = "slip_opinion"
    BILL = "bill"
    PUBLIC_LAW = "public_law"
    SESSION_LAW = "session_law"
    COMMITTEE_REPORT = "committee_report"
    HEARING = "hearing"
    FEDERAL_REGISTER_NOTICE = "federal_register_notice"
    PROPOSED_RULE = "proposed_rule"
    FINAL_RULE = "final_rule"
    DOCKET = "docket"
    FILING = "filing"
    BRIEF = "brief"
    TRANSCRIPT = "transcript"
    EXHIBIT = "exhibit"
    COURT_RULE = "court_rule"
    AG_OPINION = "ag_opinion"
    EXECUTIVE_ORDER = "executive_order"
    ORDINANCE = "ordinance"
    OTHER = "other"


class CourtLevel(StrEnum):
    """Court hierarchy used by the reranker for authority ordering."""

    SUPREME = "supreme"  # U.S. Supreme Court
    FEDERAL_APPELLATE = "federal_appellate"
    FEDERAL_DISTRICT = "federal_district"
    FEDERAL_BANKRUPTCY = "federal_bankruptcy"
    FEDERAL_SPECIALIZED = "federal_specialized"
    STATE_SUPREME = "state_supreme"
    STATE_APPELLATE = "state_appellate"
    STATE_TRIAL = "state_trial"
    ADMINISTRATIVE = "administrative"
    NOT_APPLICABLE = "not_applicable"


class OpinionPart(StrEnum):
    """Structural part of a judicial opinion (for chunking + filtering)."""

    SYLLABUS = "syllabus"
    MAJORITY = "majority"
    PLURALITY = "plurality"
    CONCURRENCE = "concurrence"
    DISSENT = "dissent"
    PER_CURIAM = "per_curiam"
    FOOTNOTE = "footnote"


class PrecedentialStatus(StrEnum):
    """Whether an opinion is precedential."""

    PUBLISHED = "published"
    UNPUBLISHED = "unpublished"
    PER_CURIAM = "per_curiam"
    UNKNOWN = "unknown"


class TreatmentSignal(StrEnum):
    """Experimental subsequent-history / treatment signals (spec section 4).

    NOTE: This is NOT Shepardizing or KeyCiting. These are heuristic signals
    derived from the citation graph and treatment phrases, and must always be
    presented as experimental and independently verifiable.
    """

    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    UNCERTAIN = "uncertain"
    OVERRULED = "overruled"
    ABROGATED = "abrogated"
    DISTINGUISHED = "distinguished"
    DECLINED_TO_FOLLOW = "declined_to_follow"
    FOLLOWED = "followed"
    QUESTIONED = "questioned"


class ChunkType(StrEnum):
    """Legally meaningful unit of a document (spec section 7)."""

    STATUTE_SECTION = "statute_section"
    STATUTE_SUBSECTION = "statute_subsection"
    REGULATION_SECTION = "regulation_section"
    OPINION_PARAGRAPH = "opinion_paragraph"
    OPINION_SECTION = "opinion_section"
    FOOTNOTE = "footnote"
    SYLLABUS = "syllabus"
    BRIEF_SECTION = "brief_section"
    FILING_EXHIBIT = "filing_exhibit"
    TRANSCRIPT_PAGE = "transcript_page"


class CitationType(StrEnum):
    """Category of a normalized legal citation."""

    USC = "usc"
    CFR = "cfr"
    US_REPORTS = "us_reports"
    FEDERAL_REPORTER = "federal_reporter"
    FEDERAL_SUPPLEMENT = "federal_supplement"
    WESTLAW = "westlaw"
    PUBLIC_LAW = "public_law"
    STATUTES_AT_LARGE = "statutes_at_large"
    FEDERAL_REGISTER = "federal_register"
    DOCKET = "docket"
    STATE_CODE = "state_code"
    STATE_REPORTER = "state_reporter"
    UNKNOWN = "unknown"
