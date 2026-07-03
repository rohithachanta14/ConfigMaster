"""Shared pytest fixtures for ConfigMaster."""

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


@pytest.fixture
def root() -> Path:
    return ROOT


@pytest.fixture
def inventory(root):
    from core.device import Inventory

    return Inventory(root / "config" / "devices.yaml")


@pytest.fixture
def validator(root):
    from core.validator import StandardsValidator

    return StandardsValidator(root / "config" / "standards" / "baseline.yaml")


@pytest.fixture
def metrics_reporter(root):
    from core.metrics import MetricsReporter

    return MetricsReporter(
        root / "data" / "metrics-baseline.yaml",
        root / "data" / "sample-audit-history.jsonl",
    )


@pytest.fixture
def deployer(tmp_path, inventory, root):
    from core.deployer import Deployer

    return Deployer(
        inventory=inventory,
        templates_dir=root / "config" / "templates",
        standards_path=root / "config" / "standards" / "baseline.yaml",
        output_dir=tmp_path / "configs",
        audit_log=tmp_path / "audit.jsonl",
    )


@pytest.fixture
def app(root):
    from dashboard.app import create_app

    application = create_app(root)
    application.config["TESTING"] = True
    return application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def service(root):
    from dashboard.service import DashboardService

    return DashboardService(root)
