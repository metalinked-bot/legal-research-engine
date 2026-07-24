"""Regular expressions for common U.S. legal citation formats.

These cover the high-frequency federal patterns needed for deterministic
citation resolution (spec section 8, step 3). Edge cases (parallel cites,
short forms, id./supra, string cites) are intentionally left as TODOs -- the
goal is reliable resolution of the common forms first.
"""

from __future__ import annotations

import re

# 18 U.S.C. § 1030(a)(2)  /  18 USC 1030
USC = re.compile(
    r"(?P<title>\d+)\s*U\.?\s*S\.?\s*C\.?\s*(?:§+|sec(?:tion)?\.?|s\.)?\s*"
    r"(?P<section>\d+[A-Za-z]?)"
    r"(?P<subsections>(?:\s*\([A-Za-z0-9]+\))*)",
    re.IGNORECASE,
)

# 42 CFR 482.13  /  29 C.F.R. § 1604.11(a)
CFR = re.compile(
    r"(?P<title>\d+)\s*C\.?\s*F\.?\s*R\.?\s*(?:§+|part|pt\.?|sec(?:tion)?\.?)?\s*"
    r"(?P<part>\d+)(?:\.(?P<section>\d+))?"
    r"(?P<subsections>(?:\s*\([A-Za-z0-9]+\))*)",
    re.IGNORECASE,
)

# 410 U.S. 113, 164  (volume, reporter, page, optional pin cite)
US_REPORTS = re.compile(
    r"(?P<volume>\d+)\s+U\.?\s*S\.?\s+(?P<page>\d+)(?:\s*,\s*(?P<pin>\d+))?",
    re.IGNORECASE,
)

# 593 F.3d 1029  /  921 F. Supp. 2d 1  (federal reporters)
FEDERAL_REPORTER = re.compile(
    r"(?P<volume>\d+)\s+F\.?\s*(?P<series>4th|3d|2d|Supp\.?\s*(?:3d|2d)?|App\.?x?)?\s+"
    r"(?P<page>\d+)(?:\s*,\s*(?P<pin>\d+))?",
    re.IGNORECASE,
)

# 2024 WL 1234567  (Westlaw)
WESTLAW = re.compile(r"(?P<year>\d{4})\s+WL\s+(?P<number>\d+)", re.IGNORECASE)

# Pub. L. No. 117-58  /  Public Law 117-58
PUBLIC_LAW = re.compile(
    r"Pub(?:lic)?\.?\s*L(?:aw)?\.?\s*(?:No\.?)?\s*(?P<congress>\d+)[-–](?P<law>\d+)",
    re.IGNORECASE,
)

# 135 Stat. 429  (Statutes at Large)
STATUTES_AT_LARGE = re.compile(
    r"(?P<volume>\d+)\s+Stat\.?\s+(?P<page>\d+)",
    re.IGNORECASE,
)

# 89 FR 12345  /  89 Fed. Reg. 12,345
FEDERAL_REGISTER = re.compile(
    r"(?P<volume>\d+)\s+(?:FR|Fed\.?\s*Reg\.?)\s+(?P<page>[\d,]+)",
    re.IGNORECASE,
)

# 1:21-cv-01234  /  21-cv-01234  (federal docket numbers)
DOCKET = re.compile(
    r"(?:(?P<office>\d+):)?(?P<year>\d{2})-(?P<type>cv|cr|mc|md|bk)-(?P<number>\d+)",
    re.IGNORECASE,
)
