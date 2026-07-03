"""Integration tests for ConfigMaster web dashboard."""

def test_dashboard_homepage(client):
    response = client.get("/")
    assert response.status_code == 200
    body = response.data.decode()
    assert "Network Overview" in body
    assert "sw-core-01" in body
    assert "Network Topology" in body


def test_inventory_page(client):
    response = client.get("/inventory")
    assert response.status_code == 200
    assert "Device Inventory" in response.data.decode()
    assert b"device-search" in response.data


def test_audit_page(client):
    response = client.get("/audit")
    assert response.status_code == 200
    body = response.data.decode()
    assert "Audit Log" in body
    assert "CHG-2025-0625" in body


def test_metrics_page(client):
    response = client.get("/metrics")
    assert response.status_code == 200
    body = response.data.decode()
    assert "40" in body
    assert "Error Rate Comparison" in body


def test_device_detail_page(client):
    response = client.get("/devices/sw-core-01")
    assert response.status_code == 200
    body = response.data.decode()
    assert "sw-core-01" in body
    assert "10.10.1.11" in body
    assert "hostname sw-core-01" in body
    assert "Standards Validation" in body


def test_device_detail_not_found(client):
    assert client.get("/devices/does-not-exist").status_code == 404


def test_api_summary(client):
    data = client.get("/api/summary").get_json()
    assert data["total_devices"] == 7
    assert data["compliance_percent"] == 100.0
    assert data["error_rate_reduction_percent"] == 40.0


def test_api_devices(client):
    data = client.get("/api/devices").get_json()
    assert len(data) == 7
    assert all(d["status"] == "pass" for d in data)


def test_api_metrics(client):
    data = client.get("/api/metrics").get_json()
    assert data["improvements"]["error_rate_reduction_percent"] == 40.0


def test_api_audit(client):
    data = client.get("/api/audit").get_json()
    assert len(data) == 10
    assert any(e["result"] == "failed" for e in data)


def test_api_topology(client):
    data = client.get("/api/topology").get_json()
    assert len(data["layers"]) == 4


def test_service_loads_device_metadata(service):
    core = next(d for d in service.get_devices() if d["name"] == "sw-core-01")
    assert core["site"] == "dc-east"
    assert core["last_deploy"] == "2025-08-10"


def test_service_groups(service):
    groups = service.get_groups()
    assert len(groups) == 4


def test_service_device_preview(service):
    device = service.get_device("rtr-edge-01")
    assert device is not None
    assert "router bgp 65001" in device["config_preview"]
