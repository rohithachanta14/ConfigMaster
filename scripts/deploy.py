#!/usr/bin/env python3
"""Deploy network device configurations."""

import argparse
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.deployer import Deployer
from core.device import Inventory

DEFAULT_INVENTORY = ROOT / "config" / "devices.yaml"
DEFAULT_STANDARDS = ROOT / "config" / "standards" / "baseline.yaml"
DEFAULT_TEMPLATES = ROOT / "config" / "templates"


def main() -> int:
    parser = argparse.ArgumentParser(description="Deploy network configurations to devices")
    parser.add_argument("--inventory", "-i", default=str(DEFAULT_INVENTORY))
    parser.add_argument("--standards", "-s", default=str(DEFAULT_STANDARDS))
    parser.add_argument("--templates", "-t", default=str(DEFAULT_TEMPLATES))
    parser.add_argument("--device", "-d", help="Deploy to a single device")
    parser.add_argument("--group", "-g", help="Deploy to all devices in a group")
    parser.add_argument("--apply", action="store_true", help="Apply (default is dry-run)")
    parser.add_argument("--change-id", help="Change ticket ID (e.g. CHG-2025-0810)")
    parser.add_argument("--operator", default="netops", help="Deploying operator")
    parser.add_argument("--verbose", "-v", action="store_true")
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s: %(message)s",
    )

    dry_run = not args.apply
    inventory = Inventory(args.inventory)
    deployer = Deployer(
        inventory=inventory,
        templates_dir=args.templates,
        standards_path=args.standards,
        output_dir=ROOT / "output" / "configs",
        audit_log=ROOT / "output" / "audit" / "deployments.jsonl",
    )
    deployer.set_context(change_id=args.change_id, operator=args.operator)

    if args.device:
        device = inventory.get_device(args.device)
        if not device:
            print(f"ERROR: Device '{args.device}' not found")
            return 1
        results = [deployer.deploy_device(device, dry_run=dry_run)]
    elif args.group:
        results = deployer.deploy_group(args.group, dry_run=dry_run)
    else:
        results = deployer.deploy_all(dry_run=dry_run)

    succeeded = failed = 0
    for result in results:
        status = "OK" if result.success else "FAIL"
        mode = "DRY-RUN" if result.dry_run else "APPLIED"
        print(f"[{status}] [{mode}] {result.device} ({result.host}): {result.message}")
        if result.config_path:
            print(f"       Config: {result.config_path}")
        succeeded += result.success
        failed += not result.success

    print(f"\nSummary: {succeeded} succeeded, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
