"""
Platform definitions and site database for TraceHound.
Contains platform configurations for username checking.
"""

from dataclasses import dataclass
from typing import Optional, Dict, List, Pattern
from .models import PlatformCategory
import re


@dataclass
class PlatformDefinition:
    """Definition of a platform for username checking."""
    name: str
    url_template: str  # URL with {username} placeholder
    check_url: str  # URL to check for existence
    category: PlatformCategory
    tags: List[str]  # e.g., ["popular", "social", "developer"]
    username_regex: str = r"^[a-zA-Z0-9._-]{1,39}$"  # Default username pattern
    method: str = "GET"  # HTTP method
    headers: Optional[Dict[str, str]] = None
    not_found_indicators: List[str] = None  # Strings that indicate profile not found
    found_indicators: List[str] = None  # Strings that indicate profile exists
    status_code_check: bool = True  # Check HTTP status code
    expected_status_codes: List[int] = None  # Status codes that indicate profile exists
    redirect_check: bool = False  # Check if URL redirects (redirect = not found)
    redirect_to_signin: bool = False  # Redirect to signin page = profile exists but private
    extract_fields: Optional[Dict[str, str]] = None  # CSS/XPath selectors for data extraction
    rate_limit_wait: float = 1.0  # Seconds to wait between requests
    timeout: int = 10  # Request timeout in seconds

    def __post_init__(self):
        if self.not_found_indicators is None:
            self.not_found_indicators = []
        if self.found_indicators is None:
            self.found_indicators = []
        if self.expected_status_codes is None:
            self.expected_status_codes = [200]
        if self.headers is None:
            self.headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
        if self.extract_fields is None:
            self.extract_fields = {}


