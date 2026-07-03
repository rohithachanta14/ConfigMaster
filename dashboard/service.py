"""Dashboard data aggregation for the web UI."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from core.deployer import ConfigRenderer
from core.device import Device, Inventory
from core.metrics import MetricsReporter
from core.validator import StandardsValidator


class DashboardService:
    """Read-only data layer for the ConfigMaster dashboard."""

    def __init__(
        self,
        root: Path,
        inventory_path: Path | None = None,
        standards_path: Path | None = None,
        templates_dir: Path | None = None,
        metrics_path: Path | None = None,
        audit_path: Path | None = None,
    ):
        self.root = root
        self.inventory_path = inventory_path or root / "config" / "devices.yaml"
        self.standards_path = standards_path or root / "config" / "standards" / "baseline.yaml"
        self.templates_dir = templates_dir or root / "config" / "templates"
        self.metrics_path = metrics_path or root / "data" / "metrics-baseline.yaml"
        self.audit_path = audit_path or root / "data" / "sample-audit-history.jsonl"

        self.inventory = Inventory(self.inventory_path)
        self.validator = StandardsValidator(self.standards_path)
        self.renderer = ConfigRenderer(self.templates_dir)
        self.metrics = MetricsReporter(self.metrics_path, self.audit_path)
        self._audit_by_device = self._index_audit_by_device()

    def _index_audit_by_device(self) -> dict[str, list[dict[str, Any]]]:
        grouped: dict[str, list[dict[str, Any]]] = {}
        for entry in self.metrics.load_audit_entries(limit=200):
            grouped.setdefault(entry.get("device", ""), []).append(entry)
        return grouped

    def get_summary(self) -> dict[str, Any]:
        devices = self.get_devices()
        passed = sum(1 for d in devices if d["status"] == "pass")
        total = len(devices)
        report = self.metrics.load_baseline_report()
        audit = self.metrics.summarize_audit_log()
        meta = self.inventory.metadata

        return {
            "organization": meta.get("organization", "Network Operations"),
            "environment": meta.get("environment", "production"),
            "managed_by": meta.get("managed_by", "netops@campus.example"),
            "total_devices": total,
            "compliant_devices": passed,
            "non_compliant_devices": total - passed,
            "compliance_percent": round(passed / total * 100, 1) if total else 0,
            "error_rate_reduction_percent": report.error_rate_reduction_percent,
            "deploy_time_reduction_percent": report.deploy_time_reduction_percent,
            "velocity_multiplier": report.velocity_multiplier,
            "baseline_error_rate": report.baseline.error_rate_percent,
            "automated_error_rate": report.automated.error_rate_percent,
            "baseline_deploy_minutes": report.baseline.avg_deploy_time_minutes,
            "automated_deploy_minutes": report.automated.avg_deploy_time_minutes,
            "audit_entries": audit["entries"],
            "audit_applied": audit["applied"],
            "audit_failed": audit["failed"],
            "last_updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        }

    def get_devices(self) -> list[dict[str, Any]]:
        results = []
        for device in self.inventory.devices:
            validation = self.validator.validate_device(device)
            results.append(self._device_payload(device, validation))
        return results

    def get_groups(self) -> list[dict[str, Any]]:
        devices = self.get_devices()
        by_name = {d["name"]: d for d in devices}
        groups = []

        for group_name, member_names in self.inventory.groups.items():
            members = [by_name[n] for n in member_names if n in by_name]
            passed = sum(1 for m in members if m["status"] == "pass")
            groups.append({
                "name": group_name,
                "label": group_name.replace("-", " ").title(),
                "device_count": len(members),
                "compliant_count": passed,
                "devices": members,
            })
        return groups

    def get_topology(self) -> dict[str, Any]:
        """Structured topology for the network map visualization."""
        return {
            "layers": [
                {
                    "name": "Edge",
                    "nodes": [
                        {"id": "rtr-edge-01", "label": "rtr-edge-01", "host": "10.10.0.1", "type": "router"},
                        {"id": "rtr-edge-02", "label": "rtr-edge-02", "host": "10.10.0.2", "type": "router"},
                    ],
                },
                {
                    "name": "Core",
                    "nodes": [
                        {"id": "sw-core-01", "label": "sw-core-01", "host": "10.10.1.11", "type": "switch"},
                        {"id": "sw-core-02", "label": "sw-core-02", "host": "10.10.1.12", "type": "switch"},
                    ],
                },
                {
                    "name": "Distribution",
                    "nodes": [
                        {"id": "sw-dist-01", "label": "sw-dist-01", "host": "10.10.2.21", "type": "switch"},
                        {"id": "sw-dist-02", "label": "sw-dist-02", "host": "10.10.2.22", "type": "switch"},
                    ],
                },
                {
                    "name": "Perimeter",
                    "nodes": [
                        {"id": "fw-dmz-01", "label": "fw-dmz-01", "host": "10.10.3.10", "type": "firewall"},
                    ],
                },
            ],
            "links": [
                {"from": "rtr-edge-01", "to": "sw-core-01"},
                {"from": "rtr-edge-02", "to": "sw-core-02"},
                {"from": "sw-core-01", "to": "sw-core-02"},
                {"from": "sw-core-01", "to": "sw-dist-01"},
                {"from": "sw-core-02", "to": "sw-dist-02"},
                {"from": "sw-dist-01", "to": "fw-dmz-01"},
            ],
        }

    def get_device(self, name: str) -> dict[str, Any] | None:
        device = self.inventory.get_device(name)
        if not device:
            return None
        validation = self.validator.validate_device(device)
        payload = self._device_payload(device, validation)
        payload["config_preview"] = self.renderer.render(device, change_id="DASHBOARD-PREVIEW")
        payload["recent_deployments"] = self._audit_by_device.get(name, [])
        payload["standards_checks"] = self._standards_checks(device, validation)
        return payload

    def get_metrics(self) -> dict[str, Any]:
        report = self.metrics.load_baseline_report()
        payload = report.to_dict()
        payload["audit_log"] = self.metrics.summarize_audit_log()
        payload["baseline"]["rollbacks"] = report.baseline.rollbacks
        payload["automated"]["rollbacks"] = report.automated.rollbacks
        payload["baseline"]["period"] = f"{report.baseline.start} – {report.baseline.end}"
        payload["automated"]["period"] = f"{report.automated.start} – {report.automated.end}"
        return payload

    def get_audit_log(self, limit: int = 50) -> list[dict[str, Any]]:
        entries = self.metrics.load_audit_entries(limit=limit)
        for entry in entries:
            entry["duration_minutes"] = (
                round(entry["duration_seconds"] / 60, 1)
                if entry.get("duration_seconds")
                else None
            )
            entry["result"] = self._audit_result(entry)
        return entries

    def _audit_result(self, entry: dict[str, Any]) -> str:
        if entry.get("dry_run"):
            return "dry-run"
        if entry.get("success"):
            return "applied"
        return "failed"

    def _last_successful_deploy(self, name: str) -> dict[str, Any] | None:
        for entry in self._audit_by_device.get(name, []):
            if entry.get("success") and not entry.get("dry_run"):
                return entry
        return None

    def _standards_checks(self, device: Device, validation) -> list[dict[str, Any]]:
        type_rules = self.validator.standards.get("device_types", {}).get(device.type, {})
        checks = []

        for field in type_rules.get("required", []):
            checks.append({
                "name": f"Required field: {field}",
                "passed": field in device.vars,
            })

        if device.type == "switch":
            checks.append({
                "name": "Port security enabled",
                "passed": bool(device.vars.get("port_security")),
            })
            stp = device.vars.get("stp_mode", "")
            allowed = type_rules.get("allowed_stp_modes", [])
            checks.append({
                "name": "STP mode allowed",
                "passed": stp in allowed if allowed else True,
            })

        if validation.warnings:
            for warn in validation.warnings:
                checks.append({"name": warn, "passed": True, "warning": True})

        for err in validation.errors:
            checks.append({"name": err, "passed": False})

        return checks

    def _device_payload(self, device: Device, validation) -> dict[str, Any]:
        last = self._last_successful_deploy(device.name)
        return {
            "name": device.name,
            "host": device.host,
            "type": device.type,
            "group": device.group,
            "group_label": device.group.replace("-", " ").title(),
            "template": device.template,
            "site": device.site,
            "platform": device.platform,
            "role": device.role,
            "status": "pass" if validation.passed else "fail",
            "errors": validation.errors,
            "warnings": validation.warnings,
            "last_deploy": last["timestamp"][:10] if last else None,
            "last_change_id": last.get("change_id") if last else None,
        }
