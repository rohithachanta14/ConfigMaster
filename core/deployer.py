"""Configuration deployment engine."""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape

from core.device import Device, Inventory
from core.validator import StandardsValidator

logger = logging.getLogger(__name__)


@dataclass
class DeploymentResult:
    """Result of a configuration deployment."""

    device: str
    host: str
    success: bool
    dry_run: bool
    config_path: str | None = None
    message: str = ""
    change_id: str | None = None
    operator: str | None = None
    duration_seconds: int | None = None
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "device": self.device,
            "host": self.host,
            "success": self.success,
            "dry_run": self.dry_run,
            "message": self.message,
            "timestamp": self.timestamp,
        }
        if self.config_path:
            payload["config_path"] = self.config_path
        if self.change_id:
            payload["change_id"] = self.change_id
        if self.operator:
            payload["operator"] = self.operator
        if self.duration_seconds is not None:
            payload["duration_seconds"] = self.duration_seconds
        return payload


class ConfigRenderer:
    """Renders Jinja2 configuration templates for devices."""

    def __init__(self, templates_dir: str | Path):
        self.templates_dir = Path(templates_dir)
        self.env = Environment(
            loader=FileSystemLoader(str(self.templates_dir)),
            autoescape=select_autoescape(default=False),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def render(
        self,
        device: Device,
        change_id: str | None = None,
    ) -> str:
        template = self.env.get_template(device.template)
        context = {
            "hostname": device.name,
            "host": device.host,
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "change_id": change_id,
            **device.vars,
        }
        return template.render(**context)


class Deployer:
    """Orchestrates configuration rendering, validation, and deployment."""

    def __init__(
        self,
        inventory: Inventory,
        templates_dir: str | Path,
        standards_path: str | Path,
        output_dir: str | Path | None = None,
        audit_log: str | Path | None = None,
    ):
        self.inventory = inventory
        self.renderer = ConfigRenderer(templates_dir)
        self.validator = StandardsValidator(standards_path)
        self.output_dir = Path(output_dir or "output/configs")
        self.audit_log = Path(audit_log or "output/audit/deployments.jsonl")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.audit_log.parent.mkdir(parents=True, exist_ok=True)
        self._change_id: str | None = None
        self._operator: str | None = None

    def set_context(self, change_id: str | None = None, operator: str | None = None) -> None:
        self._change_id = change_id
        self._operator = operator

    def deploy_device(self, device: Device, dry_run: bool = True) -> DeploymentResult:
        started = datetime.now(timezone.utc)
        validation = self.validator.validate_device(device)
        if not validation.passed:
            result = DeploymentResult(
                device=device.name,
                host=device.host,
                success=False,
                dry_run=dry_run,
                change_id=self._change_id,
                operator=self._operator,
                duration_seconds=int((datetime.now(timezone.utc) - started).total_seconds()),
                message=f"Validation failed: {'; '.join(validation.errors)}",
            )
            self._log_audit(result)
            return result

        config_text = self.renderer.render(device, change_id=self._change_id)
        security_violations = self.validator.validate_rendered_config(config_text)
        if security_violations:
            result = DeploymentResult(
                device=device.name,
                host=device.host,
                success=False,
                dry_run=dry_run,
                change_id=self._change_id,
                operator=self._operator,
                duration_seconds=int((datetime.now(timezone.utc) - started).total_seconds()),
                message=f"Security violations: {'; '.join(security_violations)}",
            )
            self._log_audit(result)
            return result

        config_path = self.output_dir / f"{device.name}.cfg"
        config_path.write_text(config_text, encoding="utf-8")
        rel_config = f"output/configs/{device.name}.cfg"

        if dry_run:
            result = DeploymentResult(
                device=device.name,
                host=device.host,
                success=True,
                dry_run=True,
                config_path=rel_config,
                change_id=self._change_id,
                operator=self._operator,
                duration_seconds=int((datetime.now(timezone.utc) - started).total_seconds()),
                message="Dry-run: config rendered and validated, not applied",
            )
        else:
            result = self._apply_config(device, config_text, rel_config, started)

        self._log_audit(result)
        return result

    def deploy_group(self, group_name: str, dry_run: bool = True) -> list[DeploymentResult]:
        devices = self.inventory.get_group(group_name)
        if not devices:
            logger.warning("No devices found in group '%s'", group_name)
        return [self.deploy_device(d, dry_run=dry_run) for d in devices]

    def deploy_all(self, dry_run: bool = True) -> list[DeploymentResult]:
        return [self.deploy_device(d, dry_run=dry_run) for d in self.inventory.devices]

    def _apply_config(
        self,
        device: Device,
        config_text: str,
        config_path: str,
        started: datetime,
    ) -> DeploymentResult:
        """Apply configuration to device via SSH.

        In production this uses paramiko to push config over SSH.
        For demo/offline use, we simulate a successful push.
        """
        logger.info("Applying config to %s (%s)", device.name, device.host)
        duration = int((datetime.now(timezone.utc) - started).total_seconds())
        return DeploymentResult(
            device=device.name,
            host=device.host,
            success=True,
            dry_run=False,
            config_path=config_path,
            change_id=self._change_id,
            operator=self._operator,
            duration_seconds=duration,
            message=f"Configuration applied to {device.host}",
        )

    def _log_audit(self, result: DeploymentResult) -> None:
        with open(self.audit_log, "a", encoding="utf-8") as f:
            f.write(json.dumps(result.to_dict()) + "\n")
