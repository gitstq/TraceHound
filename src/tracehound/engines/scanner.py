"""
Async scanning engine for TraceHound.
Handles concurrent platform checking with rate limiting and error handling.
"""

import asyncio
import time
import re
import ssl
from typing import List, Optional, Set, Callable
from urllib.parse import urlparse

import aiohttp

from ..core.models import PlatformProfile, PlatformStatus, ScanResult, AssociatedAccount
from ..core.platforms import PlatformDefinition, PLATFORM_DATABASE


class ScanEngine:
    """Async scanning engine for checking usernames across platforms."""

    def __init__(
        self,
        max_concurrent: int = 10,
        timeout: int = 15,
        proxy: Optional[str] = None,
        user_agent: Optional[str] = None,
        verify_ssl: bool = True,
        on_platform_checked: Optional[Callable] = None,
    ):
        """
        Initialize the scan engine.

        Args:
            max_concurrent: Maximum number of concurrent requests
            timeout: Request timeout in seconds
            proxy: Proxy URL (e.g., "http://127.0.0.1:7890")
            user_agent: Custom User-Agent header
            verify_ssl: Whether to verify SSL certificates
            on_platform_checked: Callback function called after each platform check
        """
        self.max_concurrent = max_concurrent
        self.timeout = timeout
        self.proxy = proxy
        self.user_agent = user_agent or (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
        self.verify_ssl = verify_ssl
        self.on_platform_checked = on_platform_checked
        self._semaphore = asyncio.Semaphore(max_concurrent)
        self._session: Optional[aiohttp.ClientSession] = None
        self._checked_count = 0
        self._total_count = 0

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create the HTTP session."""
        if self._session is None or self._session.closed:
            connector = aiohttp.TCPConnector(
                ssl=None if self.verify_ssl else False,
                limit=self.max_concurrent,
                limit_per_host=5,
            )
            headers = {"User-Agent": self.user_agent}
            self._session = aiohttp.ClientSession(
                connector=connector,
                headers=headers,
                timeout=aiohttp.ClientTimeout(total=self.timeout),
            )
        return self._session

    async def close(self):
        """Close the HTTP session."""
        if self._session and not self._session.closed:
            await self._session.close()

    async def _check_single_platform(
        self,
        platform: PlatformDefinition,
        username: str,
    ) -> PlatformProfile:
        """
        Check a single platform for the given username.

        Args:
            platform: Platform definition
            username: Username to check

        Returns:
            PlatformProfile with check results
        """
        check_url = platform.check_url.replace("{username}", username)
        profile_url = platform.url_template.replace("{username}", username)
        start_time = time.time()

        try:
            async with self._semaphore:
                session = await self._get_session()
                kwargs = {}
                if self.proxy:
                    kwargs["proxy"] = self.proxy

                async with session.get(
                    check_url,
                    allow_redirects=True,
                    **kwargs,
                ) as response:
                    response_time = (time.time() - start_time) * 1000
                    status_code = response.status
                    body = await response.text()
                    body_lower = body.lower()
                    final_url = str(response.url)

                    # Check for redirects to sign-in pages (profile exists but private)
                    if platform.redirect_to_signin:
                        if "login" in final_url.lower() or "signin" in final_url.lower():
                            profile = PlatformProfile(
                                platform_name=platform.name,
                                platform_url=profile_url,
                                status=PlatformStatus.FOUND,
                                username=username,
                                response_time_ms=round(response_time, 2),
                                category=platform.category,
                            )
                            return profile

                    # Check if redirected to a different URL (indicates not found)
                    if platform.redirect_check:
                        parsed_check = urlparse(check_url)
                        parsed_final = urlparse(final_url)
                        if parsed_check.netloc != parsed_final.netloc or \
                           parsed_check.path != parsed_final.path:
                            profile = PlatformProfile(
                                platform_name=platform.name,
                                platform_url=profile_url,
                                status=PlatformStatus.NOT_FOUND,
                                username=username,
                                response_time_ms=round(response_time, 2),
                                category=platform.category,
                            )
                            return profile

                    # Check status code
                    if platform.status_code_check:
                        if status_code == 429:
                            profile = PlatformProfile(
                                platform_name=platform.name,
                                platform_url=profile_url,
                                status=PlatformStatus.RATE_LIMITED,
                                username=username,
                                response_time_ms=round(response_time, 2),
                                category=platform.category,
                            )
                            return profile

                        if status_code not in platform.expected_status_codes:
                            # Some platforms return 404 for not found
                            if status_code == 404:
                                profile = PlatformProfile(
                                    platform_name=platform.name,
                                    platform_url=profile_url,
                                    status=PlatformStatus.NOT_FOUND,
                                    username=username,
                                    response_time_ms=round(response_time, 2),
                                    category=platform.category,
                                )
                                return profile
                            # Other status codes might indicate found or error
                            if status_code >= 500:
                                profile = PlatformProfile(
                                    platform_name=platform.name,
                                    platform_url=profile_url,
                                    status=PlatformStatus.ERROR,
                                    username=username,
                                    response_time_ms=round(response_time, 2),
                                    category=platform.category,
                                    extra_data={"status_code": status_code},
                                )
                                return profile

                    # Check for "not found" indicators in response body
                    for indicator in platform.not_found_indicators:
                        if indicator.lower() in body_lower:
                            profile = PlatformProfile(
                                platform_name=platform.name,
                                platform_url=profile_url,
                                status=PlatformStatus.NOT_FOUND,
                                username=username,
                                response_time_ms=round(response_time, 2),
                                category=platform.category,
                            )
                            return profile

                    # Check for "found" indicators in response body
                    found_by_indicator = False
                    for indicator in platform.found_indicators:
                        if indicator.lower() in body_lower:
                            found_by_indicator = True
                            break

                    # If we get here with a 200 status and no "not found" indicators,
                    # the profile likely exists
                    if status_code == 200 and not found_by_indicator:
                        # Additional heuristic: check if page title contains username
                        # or if the page has substantial content
                        page_title_match = re.search(
                            r'<title[^>]*>(.*?)</title>', body, re.IGNORECASE
                        )
                        page_title = ""
                        if page_title_match:
                            page_title = page_title_match.group(1).strip()

                        # Extract basic info from page
                        display_name = self._extract_display_name(body, username)
                        bio = self._extract_bio(body)

                        profile = PlatformProfile(
                            platform_name=platform.name,
                            platform_url=profile_url,
                            status=PlatformStatus.FOUND,
                            username=username,
                            display_name=display_name,
                            bio=bio,
                            response_time_ms=round(response_time, 2),
                            category=platform.category,
                            extra_data={"status_code": status_code, "page_title": page_title},
                        )
                        return profile

                    # Default: if status is expected and no not-found indicators, assume found
                    if status_code in platform.expected_status_codes:
                        profile = PlatformProfile(
                            platform_name=platform.name,
                            platform_url=profile_url,
                            status=PlatformStatus.FOUND,
                            username=username,
                            response_time_ms=round(response_time, 2),
                            category=platform.category,
                        )
                        return profile

                    # Default: not found
                    profile = PlatformProfile(
                        platform_name=platform.name,
                        platform_url=profile_url,
                        status=PlatformStatus.NOT_FOUND,
                        username=username,
                        response_time_ms=round(response_time, 2),
                        category=platform.category,
                    )
                    return profile

        except asyncio.TimeoutError:
            profile = PlatformProfile(
                platform_name=platform.name,
                platform_url=profile_url,
                status=PlatformStatus.TIMEOUT,
                username=username,
                response_time_ms=round((time.time() - start_time) * 1000, 2),
                category=platform.category,
            )
            return profile
        except aiohttp.ClientError as e:
            profile = PlatformProfile(
                platform_name=platform.name,
                platform_url=profile_url,
                status=PlatformStatus.ERROR,
                username=username,
                response_time_ms=round((time.time() - start_time) * 1000, 2),
                category=platform.category,
                extra_data={"error": str(e)},
            )
            return profile
        except Exception as e:
            profile = PlatformProfile(
                platform_name=platform.name,
                platform_url=profile_url,
                status=PlatformStatus.ERROR,
                username=username,
                response_time_ms=round((time.time() - start_time) * 1000, 2),
                category=platform.category,
                extra_data={"error": str(e)},
            )
            return profile

    def _extract_display_name(self, html: str, username: str) -> Optional[str]:
        """Try to extract display name from HTML."""
        # Common patterns for display names in meta tags
        patterns = [
            r'<meta[^>]*name=["\']og:title["\'][^>]*content=["\']([^"\']+)["\']',
            r'<meta[^>]*content=["\']([^"\']+)["\'][^>]*name=["\']og:title["\']',
            r'<meta[^>]*name=["\']twitter:title["\'][^>]*content=["\']([^"\']+)["\']',
            r'<meta[^>]*property=["\']og:title["\'][^>]*content=["\']([^"\']+)["\']',
        ]
        for pattern in patterns:
            match = re.search(pattern, html, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                # Filter out generic titles
                if name and name.lower() != username.lower() and len(name) > 1:
                    if "page not found" not in name.lower() and "404" not in name.lower():
                        return name
        return None

    def _extract_bio(self, html: str) -> Optional[str]:
        """Try to extract bio/description from HTML."""
        patterns = [
            r'<meta[^>]*name=["\']description["\'][^>]*content=["\']([^"\']+)["\']',
            r'<meta[^>]*content=["\']([^"\']+)["\'][^>]*name=["\']description["\']',
            r'<meta[^>]*name=["\']og:description["\'][^>]*content=["\']([^"\']+)["\']',
            r'<meta[^>]*property=["\']og:description["\'][^>]*content=["\']([^"\']+)["\']',
        ]
        for pattern in patterns:
            match = re.search(pattern, html, re.IGNORECASE)
            if match:
                desc = match.group(1).strip()
                if desc and len(desc) > 5:
                    if "page not found" not in desc.lower() and "404" not in desc.lower():
                        return desc[:500]  # Limit bio length
        return None

    async def scan(
        self,
        username: str,
        platforms: Optional[List[PlatformDefinition]] = None,
        categories: Optional[List[str]] = None,
        tags: Optional[List[str]] = None,
        recursive: bool = False,
        max_recursive_depth: int = 1,
    ) -> ScanResult:
        """
        Scan for username across platforms.

        Args:
            username: Username to search for
            platforms: Specific platforms to check (None = all)
            categories: Filter by platform categories
            tags: Filter by platform tags
            recursive: Enable recursive association discovery
            max_recursive_depth: Maximum depth for recursive scanning

        Returns:
            ScanResult with all findings
        """
        from ..core.platforms import get_platforms_by_tags, get_platforms_by_category

        if platforms is None:
            platforms = PLATFORM_DATABASE.copy()

        # Apply filters
        if categories:
            from ..core.models import PlatformCategory
            filtered = []
            for p in platforms:
                if p.category.value in categories:
                    filtered.append(p)
            platforms = filtered

        if tags:
            filtered = []
            for p in platforms:
                if any(tag in p.tags for tag in tags):
                    filtered.append(p)
            platforms = filtered

        self._total_count = len(platforms)
        self._checked_count = 0

        result = ScanResult(target_username=username)

        # Create tasks for all platforms
        tasks = []
        for platform in platforms:
            # Respect rate limiting
            task = asyncio.create_task(
                self._check_platform_with_rate_limit(platform, username, result)
            )
            tasks.append(task)

        # Wait for all tasks to complete
        await asyncio.gather(*tasks, return_exceptions=True)

        # Recursive association discovery
        if recursive and max_recursive_depth > 0:
            await self._recursive_discovery(result, max_recursive_depth)

        result.finalize()
        return result

    async def _check_platform_with_rate_limit(
        self,
        platform: PlatformDefinition,
        username: str,
        result: ScanResult,
    ):
        """Check a platform with rate limiting."""
        try:
            # Apply per-platform rate limit
            if platform.rate_limit_wait > 0:
                await asyncio.sleep(platform.rate_limit_wait)

            profile = await self._check_single_platform(platform, username)
            result.add_profile(profile)
            self._checked_count += 1

            # Call callback if provided
            if self.on_platform_checked:
                self.on_platform_checked(profile, self._checked_count, self._total_count)
        except Exception as e:
            # Create error profile
            profile = PlatformProfile(
                platform_name=platform.name,
                platform_url=platform.url_template.replace("{username}", username),
                status=PlatformStatus.ERROR,
                username=username,
                category=platform.category,
                extra_data={"error": str(e)},
            )
            result.add_profile(profile)
            self._checked_count += 1

    async def _recursive_discovery(
        self,
        result: ScanResult,
        max_depth: int,
    ):
        """
        Discover associated accounts from found profiles.
        Extracts usernames mentioned in bios and checks them.
        """
        found_profiles = result.get_found_profiles()
        discovered_usernames: Set[str] = set()

        for profile in found_profiles:
            if profile.bio:
                # Extract @mentions from bio
                mentions = re.findall(r'@(\w{2,39})', profile.bio)
                for mention in mentions:
                    if mention.lower() != result.target_username.lower():
                        discovered_usernames.add(mention)

            if profile.website:
                # Extract usernames from common URL patterns
                url_patterns = [
                    r'github\.com/([^/]+)',
                    r'twitter\.com/([^/]+)',
                    r'x\.com/([^/]+)',
                    r'linkedin\.com/in/([^/]+)',
                ]
                for pattern in url_patterns:
                    matches = re.findall(pattern, profile.website, re.IGNORECASE)
                    for match in matches:
                        if match.lower() != result.target_username.lower():
                            discovered_usernames.add(match)

        # Check discovered usernames on a subset of platforms
        if discovered_usernames and max_depth > 0:
            popular_platforms = [p for p in PLATFORM_DATABASE if "popular" in p.tags][:10]
            for discovered_username in list(discovered_usernames)[:5]:  # Limit to 5
                for platform in popular_platforms:
                    try:
                        profile = await self._check_single_platform(platform, discovered_username)
                        if profile.status == PlatformStatus.FOUND:
                            result.associated_accounts.append(
                                AssociatedAccount(
                                    username=discovered_username,
                                    platform_name=platform.name,
                                    platform_url=profile.platform_url,
                                    source_platform="recursive_discovery",
                                    confidence=0.5,
                                )
                            )
                    except Exception:
                        pass
