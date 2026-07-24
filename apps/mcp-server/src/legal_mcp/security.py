"""Tool-level safeguards for the MCP server (spec section 10).

The MCP client-host-server architecture separates clients from servers, but the
application still enforces its own authorization and validation:

  * retrieval tools are read-only,
  * no arbitrary SQL or unrestricted URL fetching is exposed,
  * query + result sizes are bounded,
  * source connectors are allowlisted,
  * jurisdiction + date parameters are validated,
  * expensive docket retrieval is rate-limited,
  * PACER retrieval requires explicit approval,
  * sealed / access-restricted material is never returned.
"""

from __future__ import annotations

import re
from datetime import date

from .config import get_settings

# Connectors the MCP surface is allowed to read from.
ALLOWLISTED_SOURCES = {
    "uscode-olrc",
    "govinfo",
    "congress",
    "ecfr",
    "federal-register",
    "regulations-gov",
    "supreme-court",
    "courtlistener",
    "recap",
    "caselaw-access-project",
    "california-legislature",
    "california-courts",
    "california-oal",
}

_JURISDICTION_RE = re.compile(r"^US(-[A-Z0-9]{1,3})?$")
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class ToolValidationError(ValueError):
    """Raised when a tool receives invalid or disallowed parameters."""


def clamp_limit(limit: int | None) -> int:
    """Bound result size to the configured maximum."""

    settings = get_settings()
    if limit is None or limit <= 0:
        return min(10, settings.mcp_max_results)
    return min(limit, settings.mcp_max_results)


def validate_jurisdiction(jurisdiction: str) -> str:
    if not _JURISDICTION_RE.match(jurisdiction):
        raise ToolValidationError(
            f"invalid jurisdiction '{jurisdiction}'; expected 'US' or 'US-XX'"
        )
    return jurisdiction


def validate_as_of(as_of: str | None) -> date | None:
    if as_of is None:
        return None
    if not _ISO_DATE_RE.match(as_of):
        raise ToolValidationError(f"invalid as_of date '{as_of}'; expected YYYY-MM-DD")
    return date.fromisoformat(as_of)


def require_pacer_approval(approved: bool) -> None:
    """Guard PACER-backed tools (spec sections 10 & 17)."""

    settings = get_settings()
    if not settings.pacer_enabled or not approved:
        raise ToolValidationError(
            "PACER retrieval is billed per page and requires explicit user approval. "
            "Set PACER_ENABLED and pass approved=true to proceed."
        )
