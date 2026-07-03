"""Deployment impact metrics and reporting."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass
class PeriodMetrics:
    label: str
    start: str
    end: str
    total_deployments: int
    successful: int
    failed: int
    rollbacks: int
    error_rate_percent: float
    avg_deploy_time_minutes: float
    audit_coverage_percent: float

    @property
    def success_rate_percent(self) -> float:
        if self.total_deployments == 0:
            return 0.0
        return round(self.successful / self.total_deployments * 100, 1)


@dataclass
class ImpactReport:
    baseline: PeriodMetrics
    automated: PeriodMetrics
    error_rate_reduction_percent: float
    deploy_time_reduction_percent: float
    velocity_multiplier: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "baseline": {
                "period": self.baseline.label,
                "deployments": self.baseline.total_deployments,
                "error_rate_percent": self.baseline.error_rate_percent,
                "avg_deploy_time_minutes": self.baseline.avg_deploy_time_minutes,
                "audit_coverage_percent": self.baseline.audit_coverage_percent,
            },
            "automated": {
                "period": self.automated.label,
                "deployments": self.automated.total_deployments,
                "error_rate_percent": self.automated.error_rate_percent,
                "avg_deploy_time_minutes": self.automated.avg_deploy_time_minutes,
                "audit_coverage_percent": self.automated.audit_coverage_percent,
            },
            "improvements": {
                "error_rate_reduction_percent": self.error_rate_reduction_percent,
                "deploy_time_reduction_percent": self.deploy_time_reduction_percent,
                "velocity_multiplier": self.velocity_multiplier,
            },
        }


class MetricsReporter:
    """Loads baseline data and audit logs to produce impact reports."""

    def __init__(self, baseline_path: str | Path, audit_log: str | Path | None = None):
        self.baseline_path = Path(baseline_path)
        self.audit_log = Path(audit_log) if audit_log else None
        with open(self.baseline_path, encoding="utf-8") as f:
            self._data = yaml.safe_load(f)

    def load_baseline_report(self) -> ImpactReport:
        pre = self._data
        post = pre["post_automation"]
        improvements = post["improvements"]

        baseline = PeriodMetrics(
            label=pre["period"]["label"],
            start=pre["period"]["start"],
            end=pre["period"]["end"],
            total_deployments=pre["deployments"]["total"],
            successful=pre["deployments"]["successful"],
            failed=pre["deployments"]["failed"],
            rollbacks=pre["deployments"]["rollbacks_required"],
            error_rate_percent=pre["error_rate_percent"],
            avg_deploy_time_minutes=pre["avg_deploy_time_minutes"],
            audit_coverage_percent=pre["audit_coverage_percent"],
        )

        automated = PeriodMetrics(
            label=post["period"]["label"],
            start=post["period"]["start"],
            end=post["period"]["end"],
            total_deployments=post["deployments"]["total"],
            successful=post["deployments"]["successful"],
            failed=post["deployments"]["failed"],
            rollbacks=post["deployments"]["rollbacks_required"],
            error_rate_percent=post["error_rate_percent"],
            avg_deploy_time_minutes=post["avg_deploy_time_minutes"],
            audit_coverage_percent=post["audit_coverage_percent"],
        )

        return ImpactReport(
            baseline=baseline,
            automated=automated,
            error_rate_reduction_percent=improvements["error_rate_reduction_percent"],
            deploy_time_reduction_percent=improvements["deploy_time_reduction_percent"],
            velocity_multiplier=improvements["deployment_velocity_multiplier"],
        )

    def summarize_audit_log(self) -> dict[str, Any]:
        if not self.audit_log or not self.audit_log.exists():
            return {"entries": 0, "applied": 0, "dry_run": 0, "failed": 0}

        entries = applied = dry_run = failed = 0
        with open(self.audit_log, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                entries += 1
                record = json.loads(line)
                if record.get("dry_run"):
                    dry_run += 1
                elif record.get("success"):
                    applied += 1
                else:
                    failed += 1

        return {
            "entries": entries,
            "applied": applied,
            "dry_run": dry_run,
            "failed": failed,
        }

    def load_audit_entries(self, limit: int = 50) -> list[dict[str, Any]]:
        if not self.audit_log or not self.audit_log.exists():
            return []

        entries: list[dict[str, Any]] = []
        with open(self.audit_log, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    entries.append(json.loads(line))
        return list(reversed(entries[-limit:]))

    def format_report(self) -> str:
        report = self.load_baseline_report()
        audit = self.summarize_audit_log()
        b, a = report.baseline, report.automated

        lines = [
            "ConfigMaster Impact Report",
            "=" * 52,
            "",
            "BASELINE (manual deployments)",
            f"  Period:        {b.start} to {b.end}",
            f"  Deployments:   {b.total_deployments} ({b.successful} ok, {b.failed} failed)",
            f"  Error rate:    {b.error_rate_percent}%",
            f"  Avg deploy:    {b.avg_deploy_time_minutes} min/device",
            f"  Audit coverage: {b.audit_coverage_percent}%",
            "",
            "POST-AUTOMATION (ConfigMaster)",
            f"  Period:        {a.start} to {a.end}",
            f"  Deployments:   {a.total_deployments} ({a.successful} ok, {a.failed} failed)",
            f"  Error rate:    {a.error_rate_percent}%",
            f"  Avg deploy:    {a.avg_deploy_time_minutes} min/device",
            f"  Audit coverage: {a.audit_coverage_percent}%",
            "",
            "IMPROVEMENTS",
            f"  Config errors:     -{report.error_rate_reduction_percent:.0f}%",
            f"  Deploy time:       -{report.deploy_time_reduction_percent:.0f}%",
            f"  Batch velocity:    {report.velocity_multiplier}x more devices/change",
            "",
        ]

        if audit["entries"]:
            lines.extend(
                [
                    "LOCAL AUDIT LOG",
                    f"  Entries:       {audit['entries']}",
                    f"  Applied:       {audit['applied']}",
                    f"  Dry-run:       {audit['dry_run']}",
                    f"  Failed:        {audit['failed']}",
                    "",
                ]
            )

        lines.append("Methodology: docs/impact-metrics.md")
        return "\n".join(lines)
