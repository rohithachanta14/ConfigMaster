# Deployment Process

This document describes the ConfigMaster deployment workflow for pushing network configurations to **Linux-based network infrastructure** (FRR/VyOS devices managed via SSH).

Standardizing this process increased deployment velocity (2.8× more devices per change window) and reduced configuration errors by 40% compared to manual CLI workflows. See [impact-metrics.md](impact-metrics.md).

## Overview

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐    ┌──────────────┐
│  Validate   │───▶│   Render     │───▶│  Dry-Run    │───▶│    Apply     │
│  Inventory  │    │  Templates   │    │  Preview    │    │  via SSH     │
└─────────────┘    └──────────────┘    └─────────────┘    └──────────────┘
                                                                  │
                                                                  ▼
                                                           ┌──────────────┐
                                                           │ Post-Deploy  │
                                                           │  Validation  │
                                                           └──────────────┘
```

## Prerequisites

1. Python 3.10+ with dependencies installed (`pip install -r requirements.txt`)
2. Perl 5.30+ with `YAML::XS` for legacy validation scripts
3. SSH key-based access to target devices
4. Device inventory updated in `config/devices.yaml`

## Step 1: Validate Inventory

Before any deployment, validate all devices against network standards:

```bash
# Python validator (full standards check)
python scripts/validate.py --verbose

# Perl validator (legacy device integration)
perl perl/bin/cm-validate.pl --verbose
```

Resolve all **ERROR** level violations before proceeding. **WARN** level items should be reviewed but do not block deployment.

## Step 2: Render and Preview (Dry-Run)

Generate configuration files without applying them:

```bash
# Single device
python scripts/deploy.py --device sw-core-01 --dry-run

# Entire group
python scripts/deploy.py --group core-switches --dry-run

# All devices
python scripts/deploy.py --dry-run
```

Review rendered configs in `output/configs/`:

```bash
cat output/configs/sw-core-01.cfg
```

## Step 3: Apply Configuration

Once dry-run output is approved, apply to devices:

```bash
# Single device
python scripts/deploy.py --device sw-core-01 --apply

# Group deployment
python scripts/deploy.py --group distribution-switches --apply
```

> **Note:** Deployments run validation again before applying. Failed validation blocks the push.

## Step 4: Post-Deployment Validation

After applying, verify the device is reachable and config is active:

```bash
# Re-validate inventory (confirms vars still compliant)
python scripts/validate.py

# Check audit log
cat output/audit/deployments.jsonl

# Or use the read-only dashboard
python scripts/dashboard.py
```

## Rollback Procedure

1. Locate the previous config in `output/configs/` (timestamped backups in production)
2. Re-deploy the previous configuration:

```bash
python scripts/deploy.py --device sw-core-01 --apply
```

3. Document the rollback in the change management system

## Batch Deployment Schedule

| Group | Maintenance Window | Frequency |
|-------|-------------------|-----------|
| core-switches | Sunday 02:00–04:00 UTC | Monthly |
| distribution-switches | Sunday 04:00–06:00 UTC | Monthly |
| edge-routers | Saturday 22:00–00:00 UTC | Quarterly |
| firewalls | Saturday 00:00–02:00 UTC | Quarterly |

## Audit Trail

Every deployment is logged to `output/audit/deployments.jsonl`:

```json
{
  "device": "sw-core-01",
  "host": "10.10.1.11",
  "success": true,
  "dry_run": false,
  "change_id": "CHG-2025-0810",
  "operator": "netops",
  "duration_seconds": 542,
  "config_path": "output/configs/sw-core-01.cfg",
  "message": "Configuration applied to 10.10.1.11",
  "timestamp": "2025-08-10T02:08:44+00:00"
}
```

## Error Handling

| Error | Action |
|-------|--------|
| Validation failure | Fix device vars in `config/devices.yaml`, re-validate |
| SSH connection timeout | Verify device reachability, check firewall rules |
| Template render error | Check Jinja2 syntax in `config/templates/` |
| Security violation | Review rendered config against `docs/network-standards.md` |

## Impact Metrics

ConfigMaster was measured over a 10-week production rollout (June–August 2025). Full methodology is in [impact-metrics.md](impact-metrics.md).

| Result | Value |
|--------|-------|
| Configuration error reduction | **40%** (17.5% → 10.5%) |
| Deployment time per device | **71% faster** (38 min → 11 min) |
| Batch deployment throughput | **2.8x** more devices per change |
| Audit coverage | **100%** (up from 42%) |

```bash
python scripts/report.py
```
