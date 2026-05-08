"""Tests for TraceHound platform definitions."""
import pytest
from tracehound.core.platforms import (
    PLATFORM_DATABASE,
    get_platforms_by_category,
    get_platforms_by_tags,
    get_popular_platforms,
    search_platforms,
    get_all_platform_names,
    get_platform_count,
)
from tracehound.core.models import PlatformCategory


class TestPlatformDatabase:
    def test_database_not_empty(self):
        assert len(PLATFORM_DATABASE) > 0

    def test_get_platform_count(self):
        count = get_platform_count()
        assert count == len(PLATFORM_DATABASE)
        assert count >= 40  # We should have at least 40 platforms

    def test_get_all_platform_names(self):
        names = get_all_platform_names()
        assert len(names) == len(PLATFORM_DATABASE)
        assert "GitHub" in names
        assert "Twitter/X" in names

    def test_no_duplicate_names(self):
        names = get_all_platform_names()
        assert len(names) == len(set(names)), "Duplicate platform names found"

    def test_all_platforms_have_required_fields(self):
        for p in PLATFORM_DATABASE:
            assert p.name, f"Platform missing name"
            assert p.url_template, f"Platform {p.name} missing url_template"
            assert p.check_url, f"Platform {p.name} missing check_url"
            assert p.category, f"Platform {p.name} missing category"
            assert "{username}" in p.url_template, f"Platform {p.name} url_template missing {{username}}"
            assert "{username}" in p.check_url, f"Platform {p.name} check_url missing {{username}}"

    def test_all_platforms_have_headers(self):
        for p in PLATFORM_DATABASE:
            assert p.headers is not None, f"Platform {p.name} missing headers"
            assert "User-Agent" in p.headers, f"Platform {p.name} missing User-Agent"


class TestPlatformFilters:
    def test_get_by_category(self):
        social = get_platforms_by_category(PlatformCategory.SOCIAL_MEDIA)
        assert len(social) > 0
        for p in social:
            assert p.category == PlatformCategory.SOCIAL_MEDIA

    def test_get_by_category_developer(self):
        dev = get_platforms_by_category(PlatformCategory.DEVELOPER)
        assert len(dev) > 0
        assert any(p.name == "GitHub" for p in dev)

    def test_get_popular_platforms(self):
        popular = get_popular_platforms()
        assert len(popular) > 0
        for p in popular:
            assert "popular" in p.tags

    def test_get_by_tags(self):
        gaming = get_platforms_by_tags(["gaming"])
        assert len(gaming) > 0
        for p in gaming:
            assert "gaming" in p.tags

    def test_get_by_tags_match_all(self):
        # Should match platforms that have both tags
        result = get_platforms_by_tags(["popular", "social"], match_all=True)
        assert len(result) > 0
        for p in result:
            assert "popular" in p.tags
            assert "social" in p.tags

    def test_search_platforms(self):
        results = search_platforms("github")
        assert len(results) > 0
        assert any(p.name == "GitHub" for p in results)

    def test_search_platforms_by_tag(self):
        results = search_platforms("developer")
        assert len(results) > 0

    def test_search_platforms_no_results(self):
        results = search_platforms("zzz_nonexistent_platform_zzz")
        assert len(results) == 0