# Built-in platform database
PLATFORM_DATABASE: List[PlatformDefinition] = [
    # === Social Media ===
    PlatformDefinition(
        name="Twitter/X",
        url_template="https://x.com/{username}",
        check_url="https://x.com/{username}",
        category=PlatformCategory.SOCIAL_MEDIA,
        tags=["popular", "social", "microblog"],
        not_found_indicators=["Page not found", "This account doesn't exist", "user not found"],
        expected_status_codes=[200, 302],
        rate_limit_wait=1.5,
    ),
    PlatformDefinition(
        name="Instagram",
        url_template="https://www.instagram.com/{username}/",
        check_url="https://www.instagram.com/{username}/",
        category=PlatformCategory.SOCIAL_MEDIA,
        tags=["popular", "social", "photo"],
        not_found_indicators=["Sorry, this page isn't available", "Page Not Found", "user not found"],
        expected_status_codes=[200],
        rate_limit_wait=2.0,
    ),
    PlatformDefinition(
        name="Reddit",
        url_template="https://www.reddit.com/user/{username}",
        check_url="https://www.reddit.com/user/{username}",
        category=PlatformCategory.SOCIAL_MEDIA,
        tags=["popular", "social", "forum"],
        not_found_indicators=["page not found", "does not exist", "Reddit user"],
        expected_status_codes=[200],
        rate_limit_wait=1.5,
    ),
    PlatformDefinition(
        name="TikTok",
        url_template="https://www.tiktok.com/@{username}",
        check_url="https://www.tiktok.com/@{username}",
        category=PlatformCategory.SOCIAL_MEDIA,
        tags=["popular", "social", "video"],
        not_found_indicators=["Couldn't find this account", "page not found"],
        expected_status_codes=[200],
        rate_limit_wait=2.0,
    ),
    PlatformDefinition(
        name="LinkedIn",
        url_template="https://www.linkedin.com/in/{username}",
        check_url="https://www.linkedin.com/in/{username}",
        category=PlatformCategory.PROFESSIONAL,
        tags=["popular", "professional", "networking"],
        not_found_indicators=["profile not found", "Page not found", "LinkedIn"],
        expected_status_codes=[200, 302],
        rate_limit_wait=2.0,
    ),
    PlatformDefinition(
        name="Facebook",
        url_template="https://www.facebook.com/{username}",
        check_url="https://www.facebook.com/{username}",
        category=PlatformCategory.SOCIAL_MEDIA,
        tags=["popular", "social"],
        not_found_indicators=["This page isn't available", "page not found", "Content Not Found"],
        expected_status_codes=[200],
        rate_limit_wait=2.0,
    ),
    PlatformDefinition(
        name="Pinterest",
        url_template="https://www.pinterest.com/{username}/",
        check_url="https://www.pinterest.com/{username}/",
        category=PlatformCategory.SOCIAL_MEDIA,
        tags=["social", "image"],
        not_found_indicators=["page not found", "not found", "Pinterest"],
        expected_status_codes=[200],
        rate_limit_wait=1.5,
    ),
    PlatformDefinition(
        name="Tumblr",
        url_template="https://{username}.tumblr.com",
        check_url="https://{username}.tumblr.com",
        category=PlatformCategory.SOCIAL_MEDIA,
        tags=["social", "blog", "microblog"],
        not_found_indicators=["Nothing here", "not found", "Tumblr"],
        expected_status_codes=[200],
        rate_limit_wait=1.5,
    ),
    PlatformDefinition(
        name="Snapchat",
        url_template="https://www.snapchat.com/add/{username}",
        check_url="https://www.snapchat.com/add/{username}",
        category=PlatformCategory.SOCIAL_MEDIA,
        tags=["social", "messaging"],
        not_found_indicators=["not found", "page not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.5,
    ),
    PlatformDefinition(
        name="Medium",
        url_template="https://medium.com/@{username}",
        check_url="https://medium.com/@{username}",
        category=PlatformCategory.BLOG,
        tags=["popular", "blog", "writing"],
        not_found_indicators=["page not found", "Not Found", "404"],
        expected_status_codes=[200],
        rate_limit_wait=1.5,
    ),

    # === Developer Platforms ===
    PlatformDefinition(
        name="GitHub",
        url_template="https://github.com/{username}",
        check_url="https://github.com/{username}",
        category=PlatformCategory.DEVELOPER,
        tags=["popular", "developer", "code"],
        not_found_indicators=["page not found", "404: Not Found", "isn't a registered user"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="GitLab",
        url_template="https://gitlab.com/{username}",
        check_url="https://gitlab.com/{username}",
        category=PlatformCategory.DEVELOPER,
        tags=["popular", "developer", "code"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Stack Overflow",
        url_template="https://stackoverflow.com/users/{username}",
        check_url="https://stackoverflow.com/users/{username}",
        category=PlatformCategory.DEVELOPER,
        tags=["popular", "developer", "qa"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.5,
    ),
    PlatformDefinition(
        name="Dev.to",
        url_template="https://dev.to/{username}",
        check_url="https://dev.to/{username}",
        category=PlatformCategory.DEVELOPER,
        tags=["developer", "blog", "social"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="CodePen",
        url_template="https://codepen.io/{username}",
        check_url="https://codepen.io/{username}",
        category=PlatformCategory.DEVELOPER,
        tags=["developer", "frontend", "code"],
        not_found_indicators=["page not found", "404", "CodePen"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="npm",
        url_template="https://www.npmjs.com/~{username}",
        check_url="https://www.npmjs.com/~{username}",
        category=PlatformCategory.DEVELOPER,
        tags=["developer", "package"],
        not_found_indicators=["page not found", "404", "npm"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="PyPI",
        url_template="https://pypi.org/user/{username}/",
        check_url="https://pypi.org/user/{username}/",
        category=PlatformCategory.DEVELOPER,
        tags=["developer", "package", "python"],
        not_found_indicators=["page not found", "404", "PyPI"],
        expected_status_codes=[200, 404],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Docker Hub",
        url_template="https://hub.docker.com/u/{username}",
        check_url="https://hub.docker.com/u/{username}",
        category=PlatformCategory.DEVELOPER,
        tags=["developer", "docker", "container"],
        not_found_indicators=["page not found", "404", "Docker Hub"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Hashnode",
        url_template="https://{username}.hashnode.dev",
        check_url="https://{username}.hashnode.dev",
        category=PlatformCategory.DEVELOPER,
        tags=["developer", "blog"],
        not_found_indicators=["page not found", "404", "Hashnode"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Replit",
        url_template="https://replit.com/@{username}",
        check_url="https://replit.com/@{username}",
        category=PlatformCategory.DEVELOPER,
        tags=["developer", "ide", "cloud"],
        not_found_indicators=["page not found", "404", "Replit"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),

    # === Gaming ===
    PlatformDefinition(
        name="Steam",
        url_template="https://steamcommunity.com/id/{username}",
        check_url="https://steamcommunity.com/id/{username}",
        category=PlatformCategory.GAMING,
        tags=["popular", "gaming"],
        not_found_indicators=["page not found", "Sorry", "Steam Community"],
        expected_status_codes=[200],
        rate_limit_wait=1.5,
    ),
    PlatformDefinition(
        name="Twitch",
        url_template="https://www.twitch.tv/{username}",
        check_url="https://www.twitch.tv/{username}",
        category=PlatformCategory.GAMING,
        tags=["popular", "gaming", "streaming"],
        not_found_indicators=["page not found", "doesn't exist", "twitch"],
        expected_status_codes=[200],
        rate_limit_wait=1.5,
    ),
    PlatformDefinition(
        name="YouTube",
        url_template="https://www.youtube.com/@{username}",
        check_url="https://www.youtube.com/@{username}",
        category=PlatformCategory.VIDEO,
        tags=["popular", "video", "streaming"],
        not_found_indicators=["page not found", "Not Found", "404"],
        expected_status_codes=[200],
        rate_limit_wait=1.5,
    ),
    PlatformDefinition(
        name="Chess.com",
        url_template="https://www.chess.com/member/{username}",
        check_url="https://www.chess.com/member/{username}",
        category=PlatformCategory.GAMING,
        tags=["gaming", "chess"],
        not_found_indicators=["page not found", "not found", "404"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Lichess",
        url_template="https://lichess.org/@/{username}",
        check_url="https://lichess.org/@/{username}",
        category=PlatformCategory.GAMING,
        tags=["gaming", "chess", "open_source"],
        not_found_indicators=["page not found", "not found", "404"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),

    # === Video & Content ===
    PlatformDefinition(
        name="Vimeo",
        url_template="https://vimeo.com/{username}",
        check_url="https://vimeo.com/{username}",
        category=PlatformCategory.VIDEO,
        tags=["video"],
        not_found_indicators=["page not found", "404", "doesn't exist"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Dailymotion",
        url_template="https://www.dailymotion.com/{username}",
        check_url="https://www.dailymotion.com/{username}",
        category=PlatformCategory.VIDEO,
        tags=["video"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),

    # === Music ===
    PlatformDefinition(
        name="Spotify",
        url_template="https://open.spotify.com/user/{username}",
        check_url="https://open.spotify.com/user/{username}",
        category=PlatformCategory.MUSIC,
        tags=["popular", "music"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="SoundCloud",
        url_template="https://soundcloud.com/{username}",
        check_url="https://soundcloud.com/{username}",
        category=PlatformCategory.MUSIC,
        tags=["popular", "music"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Last.fm",
        url_template="https://www.last.fm/user/{username}",
        check_url="https://www.last.fm/user/{username}",
        category=PlatformCategory.MUSIC,
        tags=["music", "social"],
        not_found_indicators=["page not found", "404", "Not Found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),

    # === Image ===
    PlatformDefinition(
        name="Flickr",
        url_template="https://www.flickr.com/people/{username}",
        check_url="https://www.flickr.com/people/{username}",
        category=PlatformCategory.IMAGE,
        tags=["image", "photo"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Unsplash",
        url_template="https://unsplash.com/@{username}",
        check_url="https://unsplash.com/@{username}",
        category=PlatformCategory.IMAGE,
        tags=["image", "photo"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="DeviantArt",
        url_template="https://www.deviantart.com/{username}",
        check_url="https://www.deviantart.com/{username}",
        category=PlatformCategory.IMAGE,
        tags=["image", "art", "social"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Behance",
        url_template="https://www.behance.net/{username}",
        check_url="https://www.behance.net/{username}",
        category=PlatformCategory.IMAGE,
        tags=["image", "design", "professional"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Dribbble",
        url_template="https://dribbble.com/{username}",
        check_url="https://dribbble.com/{username}",
        category=PlatformCategory.IMAGE,
        tags=["image", "design"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),

    # === Forum ===
    PlatformDefinition(
        name="Hacker News",
        url_template="https://news.ycombinator.com/user?id={username}",
        check_url="https://news.ycombinator.com/user?id={username}",
        category=PlatformCategory.FORUM,
        tags=["popular", "forum", "tech"],
        not_found_indicators=["No such user", "page not found", "404"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Quora",
        url_template="https://www.quora.com/profile/{username}",
        check_url="https://www.quora.com/profile/{username}",
        category=PlatformCategory.FORUM,
        tags=["popular", "forum", "qa"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.5,
    ),
    PlatformDefinition(
        name="Discourse (Common)",
        url_template="https://discourse.example.com/u/{username}/summary",
        check_url="https://meta.discourse.org/u/{username}/summary",
        category=PlatformCategory.FORUM,
        tags=["forum", "developer"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),

    # === Blog ===
    PlatformDefinition(
        name="WordPress",
        url_template="https://{username}.wordpress.com",
        check_url="https://{username}.wordpress.com",
        category=PlatformCategory.BLOG,
        tags=["popular", "blog"],
        not_found_indicators=["page not found", "404", "do not exist"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Blogger",
        url_template="https://{username}.blogspot.com",
        check_url="https://{username}.blogspot.com",
        category=PlatformCategory.BLOG,
        tags=["blog"],
        not_found_indicators=["page not found", "404", "Blog not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Substack",
        url_template="https://{username}.substack.com",
        check_url="https://{username}.substack.com",
        category=PlatformCategory.BLOG,
        tags=["blog", "newsletter"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),

    # === Professional ===
    PlatformDefinition(
        name="About.me",
        url_template="https://about.me/{username}",
        check_url="https://about.me/{username}",
        category=PlatformCategory.PROFESSIONAL,
        tags=["professional", "personal"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Gravatar",
        url_template="https://gravatar.com/{username}",
        check_url="https://gravatar.com/{username}",
        category=PlatformCategory.PROFESSIONAL,
        tags=["professional", "avatar"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Keybase",
        url_template="https://keybase.io/{username}",
        check_url="https://keybase.io/{username}",
        category=PlatformCategory.PROFESSIONAL,
        tags=["professional", "security", "identity"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),

    # === E-Commerce ===
    PlatformDefinition(
        name="Etsy",
        url_template="https://www.etsy.com/shop/{username}",
        check_url="https://www.etsy.com/shop/{username}",
        category=PlatformCategory.ECOMMERCE,
        tags=["ecommerce", "crafts"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.5,
    ),

    # === Other / Misc ===
    PlatformDefinition(
        name="Archive.org",
        url_template="https://archive.org/details/@{username}",
        check_url="https://archive.org/details/@{username}",
        category=PlatformCategory.OTHER,
        tags=["archive", "data"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Mastodon (mastodon.social)",
        url_template="https://mastodon.social/@{username}",
        check_url="https://mastodon.social/@{username}",
        category=PlatformCategory.SOCIAL_MEDIA,
        tags=["social", "federated", "microblog"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Threads",
        url_template="https://www.threads.net/@{username}",
        check_url="https://www.threads.net/@{username}",
        category=PlatformCategory.SOCIAL_MEDIA,
        tags=["social", "meta", "microblog"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.5,
    ),
    PlatformDefinition(
        name="Bluesky",
        url_template="https://bsky.app/profile/{username}",
        check_url="https://bsky.app/profile/{username}",
        category=PlatformCategory.SOCIAL_MEDIA,
        tags=["social", "decentralized", "microblog"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="XING",
        url_template="https://www.xing.com/profile/{username}",
        check_url="https://www.xing.com/profile/{username}",
        category=PlatformCategory.PROFESSIONAL,
        tags=["professional", "networking"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.5,
    ),
    PlatformDefinition(
        name="Crunchyroll",
        url_template="https://www.crunchyroll.com/user/{username}",
        check_url="https://www.crunchyroll.com/user/{username}",
        category=PlatformCategory.VIDEO,
        tags=["video", "anime"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Patreon",
        url_template="https://www.patreon.com/{username}",
        check_url="https://www.patreon.com/{username}",
        category=PlatformCategory.OTHER,
        tags=["creator", "funding"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="BuyMeACoffee",
        url_template="https://www.buymeacoffee.com/{username}",
        check_url="https://www.buymeacoffee.com/{username}",
        category=PlatformCategory.OTHER,
        tags=["creator", "funding"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Ko-fi",
        url_template="https://ko-fi.com/{username}",
        check_url="https://ko-fi.com/{username}",
        category=PlatformCategory.OTHER,
        tags=["creator", "funding"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="SlideShare",
        url_template="https://www.slideshare.net/{username}",
        check_url="https://www.slideshare.net/{username}",
        category=PlatformCategory.PROFESSIONAL,
        tags=["professional", "presentation"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
    PlatformDefinition(
        name="Meetup",
        url_template="https://www.meetup.com/members/{username}",
        check_url="https://www.meetup.com/members/{username}",
        category=PlatformCategory.PROFESSIONAL,
        tags=["professional", "social", "events"],
        not_found_indicators=["page not found", "404", "not found"],
        expected_status_codes=[200],
        rate_limit_wait=1.0,
    ),
]


def get_platforms_by_category(category: PlatformCategory) -> List[PlatformDefinition]:
    """Get all platforms in a specific category."""
    return [p for p in PLATFORM_DATABASE if p.category == category]


def get_platforms_by_tags(tags: List[str], match_all: bool = False) -> List[PlatformDefinition]:
    """Get platforms that match given tags."""
    result = []
    for platform in PLATFORM_DATABASE:
        if match_all:
            if all(tag in platform.tags for tag in tags):
                result.append(platform)
        else:
            if any(tag in platform.tags for tag in tags):
                result.append(platform)
    return result


def get_popular_platforms() -> List[PlatformDefinition]:
    """Get only popular platforms (tagged with 'popular')."""
    return get_platforms_by_tags(["popular"])


def search_platforms(query: str) -> List[PlatformDefinition]:
    """Search platforms by name or tags."""
    query_lower = query.lower()
    return [
        p for p in PLATFORM_DATABASE
        if query_lower in p.name.lower() or any(query_lower in tag for tag in p.tags)
    ]


def get_all_platform_names() -> List[str]:
    """Get all platform names."""
    return [p.name for p in PLATFORM_DATABASE]


def get_platform_count() -> int:
    """Get total number of platforms."""
    return len(PLATFORM_DATABASE)
