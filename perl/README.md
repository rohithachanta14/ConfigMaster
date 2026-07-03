# Perl Components

Legacy-compatible Perl modules and CLI tools for ConfigMaster. Used alongside Python for environments where Perl-based device validation was already integrated into campus NetOps workflows.

## Layout

```
perl/
├── bin/
│   ├── cm-validate.pl   # Validate inventory against standards
│   └── cm-deploy.pl   # Batch deploy placeholder / legacy path
├── lib/ConfigMaster/
│   ├── Device.pm
│   ├── Inventory.pm
│   └── Validator.pm
└── cpanfile           # YAML::XS dependency
```

## Setup

```bash
cpanm --installdeps perl/
# or: cpan install YAML::XS
```

## Usage

```bash
# Validate all devices
perl perl/bin/cm-validate.pl --verbose

# Validate single device
perl perl/bin/cm-validate.pl --device sw-core-01

# Legacy deploy dry-run
perl perl/bin/cm-deploy.pl --group core-switches
```

## Relationship to Python

| Capability | Python (authoritative) | Perl |
|------------|------------------------|------|
| Standards validation | `scripts/validate.py` | `cm-validate.pl` |
| Config rendering | `core/deployer.py` | — |
| SSH deployment | `scripts/deploy.py` | placeholder in `cm-deploy.pl` |
| Metrics reporting | `scripts/report.py` | — |

Python handles the full deployment pipeline. Perl provides parallel validation for legacy integration and demonstrates the dual-language stack described in the project scope.
