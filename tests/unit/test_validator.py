"""Unit tests for ConfigMaster validator."""

from core.device import Device, Inventory
from core.validator import StandardsValidator


def test_inventory_loads_devices(inventory):
    assert len(inventory.devices) == 7


def test_get_device_by_name(inventory):
    device = inventory.get_device("sw-core-01")
    assert device is not None
    assert device.host == "10.10.1.11"
    assert device.type == "switch"


def test_get_group(inventory):
    core = inventory.get_group("core-switches")
    assert len(core) == 2
    names = {d.name for d in core}
    assert names == {"sw-core-01", "sw-core-02"}


def test_switch_validation_passes(validator, inventory):
    device = inventory.get_device("sw-core-01")
    result = validator.validate_device(device)
    assert result.passed


def test_router_validation_passes(validator, inventory):
    device = inventory.get_device("rtr-edge-01")
    result = validator.validate_device(device)
    assert result.passed


def test_missing_required_field_fails(validator):
    device = Device(
        name="sw-test-01",
        host="10.0.9.9",
        type="switch",
        group="test",
        template="switch.j2",
        vars={"hostname": "sw-test-01"},
    )
    result = validator.validate_device(device)
    assert not result.passed
    assert any("vlan_mgmt" in e for e in result.errors)


def test_rendered_config_security_check(validator):
    good_config = "ip ssh version 2\nno service telnet\nno service ftp"
    assert validator.validate_rendered_config(good_config) == []

    bad_config = "service telnet"
    violations = validator.validate_rendered_config(bad_config)
    assert len(violations) > 0
