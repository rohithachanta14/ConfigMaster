"""Unit tests for ConfigMaster deployer."""

from core.deployer import ConfigRenderer, Deployer
from core.device import Inventory


def test_render_switch_config(deployer, inventory):
    device = inventory.get_device("sw-core-01")
    config = deployer.renderer.render(device)
    assert "hostname sw-core-01" in config
    assert "vlan 10" in config
    assert "spanning-tree mode rapid-pvst" in config
    assert "ip ssh version 2" in config


def test_render_router_config(deployer, inventory):
    device = inventory.get_device("rtr-edge-01")
    config = deployer.renderer.render(device)
    assert "hostname rtr-edge-01" in config
    assert "router bgp 65001" in config
    assert "interface eth0" in config


def test_dry_run_deploy(deployer, inventory, tmp_path):
    device = inventory.get_device("sw-core-01")
    result = deployer.deploy_device(device, dry_run=True)
    assert result.success
    assert result.dry_run
    assert (tmp_path / "configs" / "sw-core-01.cfg").exists()


def test_deploy_writes_audit_log(deployer, inventory, tmp_path):
    device = inventory.get_device("sw-core-01")
    deployer.deploy_device(device, dry_run=True)
    audit_file = tmp_path / "audit.jsonl"
    assert audit_file.exists()
    assert "sw-core-01" in audit_file.read_text()


def test_deploy_group(deployer):
    results = deployer.deploy_group("core-switches", dry_run=True)
    assert len(results) == 2
    assert all(r.success for r in results)
