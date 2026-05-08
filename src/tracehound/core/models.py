"""
Core data models for TraceHound.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Dict, List, Any
from datetime import datetime
import json


class PlatformStatus(Enum):
    """Status of a platform check result."""
    FOUND = "found"
    NOT_FOUND = "not_found"
    ERROR = "error"
    RATE_LIMITED = "rate_limited"
    TIMEOUT = "timeout"
    UNKNOWN = "unknown"


class PlatformCategory(Enum):
    """Category of a platform."""
    SOCIAL_MEDIA = "social_media"
    DEVELOPER = "developer"
    GAMING = "gaming"
    FORUM = "forum"
    BLOG = "blog"
    VIDEO = "video"
    MUSIC = "music"
    IMAGE = "image"
    ECOMMERCE = "ecommerce"
    PROFESSIONAL = "professional"
    OTHER = "other"


@dataclass
class PlatformProfile:
    """Represents a detected platform profile."""
    platform_name: str
    platform_url: str
    status: PlatformStatus
    username: str
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    website: Optional[str] = None
    location: Optional[str] = None
    joined_date: Optional[str] = None
    followers_count: Optional[int] = None
    following_count: Optional[int] = None
    posts_count: Optional[int] = None
    extra_data: Dict[str, Any] = field(default_factory=dict)
    response_time_ms: Optional[float] = None
    checked_at: str = field(default_factory=lambda: datetime.now().isoformat())
    category: PlatformCategory = PlatformCategory.OTHER

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "platform_name": self.platform_name,
            "platform_url": self.platform_url,
            "status": self.status.value,
            "username": self.username,
            "display_name": self.display_name,
            "avatar_url": self.avatar_url,
            "bio": self.bio,
            "website": self.website,
            "location": self.location,
            "joined_date": self.joined_date,
            "followers_count": self.followers_count,
            "following_count": self.following_count,
            "posts_count": self.posts_count,
            "extra_data": self.extra_data,
            "response_time_ms": self.response_time_ms,
            "checked_at": self.checked_at,
            "category": self.category.value,
        }


@dataclass
class AssociatedAccount:
    """Represents an associated account discovered during recursive scan."""
    username: str
    platform_name: str
    platform_url: str
    source_platform: str
    confidence: float = 0.0  # 0.0 - 1.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "username": self.username,
            "platform_name": self.platform_name,
            "platform_url": self.platform_url,
            "source_platform": self.source_platform,
            "confidence": self.confidence,
        }


@dataclass
class ScanResult:
    """Represents the complete result of a scan operation."""
    target_username: str
    profiles: List[PlatformProfile] = field(default_factory=list)
    associated_accounts: List[AssociatedAccount] = field(default_factory=list)
    scan_started_at: str = field(default_factory=lambda: datetime.now().isoformat())
    scan_completed_at: Optional[str] = None
    total_platforms_checked: int = 0
    total_found: int = 0
    total_errors: int = 0
    scan_duration_seconds: float = 0.0

    def add_profile(self, profile: PlatformProfile):
        """Add a profile to the result."""
        self.profiles.append(profile)
        self.total_platforms_checked += 1
        if profile.status == PlatformStatus.FOUND:
            self.total_found += 1
        elif profile.status in (PlatformStatus.ERROR, PlatformStatus.TIMEOUT, PlatformStatus.RATE_LIMITED):
            self.total_errors += 1

    def finalize(self):
        """Finalize the scan result."""
        self.scan_completed_at = datetime.now().isoformat()
        start = datetime.fromisoformat(self.scan_started_at)
        end = datetime.fromisoformat(self.scan_completed_at)
        self.scan_duration_seconds = round((end - start).total_seconds(), 2)

    def get_found_profiles(self) -> List[PlatformProfile]:
        """Get only found profiles."""
        return [p for p in self.profiles if p.status == PlatformStatus.FOUND]

    def get_by_category(self) -> Dict[str, List[PlatformProfile]]:
        """Group profiles by category."""
        result = {}
        for profile in self.profiles:
            cat = profile.category.value
            if cat not in result:
                result[cat] = []
            result[cat].append(profile)
        return result

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "target_username": self.target_username,
            "profiles": [p.to_dict() for p in self.profiles],
            "associated_accounts": [a.to_dict() for a in self.associated_accounts],
            "scan_started_at": self.scan_started_at,
            "scan_completed_at": self.scan_completed_at,
            "total_platforms_checked": self.total_platforms_checked,
            "total_found": self.total_found,
            "total_errors": self.total_errors,
            "scan_duration_seconds": self.scan_duration_seconds,
        }

    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)
