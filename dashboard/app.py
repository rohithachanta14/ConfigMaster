"""Flask application for the read-only ConfigMaster dashboard."""

from __future__ import annotations

from pathlib import Path

from flask import Flask, abort, jsonify, render_template

from dashboard.service import DashboardService


def create_app(root: Path | None = None) -> Flask:
    root = root or Path(__file__).resolve().parents[1]
    app = Flask(
        __name__,
        template_folder=str(Path(__file__).parent / "templates"),
        static_folder=str(Path(__file__).parent / "static"),
    )
    service = DashboardService(root)

    @app.context_processor
    def inject_globals():
        return {"summary": service.get_summary()}

    @app.get("/")
    def index():
        devices = service.get_devices()
        return render_template(
            "dashboard.html",
            devices=devices,
            groups=service.get_groups(),
            metrics=service.get_metrics(),
            topology=service.get_topology(),
            audit=service.get_audit_log(limit=8),
            type_counts=_type_counts(devices),
        )

    @app.get("/inventory")
    def inventory():
        return render_template(
            "inventory.html",
            devices=service.get_devices(),
            groups=service.get_groups(),
        )

    @app.get("/audit")
    def audit_log():
        return render_template(
            "audit.html",
            audit=service.get_audit_log(limit=50),
        )

    @app.get("/metrics")
    def metrics_page():
        return render_template(
            "metrics.html",
            metrics=service.get_metrics(),
        )

    @app.get("/devices/<name>")
    def device_detail(name: str):
        device = service.get_device(name)
        if not device:
            abort(404)
        return render_template("device.html", device=device)

    @app.get("/api/summary")
    def api_summary():
        return jsonify(service.get_summary())

    @app.get("/api/devices")
    def api_devices():
        return jsonify(service.get_devices())

    @app.get("/api/devices/<name>")
    def api_device(name: str):
        device = service.get_device(name)
        if not device:
            abort(404)
        return jsonify(device)

    @app.get("/api/metrics")
    def api_metrics():
        return jsonify(service.get_metrics())

    @app.get("/api/audit")
    def api_audit():
        return jsonify(service.get_audit_log())

    @app.get("/api/topology")
    def api_topology():
        return jsonify(service.get_topology())

    return app


def _type_counts(devices: list) -> dict[str, int]:
    counts: dict[str, int] = {}
    for d in devices:
        counts[d["type"]] = counts.get(d["type"], 0) + 1
    return counts
