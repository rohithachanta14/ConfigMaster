# Contributing to ConfigMaster

## Getting Started

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-change`
3. Follow the setup in [DEVELOPMENT.md](DEVELOPMENT.md)
4. Make your changes
5. Run tests: `pytest tests/ -v`
6. Submit a pull request

## Code Style

- Python 3.10+ with type hints on public functions
- Match existing module structure: business logic in `core/`, UI in `dashboard/`, CLIs in `scripts/`
- No unrelated refactors in the same PR as a feature fix
- Perl modules follow existing `ConfigMaster::` namespace conventions

## Pull Request Checklist

- [ ] `pytest tests/ -v` passes
- [ ] `python scripts/validate.py` passes on all devices
- [ ] New features have tests in `tests/unit/` or `tests/integration/`
- [ ] Documentation updated if behavior or structure changes
- [ ] No secrets committed (`.env`, SSH keys, credentials)

## Reporting Issues

Include:
- Python version (`python --version`)
- Command run and full output
- Relevant device name or change ID from audit log

## Documentation

| Doc | When to update |
|-----|----------------|
| `README.md` | New features, setup changes |
| `ARCHITECTURE.md` | Structural or pipeline changes |
| `DEVELOPMENT.md` | Dev workflow, test, or env changes |
| `docs/network-standards.md` | Standards policy changes |
| `docs/deployment-process.md` | Operational runbook changes |
| `docs/impact-metrics.md` | Metrics methodology changes |
