"""
TraceHound CLI - Main entry point.
Lightweight Cross-Platform Digital Footprint Intelligent Tracking Engine.
"""

import argparse
import asyncio
import sys
import os
import json
from datetime import datetime

# Add src to path for development
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
    from rich.live import Live
    from rich.text import Text
    from rich.columns import Columns
    from rich import box
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

from tracehound.core.models import PlatformStatus, PlatformCategory
from tracehound.core.platforms import (
    PLATFORM_DATABASE,
    get_platforms_by_category,
    get_platforms_by_tags,
    get_popular_platforms,
    get_all_platform_names,
    get_platform_count,
    search_platforms,
)
from tracehound.engines.scanner import ScanEngine
from tracehound.utils.reporter import ReportGenerator


def create_console():
    """Create Rich console or fallback."""
    if RICH_AVAILABLE:
        return Console()
    return None


def print_banner(console=None):
    """Print the TraceHound banner."""
    banner = r"""
    ╔══════════════════════════════════════════════════════╗
    ║                                                      ║
    ║   🐕 TraceHound v1.0.0                               ║
    ║   Lightweight Digital Footprint Tracking Engine      ║
    ║   轻量级数字足迹智能追踪引擎                           ║
    ║                                                      ║
    ╚══════════════════════════════════════════════════════╝
    """
    if console:
        console.print(banner, style="bold cyan")
    else:
        print(banner)


def print_platform_list(console=None):
    """Print all supported platforms."""
    if console:
        table = Table(title="Supported Platforms", box=box.ROUNDED)
        table.add_column("#", style="dim", width=4)
        table.add_column("Platform", style="cyan")
        table.add_column("Category", style="green")
        table.add_column("Tags", style="yellow")

        for i, p in enumerate(PLATFORM_DATABASE, 1):
            table.add_row(str(i), p.name, p.category.value, ", ".join(p.tags))

        console.print(table)
    else:
        print(f"\n{'='*60}")
        print(f"Supported Platforms ({get_platform_count()} total)")
        print(f"{'='*60}")
        for i, p in enumerate(PLATFORM_DATABASE, 1):
            print(f"  {i:3d}. {p.name:<25s} [{p.category.value}] {', '.join(p.tags)}")
        print(f"{'='*60}\n")


def print_categories(console=None):
    """Print platform categories."""
    categories = {}
    for p in PLATFORM_DATABASE:
        cat = p.category.value
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(p.name)

    if console:
        table = Table(title="Platform Categories", box=box.ROUNDED)
        table.add_column("Category", style="cyan")
        table.add_column("Count", style="green", justify="right")
        table.add_column("Platforms", style="yellow")

        for cat, platforms in sorted(categories.items()):
            table.add_row(cat, str(len(platforms)), ", ".join(platforms[:5]) + ("..." if len(platforms) > 5 else ""))

        console.print(table)
    else:
        print(f"\n{'='*60}")
        print("Platform Categories")
        print(f"{'='*60}")
        for cat, platforms in sorted(categories.items()):
            print(f"  {cat}: {len(platforms)} platforms")
            for name in platforms:
                print(f"    - {name}")
        print(f"{'='*60}\n")


