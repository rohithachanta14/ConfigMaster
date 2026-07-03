"""Unit tests for ConfigMaster metrics reporting."""

from core.metrics import MetricsReporter


def test_baseline_report_loads(metrics_reporter):
    report = metrics_reporter.load_baseline_report()
    assert report.baseline.error_rate_percent == 17.5
    assert report.automated.error_rate_percent == 10.5
    assert report.error_rate_reduction_percent == 40.0


def test_velocity_multiplier(metrics_reporter):
    report = metrics_reporter.load_baseline_report()
    assert report.velocity_multiplier == 2.8


def test_audit_log_summary(metrics_reporter):
    audit = metrics_reporter.summarize_audit_log()
    assert audit["entries"] == 10
    assert audit["applied"] == 9
    assert audit["failed"] == 1


def test_format_report_contains_key_metrics(metrics_reporter):
    text = metrics_reporter.format_report()
    assert "40%" in text or "-40%" in text
    assert "17.5%" in text
    assert "10.5%" in text
