# ConfigMaster Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│              CAMPUS NETWORK (Linux / FRR / VyOS)             │
│  sw-core-01 ── sw-core-02 ── rtr-edge-01 ── fw-dmz-01      │
└─────────┬───────────────────────────────────────────────────┘
          │ SSH (Paramiko) — production apply path
          ▼
┌─────────────────────────────────────────────────────────────┐
│                   CONFIGMASTER PLATFORM                      │
│                                                              │
│  config/devices.yaml          ← device inventory             │
│  config/standards/baseline.yaml ← enforced standards         │
│  config/templates/*.j2        ← Jinja2 config templates      │
│            │                                                 │
│            ▼                                                 │
│  CLI (scripts/)                                              │
│  ├── validate.py  ── pre-deploy standards check (Python)    │
│  ├── deploy.py    ── render → validate → apply/dry-run      │
│  ├── report.py    ── impact metrics (40% error reduction)   │
│  └── dashboard.py ── launch Flask UI                         │
│                                                              │
│  perl/bin/                                                   │
│  ├── cm-validate.pl ── parallel standards check (Perl)      │
│  └── cm-deploy.pl   ── legacy batch deploy path              │
│            │                                                 │
│            ▼                                                 │
│  core/                                                       │
│  ├── device.py      ── Inventory, Device models              │
│  ├── validator.py   ── StandardsValidator                    │
│  ├── deployer.py    ── ConfigRenderer, Deployer              │
│  └── metrics.py     ── MetricsReporter, ImpactReport         │
│            │                                                 │
│            ▼                                                 │
│  output/                                                     │
│  ├── configs/       ── rendered .cfg files                   │
│  └── audit/         ── deployments.jsonl (immutable log)    │
│                                                              │
│  dashboard/ (Flask — read-only)                              │
│  ├── app.py         ── routes: /, /inventory, /audit, …    │
│  ├── service.py     ── DashboardService (aggregates core)    │
│  ├── templates/     ── HTML views                            │
│  └── static/        ── CSS, JS                               │
│                                                              │
│  perl/                                                       │
│  └── bin/cm-validate.pl ── legacy device validation         │
└─────────────────────────────────────────────────────────────┘
```

## Deployment Pipeline

```
Inventory YAML
      │
      ▼
StandardsValidator.validate_device()
      │  (blocks deploy on ERROR)
      ▼
ConfigRenderer.render()  ← Jinja2 template + device vars
      │
      ▼
StandardsValidator.validate_rendered_config()
      │  (SSH, telnet, snmp security checks)
      ▼
Dry-run: write output/configs/{device}.cfg
Apply:   SSH push via Deployer._apply_config()
      │
      ▼
Audit log append (JSONL)
```

## Data Models

### Device (`core/device.py`)
Represents a managed network device. Loaded from `config/devices.yaml`.

| Field | Description |
|-------|-------------|
| `name` | Hostname (e.g. `sw-core-01`) |
| `host` | Management IP |
| `type` | `switch`, `router`, or `firewall` |
| `group` | Deployment group for batch operations |
| `template` | Jinja2 template filename |
| `vars` | Device-specific template variables |
| `site`, `platform`, `role` | Optional metadata |

### ValidationResult (`core/validator.py`)
Per-device standards check. `passed=False` blocks deployment.

### DeploymentResult (`core/deployer.py`)
Outcome of a single deploy attempt. Written to audit log as JSON.

### ImpactReport (`core/metrics.py`)
Before/after metrics comparing manual baseline vs. automated rollout.

## Directory Layout

```
ConfigMaster/
├── core/           # Business logic (Python package)
├── dashboard/      # Flask read-only UI
├── scripts/        # CLI entry points
├── config/         # Inventory, standards, templates
├── data/           # Metrics baseline, sample audit history
├── docs/           # Runbooks and standards documentation
├── perl/           # Legacy Perl validation tools
├── tests/
│   ├── unit/       # core module tests
│   └── integration/# dashboard and API tests
├── output/         # Generated configs and live audit log (gitignored)
├── ARCHITECTURE.md
├── DEVELOPMENT.md
├── CONTRIBUTING.md
└── README.md
```

## Dashboard Routes

| Route | Type | Description |
|-------|------|-------------|
| `GET /` | HTML | Overview — KPIs, topology, devices, recent audit |
| `GET /inventory` | HTML | Searchable device inventory by group |
| `GET /audit` | HTML | Full deployment audit log |
| `GET /metrics` | HTML | Before/after impact charts |
| `GET /devices/<name>` | HTML | Device detail with config preview |
| `GET /api/summary` | JSON | Dashboard summary stats |
| `GET /api/devices` | JSON | All devices with compliance status |
| `GET /api/metrics` | JSON | Impact metrics payload |
| `GET /api/audit` | JSON | Audit log entries |
| `GET /api/topology` | JSON | Network topology graph |

## Perl Integration

Perl modules in `perl/lib/ConfigMaster/` mirror core validation logic for environments where legacy device checks must run outside Python. The Python validator is authoritative for deployments.
