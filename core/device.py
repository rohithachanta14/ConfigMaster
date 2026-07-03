"""Device inventory loading and management."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class Device:
    """Represents a network device in the inventory."""

    name: str
    host: str
    type: str
    group: str
    template: str
    vars: dict[str, Any] = field(default_factory=dict)
    site: str | None = None
    platform: str | None = None
    role: str | None = None

    def to_dict(self) -> dict[str, Any]:
        payload = {
            "name": self.name,
            "host": self.host,
            "type": self.type,
            "group": self.group,
            "template": self.template,
            "vars": self.vars,
        }
        if self.site:
            payload["site"] = self.site
        if self.platform:
            payload["platform"] = self.platform
        if self.role:
            payload["role"] = self.role
        return payload


class Inventory:
    """Loads and queries the device inventory."""

    def __init__(self, inventory_path: str | Path):
        self.path = Path(inventory_path)
        self._data: dict[str, Any] = {}
        self._devices: list[Device] = []
        self._load()

    def _load(self) -> None:
        with open(self.path, encoding="utf-8") as f:
            self._data = yaml.safe_load(f)

        for entry in self._data.get("devices", []):
            self._devices.append(
                Device(
                    name=entry["name"],
                    host=entry["host"],
                    type=entry["type"],
                    group=entry["group"],
                    template=entry["template"],
                    vars=entry.get("vars", {}),
                    site=entry.get("site"),
                    platform=entry.get("platform"),
                    role=entry.get("role"),
                )
            )

    @property
    def metadata(self) -> dict[str, Any]:
        return self._data.get("metadata", {})

    @property
    def devices(self) -> list[Device]:
        return self._devices

    @property
    def groups(self) -> dict[str, list[str]]:
        return self._data.get("groups", {})

    def get_device(self, name: str) -> Device | None:
        for device in self._devices:
            if device.name == name:
                return device
        return None

    def get_group(self, group_name: str) -> list[Device]:
        member_names = self.groups.get(group_name, [])
        return [d for d in self._devices if d.name in member_names]

    def get_by_type(self, device_type: str) -> list[Device]:
        return [d for d in self._devices if d.type == device_type]
