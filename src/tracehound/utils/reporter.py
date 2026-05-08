"""
Report generator for TraceHound.
Supports JSON, HTML, CSV, and Markdown report formats.
"""

import json
import csv
import io
from datetime import datetime
from typing import Optional, List

from ..core.models import ScanResult, PlatformProfile, PlatformStatus, PlatformCategory


class ReportGenerator:
    """Generates scan reports in multiple formats."""

    def __init__(self, result: ScanResult):
        """
        Initialize the report generator.

        Args:
            result: ScanResult to generate report from
        """
        self.result = result

    def generate_json(self, indent: int = 2) -> str:
        """Generate JSON report."""
        return self.result.to_json(indent=indent)

    def generate_csv(self) -> str:
        """Generate CSV report."""
        output = io.StringIO()
        writer = csv.writer(output)

        # Header
        writer.writerow([
            "Platform", "Status", "Username", "Display Name",
            "Bio", "URL", "Category", "Response Time (ms)", "Checked At"
        ])

        # Data rows
        for profile in self.result.profiles:
            writer.writerow([
                profile.platform_name,
                profile.status.value,
                profile.username,
                profile.display_name or "",
                (profile.bio or "")[:200],
                profile.platform_url,
                profile.category.value,
                profile.response_time_ms or "",
                profile.checked_at,
            ])

        return output.getvalue()

    def generate_markdown(self) -> str:
        """Generate Markdown report."""
        lines = []
        found = self.result.get_found_profiles()
        not_found = [p for p in self.result.profiles if p.status == PlatformStatus.NOT_FOUND]
        errors = [p for p in self.result.profiles if p.status in (
            PlatformStatus.ERROR, PlatformStatus.TIMEOUT, PlatformStatus.RATE_LIMITED
        )]

        # Header
        lines.append(f"# 🐕 TraceHound Scan Report")
        lines.append("")
        lines.append(f"**Target Username:** `{self.result.target_username}`")
        lines.append(f"**Scan Date:** {self.result.scan_started_at}")
        lines.append(f"**Duration:** {self.result.scan_duration_seconds}s")
        lines.append(f"**Platforms Checked:** {self.result.total_platforms_checked}")
        lines.append(f"**Profiles Found:** {self.result.total_found}")
        lines.append(f"**Errors:** {self.result.total_errors}")
        lines.append("")

        # Summary
        lines.append("## 📊 Summary")
        lines.append("")
        lines.append(f"| Metric | Value |")
        lines.append(f"|--------|-------|")
        lines.append(f"| Total Platforms | {self.result.total_platforms_checked} |")
        lines.append(f"| Found | ✅ {self.result.total_found} |")
        lines.append(f"| Not Found | ❌ {len(not_found)} |")
        lines.append(f"| Errors | ⚠️ {len(errors)} |")
        lines.append(f"| Scan Duration | {self.result.scan_duration_seconds}s |")
        lines.append("")

        # Found profiles by category
        if found:
            lines.append("## ✅ Found Profiles")
            lines.append("")

            by_category = {}
            for profile in found:
                cat = profile.category.value.replace("_", " ").title()
                if cat not in by_category:
                    by_category[cat] = []
                by_category[cat].append(profile)

            for category, profiles in sorted(by_category.items()):
                lines.append(f"### {category}")
                lines.append("")
                lines.append("| Platform | Username | Display Name | URL |")
                lines.append("|----------|----------|-------------|-----|")
                for p in profiles:
                    display = p.display_name or "-"
                    lines.append(f"| {p.platform_name} | `{p.username}` | {display} | [Link]({p.platform_url}) |")
                lines.append("")

            # Detailed profiles
            lines.append("## 📋 Profile Details")
            lines.append("")
            for profile in found:
                lines.append(f"### {profile.platform_name}")
                lines.append("")
                lines.append(f"- **URL:** {profile.platform_url}")
                if profile.display_name:
                    lines.append(f"- **Display Name:** {profile.display_name}")
                if profile.bio:
                    lines.append(f"- **Bio:** {profile.bio[:300]}")
                if profile.website:
                    lines.append(f"- **Website:** {profile.website}")
                if profile.location:
                    lines.append(f"- **Location:** {profile.location}")
                if profile.followers_count is not None:
                    lines.append(f"- **Followers:** {profile.followers_count}")
                lines.append(f"- **Category:** {profile.category.value}")
                lines.append(f"- **Response Time:** {profile.response_time_ms}ms")
                lines.append("")

        # Associated accounts
        if self.result.associated_accounts:
            lines.append("## 🔗 Associated Accounts")
            lines.append("")
            lines.append("| Username | Platform | Source | Confidence | URL |")
            lines.append("|----------|----------|--------|------------|-----|")
            for acc in self.result.associated_accounts:
                lines.append(
                    f"| `{acc.username}` | {acc.platform_name} | "
                    f"{acc.source_platform} | {acc.confidence:.0%} | [Link]({acc.platform_url}) |"
                )
            lines.append("")

        # Errors
        if errors:
            lines.append("## ⚠️ Errors & Issues")
            lines.append("")
            lines.append("| Platform | Status | Details |")
            lines.append("|----------|--------|---------|")
            for p in errors:
                details = p.extra_data.get("error", "") if p.extra_data else ""
                lines.append(f"| {p.platform_name} | {p.status.value} | {details} |")
            lines.append("")

        # Footer
        lines.append("---")
        lines.append(f"*Generated by TraceHound v1.0.0 on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")

        return "\n".join(lines)

    def generate_html(self) -> str:
        """Generate HTML report with styling."""
        found = self.result.get_found_profiles()
        not_found = [p for p in self.result.profiles if p.status == PlatformStatus.NOT_FOUND]
        errors = [p for p in self.result.profiles if p.status in (
            PlatformStatus.ERROR, PlatformStatus.TIMEOUT, PlatformStatus.RATE_LIMITED
        )]

        # Category colors
        cat_colors = {
            "social_media": "#1DA1F2",
            "developer": "#6e40c9",
            "gaming": "#5865F2",
            "forum": "#FF6600",
            "blog": "#FF4500",
            "video": "#FF0000",
            "music": "#1DB954",
            "image": "#E1306C",
            "ecommerce": "#F56C00",
            "professional": "#0077B5",
            "other": "#6B7280",
        }

        # Build found profiles HTML
        found_html = ""
        for profile in found:
            color = cat_colors.get(profile.category.value, "#6B7280")
            found_html += f"""
            <div class="profile-card" style="border-left: 4px solid {color};">
                <div class="profile-header">
                    <span class="platform-name">{profile.platform_name}</span>
                    <span class="category-badge" style="background: {color};">{profile.category.value}</span>
                </div>
                <div class="profile-url">
                    <a href="{profile.platform_url}" target="_blank">{profile.platform_url}</a>
                </div>
                {"<div class='profile-detail'><strong>Display Name:</strong> " + profile.display_name + "</div>" if profile.display_name else ""}
                {"<div class='profile-detail'><strong>Bio:</strong> " + (profile.bio[:200] + "..." if len(profile.bio or "") > 200 else profile.bio or "") + "</div>" if profile.bio else ""}
                {"<div class='profile-detail'><strong>Website:</strong> <a href='" + profile.website + "' target='_blank'>" + profile.website + "</a></div>" if profile.website else ""}
                <div class="profile-meta">
                    <span>⏱ {profile.response_time_ms}ms</span>
                </div>
            </div>
            """

        # Build errors HTML
        errors_html = ""
        for p in errors:
            details = p.extra_data.get("error", "Unknown error") if p.extra_data else "Unknown error"
            errors_html += f"""
            <tr>
                <td>{p.platform_name}</td>
                <td><span class="status-error">{p.status.value}</span></td>
                <td class="error-detail">{details}</td>
            </tr>
            """

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>TraceHound Report - {self.result.target_username}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            line-height: 1.6;
            padding: 2rem;
        }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        .header {{
            text-align: center;
            padding: 2rem;
            margin-bottom: 2rem;
            background: linear-gradient(135deg, #1e293b, #334155);
            border-radius: 12px;
            border: 1px solid #334155;
        }}
        .header h1 {{
            font-size: 2rem;
            margin-bottom: 0.5rem;
            background: linear-gradient(135deg, #60a5fa, #a78bfa);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        .header .subtitle {{ color: #94a3b8; }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
            margin-bottom: 2rem;
        }}
        .stat-card {{
            background: #1e293b;
            padding: 1.5rem;
            border-radius: 8px;
            border: 1px solid #334155;
            text-align: center;
        }}
        .stat-value {{
            font-size: 2rem;
            font-weight: bold;
            margin-bottom: 0.25rem;
        }}
        .stat-value.found {{ color: #4ade80; }}
        .stat-value.not-found {{ color: #f87171; }}
        .stat-value.errors {{ color: #fbbf24; }}
        .stat-value.total {{ color: #60a5fa; }}
        .stat-label {{ color: #94a3b8; font-size: 0.875rem; }}
        .section {{
            background: #1e293b;
            border-radius: 12px;
            border: 1px solid #334155;
            padding: 1.5rem;
            margin-bottom: 1.5rem;
        }}
        .section h2 {{
            font-size: 1.25rem;
            margin-bottom: 1rem;
            color: #e2e8f0;
        }}
        .profiles-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
            gap: 1rem;
        }}
        .profile-card {{
            background: #0f172a;
            border-radius: 8px;
            padding: 1rem;
            border: 1px solid #334155;
        }}
        .profile-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.5rem;
        }}
        .platform-name {{ font-weight: bold; font-size: 1.1rem; }}
        .category-badge {{
            font-size: 0.75rem;
            padding: 0.125rem 0.5rem;
            border-radius: 9999px;
            color: white;
        }}
        .profile-url a {{
            color: #60a5fa;
            text-decoration: none;
            font-size: 0.875rem;
        }}
        .profile-url a:hover {{ text-decoration: underline; }}
        .profile-detail {{
            font-size: 0.875rem;
            color: #94a3b8;
            margin-top: 0.25rem;
        }}
        .profile-meta {{
            margin-top: 0.5rem;
            font-size: 0.75rem;
            color: #64748b;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
        }}
        th, td {{
            padding: 0.75rem;
            text-align: left;
            border-bottom: 1px solid #334155;
        }}
        th {{ color: #94a3b8; font-weight: 500; }}
        .status-error {{ color: #fbbf24; }}
        .error-detail {{ color: #94a3b8; font-size: 0.875rem; max-width: 400px; }}
        .footer {{
            text-align: center;
            padding: 1rem;
            color: #64748b;
            font-size: 0.875rem;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🐕 TraceHound Scan Report</h1>
            <p class="subtitle">Digital Footprint Analysis for <strong>@{self.result.target_username}</strong></p>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value total">{self.result.total_platforms_checked}</div>
                <div class="stat-label">Platforms Checked</div>
            </div>
            <div class="stat-card">
                <div class="stat-value found">{self.result.total_found}</div>
                <div class="stat-label">Profiles Found</div>
            </div>
            <div class="stat-card">
                <div class="stat-value not-found">{len(not_found)}</div>
                <div class="stat-label">Not Found</div>
            </div>
            <div class="stat-card">
                <div class="stat-value errors">{len(errors)}</div>
                <div class="stat-label">Errors</div>
            </div>
        </div>

        {"<div class='section'><h2>✅ Found Profiles (" + str(len(found)) + ")</h2><div class='profiles-grid'>" + found_html + "</div></div>" if found else ""}

        {"<div class='section'><h2>⚠️ Errors & Issues</h2><table><tr><th>Platform</th><th>Status</th><th>Details</th></tr>" + errors_html + "</table></div>" if errors else ""}

        <div class="footer">
            <p>Generated by TraceHound v1.0.0 | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
    </div>
</body>
</html>"""
        return html

    def save_report(self, filepath: str, format: str = "json"):
        """
        Save report to file.

        Args:
            filepath: Output file path
            format: Report format (json, html, csv, markdown, md)
        """
        format = format.lower()
        if format == "json":
            content = self.generate_json()
        elif format == "html":
            content = self.generate_html()
        elif format == "csv":
            content = self.generate_csv()
        elif format in ("markdown", "md"):
            content = self.generate_markdown()
        else:
            raise ValueError(f"Unsupported format: {format}. Use json, html, csv, or markdown.")

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
