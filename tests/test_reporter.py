"""Tests for TraceHound report generator."""
import pytest
import json
import os
import tempfile

from tracehound.core.models import (
    PlatformStatus, PlatformCategory, PlatformProfile, ScanResult,
)
from tracehound.utils.reporter import ReportGenerator


@pytest.fixture
def sample_result():
    """Create a sample scan result for testing."""
    result = ScanResult(target_username="testuser")
    result.add_profile(PlatformProfile(
        platform_name="GitHub",
        platform_url="https://github.com/testuser",
        status=PlatformStatus.FOUND,
        username="testuser",
        display_name="Test User",
        bio="A developer who loves coding",
        website="https://testuser.dev",
        category=PlatformCategory.DEVELOPER,
        response_time_ms=150.5,
    ))
    result.add_profile(PlatformProfile(
        platform_name="Twitter/X",
        platform_url="https://x.com/testuser",
        status=PlatformStatus.FOUND,
        username="testuser",
        display_name="Test",
        bio="Tweets about tech",
        category=PlatformCategory.SOCIAL_MEDIA,
        response_time_ms=230.2,
    ))
    result.add_profile(PlatformProfile(
        platform_name="Instagram",
        platform_url="https://www.instagram.com/testuser",
        status=PlatformStatus.NOT_FOUND,
        username="testuser",
        category=PlatformCategory.SOCIAL_MEDIA,
        response_time_ms=180.0,
    ))
    result.add_profile(PlatformProfile(
        platform_name="LinkedIn",
        platform_url="https://www.linkedin.com/in/testuser",
        status=PlatformStatus.ERROR,
        username="testuser",
        category=PlatformCategory.PROFESSIONAL,
        extra_data={"error": "Connection timeout"},
        response_time_ms=15000.0,
    ))
    result.finalize()
    return result


class TestReportGenerator:
    def test_init(self, sample_result):
        reporter = ReportGenerator(sample_result)
        assert reporter.result == sample_result

    def test_generate_json(self, sample_result):
        reporter = ReportGenerator(sample_result)
        json_str = reporter.generate_json()
        data = json.loads(json_str)
        assert data["target_username"] == "testuser"
        assert data["total_found"] == 2
        assert data["total_errors"] == 1
        assert len(data["profiles"]) == 4

    def test_generate_csv(self, sample_result):
        reporter = ReportGenerator(sample_result)
        csv_str = reporter.generate_csv()
        lines = csv_str.strip().split("\n")
        assert len(lines) == 5  # header + 4 data rows
        assert "GitHub" in csv_str
        assert "found" in csv_str

    def test_generate_markdown(self, sample_result):
        reporter = ReportGenerator(sample_result)
        md_str = reporter.generate_markdown()
        assert "# 🐕 TraceHound Scan Report" in md_str
        assert "testuser" in md_str
        assert "GitHub" in md_str
        assert "## ✅ Found Profiles" in md_str
        assert "## ⚠️ Errors" in md_str

    def test_generate_html(self, sample_result):
        reporter = ReportGenerator(sample_result)
        html_str = reporter.generate_html()
        assert "<!DOCTYPE html>" in html_str
        assert "TraceHound" in html_str
        assert "testuser" in html_str
        assert "GitHub" in html_str
        assert "</html>" in html_str

    def test_save_report_json(self, sample_result):
        reporter = ReportGenerator(sample_result)
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False, mode="w") as f:
            filepath = f.name
        try:
            reporter.save_report(filepath, "json")
            with open(filepath, "r") as f:
                data = json.load(f)
            assert data["target_username"] == "testuser"
        finally:
            os.unlink(filepath)

    def test_save_report_html(self, sample_result):
        reporter = ReportGenerator(sample_result)
        with tempfile.NamedTemporaryFile(suffix=".html", delete=False, mode="w") as f:
            filepath = f.name
        try:
            reporter.save_report(filepath, "html")
            with open(filepath, "r") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
        finally:
            os.unlink(filepath)

    def test_save_report_markdown(self, sample_result):
        reporter = ReportGenerator(sample_result)
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False, mode="w") as f:
            filepath = f.name
        try:
            reporter.save_report(filepath, "markdown")
            with open(filepath, "r") as f:
                content = f.read()
            assert "TraceHound" in content
        finally:
            os.unlink(filepath)

    def test_save_report_csv(self, sample_result):
        reporter = ReportGenerator(sample_result)
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="w") as f:
            filepath = f.name
        try:
            reporter.save_report(filepath, "csv")
            with open(filepath, "r") as f:
                content = f.read()
            assert "GitHub" in content
        finally:
            os.unlink(filepath)

    def test_save_report_invalid_format(self, sample_result):
        reporter = ReportGenerator(sample_result)
        with pytest.raises(ValueError, match="Unsupported format"):
            reporter.save_report("/tmp/test.xyz", "xyz")

    def test_empty_result(self):
        result = ScanResult(target_username="nonexistent")
        result.finalize()
        reporter = ReportGenerator(result)
        json_str = reporter.generate_json()
        data = json.loads(json_str)
        assert data["total_found"] == 0

        md_str = reporter.generate_markdown()
        assert "TraceHound" in md_str
