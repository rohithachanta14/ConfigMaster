"""Configuration validation against network standards."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from core.device import Device, Inventory


@dataclass
class ValidationResult:
    """Result of a validation check."""

    device: str
    passed: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def __str__(self) -> str:
        status = "PASS" if self.passed else "FAIL"
        lines = [f"[{status}] {self.device}"]
        for err in self.errors:
            lines.append(f"  ERROR: {err}")
        for warn in self.warnings:
            lines.append(f"  WARN:  {warn}")
        return "\n".join(lines)


class StandardsValidator:
    """Validates device configs against organizational standards."""

    def __init__(self, standards_path: str | Path):
        self.path = Path(standards_path)
        with open(self.path, encoding="utf-8") as f:
            self.standards: dict[str, Any] = yaml.safe_load(f)

    def validate_device(self, device: Device) -> ValidationResult:
        result = ValidationResult(device=device.name, passed=True)
        type_rules = self.standards.get("device_types", {}).get(device.type, {})

        self._check_required_fields(device, type_rules, result)
        self._check_naming(device, result)
        self._check_type_specific(device, type_rules, result)

        result.passed = len(result.errors) == 0
        return result

    def validate_inventory(self, inventory: Inventory) -> list[ValidationResult]:
        return [self.validate_device(d) for d in inventory.devices]

    def _check_required_fields(
        self, device: Device, type_rules: dict, result: ValidationResult
    ) -> None:
        required = type_rules.get("required", [])
        vars_data = device.vars
        for field_name in required:
            if field_name not in vars_data:
                result.errors.append(
                    f"Missing required field '{field_name}' for type '{device.type}'"
                )

    def _check_naming(self, device: Device, result: ValidationResult) -> None:
        naming = self.standards.get("naming", {})
        pattern = naming.get("hostname_pattern")
        if pattern and not re.match(pattern, device.name):
            result.warnings.append(
                f"Hostname '{device.name}' does not match pattern '{pattern}'"
            )

        vlan_pattern = naming.get("vlan_name_pattern")
        if vlan_pattern:
            for vlan in device.vars.get("vlans", []):
                if "name" in vlan and not re.match(vlan_pattern, vlan["name"]):
                    result.warnings.append(
                        f"VLAN name '{vlan['name']}' does not match naming standard"
                    )

    def _check_type_specific(
        self, device: Device, type_rules: dict, result: ValidationResult
    ) -> None:
        if device.type == "switch":
            vlans = device.vars.get("vlans", [])
            min_vlans = type_rules.get("min_vlans", 0)
            if len(vlans) < min_vlans:
                result.errors.append(
                    f"Switch requires at least {min_vlans} VLANs, found {len(vlans)}"
                )

            stp = device.vars.get("stp_mode", "")
            allowed = type_rules.get("allowed_stp_modes", [])
            if allowed and stp not in allowed:
                result.errors.append(
                    f"STP mode '{stp}' not in allowed modes: {allowed}"
                )

            if type_rules.get("port_security_required") and not device.vars.get(
                "port_security"
            ):
                result.errors.append("Port security is required but not enabled")

        elif device.type == "router":
            interfaces = device.vars.get("interfaces", [])
            min_ifaces = type_rules.get("min_interfaces", 0)
            if len(interfaces) < min_ifaces:
                result.errors.append(
                    f"Router requires at least {min_ifaces} interfaces, "
                    f"found {len(interfaces)}"
                )

        elif device.type == "firewall":
            zones = device.vars.get("zones", [])
            min_zones = type_rules.get("min_zones", 0)
            if len(zones) < min_zones:
                result.errors.append(
                    f"Firewall requires at least {min_zones} zones, found {len(zones)}"
                )

    def validate_rendered_config(self, config_text: str) -> list[str]:
        """Check rendered config against global security standards."""
        violations = []
        security = self.standards.get("security", {})
        prohibited = security.get("prohibited_services", [])

        for service in prohibited:
            enabled = re.search(rf"(?<!no )\bservice\s+{re.escape(service)}\b", config_text)
            disabled = re.search(
                rf"\bno\s+(?:service|ip)\s+{re.escape(service)}\b", config_text
            )
            if enabled and not disabled:
                violations.append(f"Prohibited service '{service}' may be enabled")

        global_rules = self.standards.get("global", {})
        ssh_rules = global_rules.get("ssh", {})
        if ssh_rules.get("protocol_version") == 2:
            if "ip ssh version 2" not in config_text:
                violations.append("SSH version 2 not configured")

        return violations
