from datetime import timedelta
from unittest.mock import MagicMock, patch

import requests

from checks import FolderSizeCheck, WebsiteCheck
from main import calculate_uptime_stats, process_alerts


def test_folder_size_threshold_ok_and_fail(tmp_path):
    """Test threshold logic: OK under limit, FAIL when limit is exceeded."""
    sample_file = tmp_path / "data.txt"
    sample_file.write_bytes(b"x" * 2048)  # 2 KB file

    ok_check = FolderSizeCheck(str(tmp_path), max_folder_mb=10)
    fail_check = FolderSizeCheck(str(tmp_path), max_folder_mb=0.001)

    assert ok_check.run()["status"] == "OK"
    assert fail_check.run()["status"] == "FAIL"


def test_alert_counter_fires_after_two_failures_and_recovers():
    """Test alert logic: 1st FAIL no alert, 2nd FAIL alerts, OK recovers."""
    fail_counts = {}
    failing_run = [{"name": "Test Site", "status": "FAIL", "detail": "Timeout"}]
    ok_run = [{"name": "Test Site", "status": "OK", "detail": "HTTP 200"}]

    # 1st failure -> no alert
    events_1 = process_alerts(failing_run, fail_counts, log_path=None)
    assert events_1 == []
    assert fail_counts["Test Site"] == 1

    # 2nd failure in a row -> ALERT fires
    events_2 = process_alerts(failing_run, fail_counts, log_path=None)
    assert len(events_2) == 1
    assert events_2[0][0] == "ALERT"

    # Recovery -> RECOVER event and counter resets
    events_3 = process_alerts(ok_run, fail_counts, log_path=None)
    assert len(events_3) == 1
    assert events_3[0][0] == "RECOVER"
    assert fail_counts["Test Site"] == 0


def test_uptime_report_maths():
    """Test uptime percentage and average response ms calculation."""
    rows = [
        {"url": "https://example.com", "status": "OK", "response_ms": "100.0"},
        {"url": "https://example.com", "status": "OK", "response_ms": "200.0"},
        {"url": "https://example.com", "status": "FAIL", "response_ms": "0.0"},
    ]

    report = calculate_uptime_stats(rows)
    assert report["https://example.com"]["total"] == 3
    assert report["https://example.com"]["up"] == 2
    assert report["https://example.com"]["uptime_percent"] == 66.7
    assert report["https://example.com"]["avg_ms"] == 150.0


@patch("checks.requests.get")
def test_website_check_timeout_mocked(mock_get):
    """Test WebsiteCheck timeout failure using mock (no real internet call)."""
    mock_get.side_effect = requests.exceptions.Timeout("Timed out")

    result = WebsiteCheck("https://mocked-site.test", timeout=5).run()

    mock_get.assert_called_once_with("https://mocked-site.test", timeout=5)
    assert result["status"] == "FAIL"
    assert "timed out" in result["detail"].lower()


@patch("checks.requests.get")
def test_website_check_500_mocked(mock_get):
    """Test WebsiteCheck HTTP 500 failure using mock (no real internet call)."""
    fake_response = MagicMock()
    fake_response.status_code = 500
    fake_response.elapsed = timedelta(milliseconds=120)
    mock_get.return_value = fake_response

    result = WebsiteCheck("https://mocked-500.test").run()

    assert result["status"] == "FAIL"
    assert "HTTP 500" in result["detail"]