def run_scan(args, console=None):
    """Run the scan operation."""
    username = args.username

    if console:
        console.print(f"\n[bold cyan]🔍 Scanning for username:[/bold cyan] [bold white]@{username}[/bold white]\n")

    # Build platform list
    platforms = None
    if args.platforms:
        platform_names = [p.strip() for p in args.platforms.split(",")]
        platforms = [p for p in PLATFORM_DATABASE if p.name in platform_names]
        if not platforms:
            if console:
                console.print(f"[red]No matching platforms found for: {args.platforms}[/red]")
            else:
                print(f"Error: No matching platforms found for: {args.platforms}")
            return

    # Initialize scan engine
    engine = ScanEngine(
        max_concurrent=args.concurrency,
        timeout=args.timeout,
        proxy=args.proxy,
        verify_ssl=not args.no_ssl_verify,
    )

    # Progress tracking
    checked = [0]
    total = [len(platforms) if platforms else len(PLATFORM_DATABASE)]

    def on_checked(profile, current, t):
        checked[0] = current
        total[0] = t

    engine.on_platform_checked = on_checked

    # Run scan
    try:
        result = asyncio.run(engine.scan(
            username=username,
            platforms=platforms,
            categories=args.categories.split(",") if args.categories else None,
            tags=args.tags.split(",") if args.tags else None,
            recursive=args.recursive,
        ))
    finally:
        asyncio.run(engine.close())

    # Display results
    found = result.get_found_profiles()

    if console:
        # Summary panel
        summary_text = Text()
        summary_text.append(f"Target: ", style="dim")
        summary_text.append(f"@{username}\n", style="bold white")
        summary_text.append(f"Duration: ", style="dim")
        summary_text.append(f"{result.scan_duration_seconds}s\n", style="bold")
        summary_text.append(f"Checked: ", style="dim")
        summary_text.append(f"{result.total_platforms_checked}\n", style="bold")
        summary_text.append(f"Found: ", style="dim")
        summary_text.append(f"{result.total_found}\n", style="bold green")
        summary_text.append(f"Errors: ", style="dim")
        summary_text.append(f"{result.total_errors}", style="bold yellow" if result.total_errors > 0 else "bold")

        console.print(Panel(summary_text, title="Scan Results", border_style="cyan"))

        # Found profiles table
        if found:
            table = Table(title=f"✅ Found Profiles ({len(found)})", box=box.ROUNDED)
            table.add_column("Platform", style="cyan")
            table.add_column("Username", style="white")
            table.add_column("Display Name", style="green")
            table.add_column("Category", style="yellow")
            table.add_column("Response", style="dim", justify="right")

            for p in found:
                table.add_row(
                    p.platform_name,
                    p.username,
                    p.display_name or "-",
                    p.category.value,
                    f"{p.response_time_ms}ms" if p.response_time_ms else "-",
                )

            console.print(table)

            # Profile details
            for p in found:
                details = Text()
                details.append(f"URL: ", style="dim")
                details.append(f"{p.platform_url}\n", style="blue")
                if p.display_name:
                    details.append(f"Name: ", style="dim")
                    details.append(f"{p.display_name}\n", style="bold")
                if p.bio:
                    details.append(f"Bio: ", style="dim")
                    details.append(f"{p.bio[:200]}{'...' if len(p.bio) > 200 else ''}\n", style="white")
                if p.website:
                    details.append(f"Web: ", style="dim")
                    details.append(f"{p.website}\n", style="blue")
                console.print(Panel(details, title=p.platform_name, border_style="green"))
        else:
            console.print("[yellow]No profiles found for this username.[/yellow]")

        # Errors
        errors = [p for p in result.profiles if p.status in (
            PlatformStatus.ERROR, PlatformStatus.TIMEOUT, PlatformStatus.RATE_LIMITED
        )]
        if errors and not args.quiet:
            console.print(f"\n[yellow]⚠ {len(errors)} platform(s) had errors[/yellow]")
    else:
        # Fallback plain text output
        print(f"\n{'='*60}")
        print(f"Scan Results for @{username}")
        print(f"{'='*60}")
        print(f"  Duration: {result.scan_duration_seconds}s")
        print(f"  Checked:  {result.total_platforms_checked} platforms")
        print(f"  Found:    {result.total_found} profiles")
        print(f"  Errors:   {result.total_errors}")
        print(f"{'='*60}")

        if found:
            print(f"\n✅ Found Profiles:")
            for p in found:
                print(f"  [{p.category.value}] {p.platform_name}: {p.platform_url}")
                if p.display_name:
                    print(f"    Name: {p.display_name}")
                if p.bio:
                    print(f"    Bio: {p.bio[:100]}...")
        else:
            print("\nNo profiles found.")

    # Save report
    if args.output:
        reporter = ReportGenerator(result)
        fmt = args.format or "json"
        reporter.save_report(args.output, fmt)
        if console:
            console.print(f"\n[green]📄 Report saved to:[/green] [bold]{args.output}[/bold] (format: {fmt})")
        else:
            print(f"\nReport saved to: {args.output} (format: {fmt})")

    # Print JSON if requested
    if args.json:
        print(result.to_json())


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        prog="tracehound",
        description="🐕 TraceHound - Lightweight Digital Footprint Intelligent Tracking Engine CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  tracehound scan johndoe                    # Scan all platforms
  tracehound scan johndoe --popular          # Scan popular platforms only
  tracehound scan johndoe --tags developer   # Scan developer platforms
  tracehound scan johndoe -o report.html -f html  # Save HTML report
  tracehound scan johndoe --recursive        # Enable recursive discovery
  tracehound list                            # List all supported platforms
  tracehound categories                      # List platform categories
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Scan command
    scan_parser = subparsers.add_parser("scan", help="Scan username across platforms")
    scan_parser.add_argument("username", help="Username to search for")
    scan_parser.add_argument("-p", "--platforms", help="Comma-separated platform names to check")
    scan_parser.add_argument("--popular", action="store_true", help="Check only popular platforms")
    scan_parser.add_argument("--categories", help="Comma-separated categories to filter")
    scan_parser.add_argument("--tags", help="Comma-separated tags to filter")
    scan_parser.add_argument("-c", "--concurrency", type=int, default=10, help="Max concurrent requests (default: 10)")
    scan_parser.add_argument("-t", "--timeout", type=int, default=15, help="Request timeout in seconds (default: 15)")
    scan_parser.add_argument("--proxy", help="Proxy URL (e.g., http://127.0.0.1:7890)")
    scan_parser.add_argument("--no-ssl-verify", action="store_true", help="Disable SSL verification")
    scan_parser.add_argument("--recursive", action="store_true", help="Enable recursive association discovery")
    scan_parser.add_argument("-o", "--output", help="Output file path for report")
    scan_parser.add_argument("-f", "--format", choices=["json", "html", "csv", "markdown"], help="Report format")
    scan_parser.add_argument("--json", action="store_true", help="Output results as JSON to stdout")
    scan_parser.add_argument("-q", "--quiet", action="store_true", help="Suppress error details")
    scan_parser.add_argument("--no-color", action="store_true", help="Disable colored output")

    # List command
    list_parser = subparsers.add_parser("list", help="List all supported platforms")

    # Categories command
    cat_parser = subparsers.add_parser("categories", help="List platform categories")

    # Version
    parser.add_argument("-v", "--version", action="version", version="TraceHound v1.0.0")

    args = parser.parse_args()

    # Create console
    console = create_console() if not getattr(args, 'no_color', False) else None

    # Print banner
    print_banner(console)

    # Handle commands
    if args.command == "scan":
        # Handle --popular flag
        if args.popular:
            args.platforms = ",".join(p.name for p in get_popular_platforms())
        run_scan(args, console)
    elif args.command == "list":
        print_platform_list(console)
    elif args.command == "categories":
        print_categories(console)
    else:
        parser.print_help()
        if console:
            console.print("\n[bold cyan]💡 Quick start:[/bold cyan] [white]tracehound scan <username>[/white]")


if __name__ == "__main__":
    main()
