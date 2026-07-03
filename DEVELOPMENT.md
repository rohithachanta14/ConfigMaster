# ConfigMaster Development Guide

## Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.10+ | Core engine, dashboard, CLI |
| Perl | 5.30+ | Legacy validation (optional) |
| pip | latest | Python dependencies |

## Setup

```bash
git clone <repo-url> ConfigMaster
cd ConfigMaster
cp .env.example .env

python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux:   source .venv/bin/activate

pip install -r requirements.txt
pip install pytest
```

### Perl (optional)

```bash
cpanm --installdeps perl/
perl perl/bin/cm-validate.pl --verbose
```

## Running Locally

```bash
# Validate all devices
python scripts/validate.py --verbose

# Dry-run deploy (renders configs, no SSH)
python scripts/deploy.py --group core-switches --change-id CHG-DEV-001

# Apply to devices
python scripts/deploy.py --device sw-core-01 --apply --change-id CHG-DEV-001

# Impact metrics report
python scripts/report.py

# Web dashboard
python scripts/dashboard.py
# → http://127.0.0.1:5000
```

## Makefile Shortcuts

```bash
make install      # pip install -r requirements.txt
make validate     # run standards validation
make deploy-dry   # dry-run all devices
make report       # print impact metrics
make dashboard    # start Flask UI
make test         # run pytest
make clean        # remove output/ and caches
```

## Running Tests

```bash
# All tests
pytest tests/ -v

# Unit tests only
pytest tests/unit/ -v

# Integration tests (dashboard)
pytest tests/integration/ -v

# Single file
pytest tests/unit/test_validator.py -v
```

## Project Conventions

### Adding a new device type

1. Add standards rules in `config/standards/baseline.yaml` under `device_types`
2. Create a Jinja2 template in `config/templates/`
3. Add device entries in `config/devices.yaml`
4. Document requirements in `docs/network-standards.md`
5. Add validation tests in `tests/unit/test_validator.py`

### Adding a dashboard page

1. Add route in `dashboard/app.py`
2. Add data method in `dashboard/service.py` if needed
3. Create template in `dashboard/templates/`
4. Add integration test in `tests/integration/test_dashboard.py`

### Audit log format

Each line in `output/audit/deployments.jsonl` is a JSON object:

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

## Environment Variables

See `.env.example`. All paths default relative to project root — no `.env` required for local demo.

## Output Directories

| Path | Contents | Git tracked |
|------|----------|-------------|
| `output/configs/` | Rendered device configs | No (gitignored) |
| `output/audit/` | Live deployment audit log | No (gitignored) |
| `data/sample-audit-history.jsonl` | Demo audit data for dashboard/report | Yes |
