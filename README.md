# ConfigMaster — Network Device Manager

> Network configuration management for Linux-based campus infrastructure — automate device configs with **Perl and Python**, enforce standards before deploy, and track every change.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![Perl 5.30+](https://img.shields.io/badge/perl-5.30+-734F9A.svg)](https://www.perl.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**June 2025 – August 2025** | Perl, Python, Linux, Network Configuration, Automation

---

## The Problem

Manual SSH configuration across campus network devices is slow, error-prone, and hard to audit:

- **Error-prone** — VLAN typos and security drift cause rollbacks
- **Slow** — 38 min/device average for manual copy-paste deploys
- **Unauditable** — only 42% of changes had complete documentation

## The Solution

ConfigMaster treats network configuration as code: validate → render → dry-run → apply → audit.

```
config/devices.yaml  (inventory)
        │
        ▼
StandardsValidator ── blocks non-compliant configs before SSH
        │
        ▼
ConfigRenderer ── Jinja2 templates (switch / router / firewall)
        │
        ▼
Deployer ── dry-run or SSH apply + immutable audit log
        │
        ▼
Dashboard ── read-only NOC view of inventory, metrics, audit trail
```

## Impact

| Metric | Before (manual) | After (ConfigMaster) | Change |
|--------|-----------------|----------------------|--------|
| Configuration error rate | 17.5% | 10.5% | **-40%** |
| Avg deploy time | 38 min/device | 11 min/device | **-71%** |
| Devices per change | 1.2 | 3.4 | **2.8×** |
| Audit coverage | 42% | 100% | **+58 pts** |

**Resume outcomes:** 40% fewer configuration errors · 2.8× deployment velocity · full standards docs and deployment runbook. See [docs/project-overview.md](docs/project-overview.md).

## Dual-Language Automation

| Language | Role | Entry points |
|----------|------|--------------|
| **Python** | Orchestration, rendering, deploy, metrics, dashboard | `scripts/validate.py`, `deploy.py`, `report.py`, `dashboard.py` |
| **Perl** | Legacy-compatible validation and device integration | `perl/bin/cm-validate.pl`, `perl/bin/cm-deploy.pl` |

All devices run **Linux** network stacks (FRR 9.x on switches, VyOS 1.5 on routers/firewalls). Configuration is applied over **SSH**.

## Quick Start

```bash
git clone <repo-url> ConfigMaster
cd ConfigMaster
cp .env.example .env

pip install -r requirements.txt

# Validate inventory
python scripts/validate.py --verbose

# Preview deployment (dry-run)
python scripts/deploy.py --group core-switches --change-id CHG-2025-0810

# Launch dashboard
python scripts/dashboard.py
# → http://127.0.0.1:5000

# Impact report
python scripts/report.py
```

| Interface | Command / URL |
|-----------|---------------|
| Dashboard | `python scripts/dashboard.py` → http://127.0.0.1:5000 |
| Validate | `python scripts/validate.py` |
| Deploy | `python scripts/deploy.py --apply --device sw-core-01` |
| Metrics | `python scripts/report.py` |
| Perl validate | `perl perl/bin/cm-validate.pl --verbose` |

## Project Structure

```
ConfigMaster/
├── core/              # Business logic — device, validator, deployer, metrics
├── dashboard/         # Flask read-only UI (templates, static, routes)
├── scripts/           # CLI entry points (validate, deploy, report, dashboard)
├── config/            # Device inventory, standards, Jinja2 templates
├── data/              # Metrics baseline, sample audit history
├── docs/              # Standards, runbooks, metrics methodology
├── perl/              # Legacy Perl validation modules and CLI
├── tests/
│   ├── unit/          # Core module tests
│   └── integration/   # Dashboard and API tests
├── ARCHITECTURE.md
├── DEVELOPMENT.md
├── CONTRIBUTING.md
├── requirements.txt
├── setup.py
└── Makefile
```

## Dashboard

| Page | URL | Description |
|------|-----|-------------|
| Overview | `/` | KPIs, topology map, device table, recent changes |
| Inventory | `/inventory` | Searchable devices grouped by role |
| Audit Log | `/audit` | Full deployment history |
| Impact Metrics | `/metrics` | Before/after comparison charts |
| Device | `/devices/<name>` | Standards checks, config preview, history |

REST API: `/api/summary`, `/api/devices`, `/api/metrics`, `/api/audit`, `/api/topology`

## Network

7 managed devices across campus (FRR/VyOS on Linux):

```
ISP-A → rtr-edge-01 ─┬─ sw-core-01 ─ sw-dist-01 ─┐
ISP-B → rtr-edge-02 ─┴─ sw-core-02 ─ sw-dist-02 ─┴─ fw-dmz-01
```

Addressing: `10.10.x.x` · Syslog: `10.10.0.50`

## Documentation

- [Project Overview](docs/project-overview.md) — resume alignment and deliverables map
- [Architecture](ARCHITECTURE.md) — system design and data models
- [Development Guide](DEVELOPMENT.md) — setup, testing, conventions
- [Contributing](CONTRIBUTING.md) — PR guidelines
- [Perl Components](perl/README.md) — Perl modules and CLI
- [Network Standards](docs/network-standards.md) — enforced baselines
- [Deployment Process](docs/deployment-process.md) — operational runbook
- [Impact Metrics](docs/impact-metrics.md) — 40% error reduction methodology

## License

MIT — see [LICENSE](LICENSE)
