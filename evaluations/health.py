"""Connector health report runner (spec section 13, Phase 6).

Invoked by the scheduled CI job. Prints a JSON health report per connector and
exits non-zero if any connector is unreachable, so source outages surface early.
"""

from __future__ import annotations

import json
import sys

from legal_connectors import CONNECTORS, get_connector


def main() -> int:
    reports = []
    for key in CONNECTORS:
        connector = get_connector(key)
        if connector is None:
            continue
        reports.append(connector.health_report().model_dump(mode="json"))

    print(json.dumps(reports, indent=2, default=str))
    unreachable = [r["connector"] for r in reports if not r["reachable"]]
    if unreachable:
        print(f"UNREACHABLE: {unreachable}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
