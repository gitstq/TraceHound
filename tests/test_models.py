"""Tests for TraceHound core models."""
import pytest
from tracehound.core.models import (
    PlatformStatus, PlatformCategory, PlatformProfile,
    AssociatedAccount, ScanResult,
)


class TestPlatformStatus:
    def test_status_values(self):
        assert PlatformStatus.FOUND.value == "found"
        assert PlatformStatus.NOT_FOUND.value == "not_found"
        assert PlatformStatus.ERROR.value == "error"
        assert PlatformStatus.RATE_LIMITED.value == "rate_limited"
        assert PlatformStatus.TIMEOUT.value == "timeout"


class TestPlatformCategory:
    def test_category_values(self):
        assert PlatformCategory.SOCIAL_MEDIA.value == "social_media"
        assert PlatformCategory.DEVELOPER.value == "developer"
        assert PlatformCategory.GAMING.value == "gaming"


class TestPlatformProfile:
    def test_create_profile(self):
        profile = PlatformProfile(
            platform_name="GitHub",
            platform_url="https://github.com/testuser",
            status=PlatformStatus.FOUND,
            username="testuser",
            category=PlatformCategory.DEVELOPER,
        )
        assert profile.platform_name == "GitHub"
        assert profile.status == PlatformStatus.FOUND
        assert profile.username == "testuser"
        assert profile.display_name is None
        assert profile.bio is None

    def test_to_dict(self):
        profile = PlatformProfile(
            platform_name="GitHub",
            platform_url="https://github.com/testuser",
            status=PlatformStatus.FOUND,
            username="testuser",
            display_name="Test User",
            bio="Hello world",
            category=PlatformCategory.DEVELOPER,
        )
        d = profile.to_dict()
        assert d["platform_name"] == "GitHub"
        assert d["status"] == "found"
        assert d["display_name"] == "Test User"
        assert d["bio"] == "Hello world"
        assert d["category"] == "developer"


class TestScanResult:
    def test_create_result(self):
        result = ScanResult(target_username="testuser")
        assert result.target_username == "testuser"
        assert result.total_platforms_checked == 0
        assert result.total_found == 0

    def test_add_profile(self):
        result = ScanResult(target_username="testuser")
        profile = PlatformProfile(
            platform_name="GitHub",
            platform_url="https://github.com/testuser",
            status=PlatformStatus.FOUND,
            username="testuser",
            category=PlatformCategory.DEVELOPER,
        )
        result.add_profile(profile)
        assert result.total_platforms_checked == 1
        assert result.total_found == 1

    def test_add_not_found(self):
        result = ScanResult(target_username="testuser")
        profile = PlatformProfile(
            platform_name="GitHub",
            platform_url="https://github.com/testuser",
            status=PlatformStatus.NOT_FOUND,
            username="testuser",
            category=PlatformCategory.DEVELOPER,
        )
        result.add_profile(profile)
        assert result.total_platforms_checked == 1
        assert result.total_found == 0

    def test_add_error(self):
        result = ScanResult(target_username="testuser")
        profile = PlatformProfile(
            platform_name="GitHub",
            platform_url="https://github.com/testuser",
            status=PlatformStatus.ERROR,
            username="testuser",
            category=PlatformCategory.DEVELOPER,
        )
        result.add_profile(profile)
        assert result.total_platforms_checked == 1
        assert result.total_errors == 1

    def test_get_found_profiles(self):
        result = ScanResult(target_username="testuser")
        result.add_profile(PlatformProfile(
            platform_name="GitHub", platform_url="https://github.com/testuser",
            status=PlatformStatus.FOUND, username="testuser",
            category=PlatformCategory.DEVELOPER,
        ))
        result.add_profile(PlatformProfile(
            platform_name="Twitter", platform_url="https://x.com/testuser",
            status=PlatformStatus.NOT_FOUND, username="testuser",
            category=PlatformCategory.SOCIAL_MEDIA,
        ))
        found = result.get_found_profiles()
        assert len(found) == 1
        assert found[0].platform_name == "GitHub"

    def test_to_json(self):
        result = ScanResult(target_username="testuser")
        result.add_profile(PlatformProfile(
            platform_name="GitHub", platform_url="https://github.com/testuser",
            status=PlatformStatus.FOUND, username="testuser",
            category=PlatformCategory.DEVELOPER,
        ))
        json_str = result.to_json()
        assert "testuser" in json_str
        assert "GitHub" in json_str

    def test_finalize(self):
        result = ScanResult(target_username="testuser")
        result.finalize()
        assert result.scan_completed_at is not None
        assert result.scan_duration_seconds >= 0

    def test_get_by_category(self):
        result = ScanResult(target_username="testuser")
        result.add_profile(PlatformProfile(
            platform_name="GitHub", platform_url="https://github.com/testuser",
            status=PlatformStatus.FOUND, username="testuser",
            category=PlatformCategory.DEVELOPER,
        ))
        result.add_profile(PlatformProfile(
            platform_name="Twitter", platform_url="https://x.com/testuser",
            status=PlatformStatus.FOUND, username="testuser",
            category=PlatformCategory.SOCIAL_MEDIA,
        ))
        by_cat = result.get_by_category()
        assert "developer" in by_cat
        assert "social_media" in by_cat
        assert len(by_cat["developer"]) == 1


class TestAssociatedAccount:
    def test_create_associated(self):
        acc = AssociatedAccount(
            username="related_user",
            platform_name="GitHub",
            platform_url="https://github.com/related_user",
            source_platform="recursive_discovery",
            confidence=0.8,
        )
        assert acc.username == "related_user"
        assert acc.confidence == 0.8

    def test_to_dict(self):
        acc = AssociatedAccount(
            username="related_user",
            platform_name="GitHub",
            platform_url="https://github.com/related_user",
            source_platform="recursive_discovery",
            confidence=0.8,
        )
        d = acc.to_dict()
        assert d["username"] == "related_user"
        assert d["confidence"] == 0.8
