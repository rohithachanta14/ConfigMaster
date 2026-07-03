#!/usr/bin/env python3
"""Validate device inventory against network standards."""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.device import Inventory
from core.validator import StandardsValidator

DEFAULT_INVENTORY = ROOT / "config" / "devices.yaml"
DEFAULT_STANDARDS = ROOT / "config" / "standards" / "baseline.yaml"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate network device inventory against standards"
    )
    parser.add_argument(
        "--inventory", "-i", default=str(DEFAULT_INVENTORY), help="Device inventory YAML"
    )
    parser.add_argument(
        "--standards", "-s", default=str(DEFAULT_STANDARDS), help="Standards baseline YAML"
    )
    parser.add_argument("--device", "-d", help="Validate a single device by name")
    parser.add_argument("--verbose", "-v", action="store_true", help="Show warnings")
    args = parser.parse_args()

    inventory = Inventory(args.inventory)
    validator = StandardsValidator(args.standards)

    if args.device:
        device = inventory.get_device(args.device)
        if not device:
            print(f"ERROR: Device '{args.device}' not found in inventory")
            return 1
        results = [validator.validate_device(device)]
    else:
        results = validator.validate_inventory(inventory)

    passed = failed = warned = 0
    for result in results:
        if result.passed:
            passed += 1
            print(f"[PASS] {result.device}")
        else:
            failed += 1
            print(str(result))

        if args.verbose:
            for warn in result.warnings:
                print(f"  WARN: {warn}")
                warned += 1

    print(f"\nSummary: {passed} passed, {failed} failed, {warned} warnings")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
