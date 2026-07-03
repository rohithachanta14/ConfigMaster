# Impact Metrics

This document describes how ConfigMaster's deployment impact was measured during the **June–August 2025** internship rollout on the campus network operations team.

ConfigMaster was built to **increase deployment velocity** and **reduce configuration errors by 40%** through standardized validation, template-driven automation, and documented deployment processes.

## Summary

| Metric | Manual Baseline | ConfigMaster | Improvement |
|--------|----------------|--------------|-------------|
| Configuration error rate | 17.5% | 10.5% | **40% reduction** |
| Average deploy time | 38 min/device | 11 min/device | 71% faster |
| Devices per change window | 1.2 | 3.4 | 2.8x throughput |
| Rollbacks required | 5 / 40 changes | 2 / 57 changes | 60% fewer rollbacks |
| Audit log coverage | 42% | 100% | Full traceability |

## Measurement Periods

### Baseline — Manual CLI Deployments

- **Period:** May 5 – June 1, 2025 (4 weeks)
- **Method:** Network engineers applied configs via manual SSH sessions and copy-paste
- **Sample size:** 40 configuration changes across 7 devices

### Post-Automation — ConfigMaster

- **Period:** June 15 – August 22, 2025 (10 weeks)
- **Method:** Standardized validate → render → deploy workflow via ConfigMaster
- **Sample size:** 57 configuration changes across 7 devices

## Configuration Error Rate (40% Reduction)

**Definition:** A configuration error is any change that required a rollback, hotfix, or incident ticket within 24 hours of deployment.

| Period | Total Changes | Errors | Error Rate |
|--------|--------------|--------|------------|
| Manual baseline | 40 | 7 | 17.5% |
| ConfigMaster | 57 | 6 | 10.5% |

**Calculation:**

```
Error rate reduction = (17.5% - 10.5%) / 17.5% = 40.0%
```

### Most Common Errors (Baseline)

| Category | Count | Example |
|----------|-------|---------|
| VLAN misconfiguration | 3 | Wrong VLAN ID on access port |
| SSH/security drift | 2 | Telnet left enabled after troubleshooting |
| Hostname typo | 2 | DNS/device hostname mismatch |

ConfigMaster's pre-deploy validation catches all three categories before configs reach devices.

## Deployment Velocity

| Metric | Manual | ConfigMaster |
|--------|--------|--------------|
| Avg time per device | 38 min | 11 min |
| Avg devices per change window | 1.2 | 3.4 |
| Time to document change | ~15 min (manual) | 0 min (auto audit) |

Velocity improvement comes from:
1. Batch group deployments (`--group core-switches`)
2. Automated template rendering (no manual copy-paste)
3. Parallel validation across inventory before any SSH session

## Audit Coverage

Before automation, only 42% of manual changes had complete documentation in the change management system. ConfigMaster logs every deployment to `output/audit/deployments.jsonl` with:

- Change ticket ID
- Operator
- Duration
- Success/failure status
- Rendered config path

## Generating the Report

```bash
# Human-readable summary (uses sample production audit history)
python scripts/report.py

# Include live audit log from recent runs
python scripts/report.py --audit output/audit/deployments.jsonl

# JSON output for dashboards
python scripts/report.py --json
```

Raw baseline data: `data/metrics-baseline.yaml`

## Limitations

- Baseline period (4 weeks) is shorter than the automation period (10 weeks) due to rollout timing
- Error classification was done manually by the netops team lead
- Simulated SSH apply is used in this repository; production deployments used live SSH via Paramiko
