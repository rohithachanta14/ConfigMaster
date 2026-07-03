#!/usr/bin/env python3
"""Generate ConfigMaster deployment impact metrics report."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.metrics import MetricsReporter

DEFAULT_BASELINE = ROOT / "data" / "metrics-baseline.yaml"
DEFAULT_AUDIT = ROOT / "data" / "sample-audit-history.jsonl"


def main() -> int:
    parser = argparse.ArgumentParser(description="ConfigMaster impact metrics report")
    parser.add_argument("--baseline", default=str(DEFAULT_BASELINE))
    parser.add_argument("--audit", default=str(DEFAULT_AUDIT))
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    reporter = MetricsReporter(args.baseline, args.audit)

    if args.json:
        report = reporter.load_baseline_report()
        payload = report.to_dict()
        payload["audit_log"] = reporter.summarize_audit_log()
        print(json.dumps(payload, indent=2))
    else:
        print(reporter.format_report())

    return 0


if __name__ == "__main__":
    sys.exit(main())
