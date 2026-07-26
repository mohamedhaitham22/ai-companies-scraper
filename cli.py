import argparse
import sys
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from src.scraper.crawler import AIxploriaCrawler
from src.storage.exporter import Exporter
from src.utils.logger import logger

console = Console()

def cmd_scrape(args):
    """Execute scraping pipeline and export to JSON, CSV, Excel"""
    console.print(Panel.fit("[bold blue]Starting AIxploria Scraper[/bold blue]", border_style="blue"))
    crawler = AIxploriaCrawler()
    
    if args.deep:
        categories, companies = crawler.scrape_deep(max_categories=args.max_categories)
    else:
        categories, companies = crawler.scrape_ultimate_list()

    if not companies:
        console.print("[bold red]Scraping yielded 0 companies. Check network or target site changes.[/bold red]")
        sys.exit(1)

    # Export directly to JSON, CSV, and Excel
    Exporter.export_all(companies, categories)

    console.print(f"[bold green][OK] Scraping Complete![/bold green] Processed {len(companies)} companies across {len(categories)} categories.")
    console.print("[bold cyan]Exported files saved to `data/`:[/bold cyan]")
    console.print("  - data/ai_companies.csv")
    console.print("  - data/ai_companies.json")
    console.print("  - data/ai_companies.xlsx")

def cmd_list(args):
    """Filter and display companies in terminal from JSON dataset"""
    categories, companies = Exporter.load_dataset()

    if not companies:
        console.print("[bold yellow]No dataset found. Run `python cli.py scrape` first.[/bold yellow]")
        return

    # Filter logic
    filtered = companies
    if args.category:
        cat_q = args.category.lower()
        filtered = [c for c in filtered if cat_q in c.category.lower() or cat_q in c.category_slug.lower()]

    if args.pricing:
        price_q = args.pricing.lower()
        filtered = [c for c in filtered if price_q in c.pricing_type.lower()]

    if args.search:
        search_q = args.search.lower()
        filtered = [c for c in filtered if search_q in c.name.lower() or search_q in c.description.lower()]

    filtered = filtered[:args.limit]

    if not filtered:
        console.print("[bold yellow]No companies found matching specified filters.[/bold yellow]")
        return

    table = Table(title=f"AI Companies ({len(filtered)} results)", header_style="bold cyan")
    table.add_column("Name", style="bold white")
    table.add_column("Category", style="yellow")
    table.add_column("Pricing", style="green")
    table.add_column("Website", style="blue")
    table.add_column("Description", style="dim", max_width=45)

    for c in filtered:
        table.add_row(
            c.name,
            c.category or "General",
            c.pricing_type,
            c.website_url or c.aixploria_url,
            (c.description[:42] + "...") if len(c.description) > 45 else c.description
        )

    console.print(table)

def cmd_categories(args):
    """List all categories and counts"""
    categories, _ = Exporter.load_dataset()

    if not categories:
        console.print("[bold yellow]No categories found. Run `python cli.py scrape` first.[/bold yellow]")
        return

    table = Table(title="Available AI Categories", header_style="bold magenta")
    table.add_column("Category Name", style="cyan")
    table.add_column("Count", style="green", justify="right")
    table.add_column("URL", style="dim")

    for cat in categories:
        table.add_row(cat.title, str(cat.count), cat.url)

    console.print(table)

def cmd_export(args):
    """Re-export dataset to JSON, CSV, and Excel"""
    categories, companies = Exporter.load_dataset()

    if not companies:
        console.print("[bold yellow]No dataset found. Run `python cli.py scrape` first.[/bold yellow]")
        return

    Exporter.export_all(companies, categories)
    console.print(f"[bold green][OK] Export Complete![/bold green] Generated CSV, JSON, and Excel files in `data/`.")

def cmd_stats(args):
    """Display statistics about scraped dataset"""
    categories, companies = Exporter.load_dataset()

    if not companies:
        console.print("[bold yellow]Dataset is empty. Run `python cli.py scrape` to collect data.[/bold yellow]")
        return

    # Compute pricing breakdown
    pricing_breakdown = {}
    cat_breakdown = {}
    for c in companies:
        pricing_breakdown[c.pricing_type] = pricing_breakdown.get(c.pricing_type, 0) + 1
        cat_breakdown[c.category] = cat_breakdown.get(c.category, 0) + 1

    top_categories = sorted(cat_breakdown.items(), key=lambda x: x[1], reverse=True)[:10]

    console.print(Panel(f"[bold green]Total Companies:[/bold green] {len(companies)} | [bold green]Total Categories:[/bold green] {len(categories)}", title="AIxploria Dataset Overview"))

    # Pricing Table
    pricing_table = Table(title="Breakdown by Pricing Model", header_style="bold magenta")
    pricing_table.add_column("Pricing Model", style="cyan")
    pricing_table.add_column("Count", style="green", justify="right")
    for price_type, count in pricing_breakdown.items():
        pricing_table.add_row(price_type or "Unknown", str(count))
    console.print(pricing_table)

    # Top Categories Table
    cat_table = Table(title="Top 10 Categories by Count", header_style="bold cyan")
    cat_table.add_column("Category", style="yellow")
    cat_table.add_column("Companies", style="green", justify="right")
    for cat_name, count in top_categories:
        cat_table.add_row(cat_name, str(count))
    console.print(cat_table)

def main():
    parser = argparse.ArgumentParser(description="AIxploria Scraper & Data CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available CLI commands")

    # Scrape command
    scrape_parser = subparsers.add_parser("scrape", help="Scrape AI companies and export CSV, JSON, and Excel")
    scrape_parser.add_argument("--deep", action="store_true", help="Perform deep crawl of top category pages")
    scrape_parser.add_argument("--max-categories", type=int, default=10, help="Max category pages to crawl in deep mode")

    # List command
    list_parser = subparsers.add_parser("list", help="List and filter scraped companies")
    list_parser.add_argument("--category", type=str, help="Filter by category name/slug")
    list_parser.add_argument("--pricing", type=str, help="Filter by pricing model (Free, Freemium, Paid, Free Trial)")
    list_parser.add_argument("--search", type=str, help="Search keyword in company name or description")
    list_parser.add_argument("--limit", type=int, default=20, help="Number of records to display")

    # Categories command
    subparsers.add_parser("categories", help="List all categories and counts")

    # Export command
    subparsers.add_parser("export", help="Export dataset to JSON, CSV, and Excel")

    # Stats command
    subparsers.add_parser("stats", help="Show statistics of scraped companies dataset")

    args = parser.parse_args()

    if args.command == "scrape":
        cmd_scrape(args)
    elif args.command == "list":
        cmd_list(args)
    elif args.command == "categories":
        cmd_categories(args)
    elif args.command == "export":
        cmd_export(args)
    elif args.command == "stats":
        cmd_stats(args)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
