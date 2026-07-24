"""Privacy scanning hook (spec section 5 & section 13, Phase 5).

Court filings require privacy controls even when publicly accessible. This hook
detects likely sensitive information so the normalization stage can flag or
redact before indexing. It is intentionally conservative and heuristic; a real
deployment should combine these patterns with an NER model and human review.
"""

from __future__ import annotations

import re

from pydantic import BaseModel, Field

# High-precision patterns for obviously sensitive tokens.
_SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
_CREDIT_CARD = re.compile(r"\b(?:\d[ -]*?){13,16}\b")
_DOB = re.compile(r"\b(0[1-9]|1[0-2])/(0[1-9]|[12]\d|3[01])/(19|20)\d{2}\b")
_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
_PHONE = re.compile(r"\b\(?\d{3}\)?[ .-]?\d{3}[ .-]?\d{4}\b")


class PrivacyFinding(BaseModel):
    kind: str
    span: tuple[int, int]
    excerpt: str


class PrivacyScanResult(BaseModel):
    has_sensitive: bool
    findings: list[PrivacyFinding] = Field(default_factory=list)


def scan_text(text: str) -> PrivacyScanResult:
    """Scan text for likely PII. Returns findings with character spans.

    TODO: add name/address detection (NER), minors' names, and financial-account
    numbers beyond card patterns; wire in a review queue for court filings.
    """

    findings: list[PrivacyFinding] = []
    for kind, pattern in (
        ("ssn", _SSN),
        ("credit_card", _CREDIT_CARD),
        ("date_of_birth", _DOB),
        ("email", _EMAIL),
        ("phone", _PHONE),
    ):
        for m in pattern.finditer(text):
            findings.append(
                PrivacyFinding(kind=kind, span=(m.start(), m.end()), excerpt=m.group(0))
            )
    return PrivacyScanResult(has_sensitive=bool(findings), findings=findings)


def redact(text: str, result: PrivacyScanResult) -> str:
    """Return a copy of ``text`` with findings masked."""

    redacted = text
    for finding in sorted(result.findings, key=lambda f: f.span[0], reverse=True):
        start, end = finding.span
        redacted = redacted[:start] + f"[REDACTED:{finding.kind}]" + redacted[end:]
    return redacted
