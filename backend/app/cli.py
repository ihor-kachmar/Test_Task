"""
CLI interface for the Amazon Affiliate Automation System.
Provides command-line access to all core functionality.
"""

import asyncio
import click
from tabulate import tabulate

from app.config import settings
from app.database import SessionLocal, init_db
from app.models import AffiliateLink, Transaction
from app.services.amazon_mock import AmazonMockProvider
from app.services.amazon_live import AmazonLiveProvider
from app.services.link_service import generate_affiliate_link
from app.services.transaction_service import simulate_transaction, get_dashboard_summary


def _get_api():
    """Get the configured Amazon API provider."""
    if settings.AMAZON_API_MODE == "live":
        return AmazonLiveProvider()
    return AmazonMockProvider()


@click.group()
@click.option("--mode", default=None, help="API mode: mock or live (overrides .env)")
def cli(mode):
    """Amazon Affiliate Automation CLI"""
    if mode:
        settings.AMAZON_API_MODE = mode
    init_db()


@cli.command("generate-link")
@click.argument("url")
def generate_link(url: str):
    """Generate an affiliate link from an Amazon URL or ASIN."""
    db = SessionLocal()
    try:
        api = _get_api()
        link = asyncio.run(generate_affiliate_link(url, db, api))
        click.echo()
        click.secho("✓ Affiliate Link Generated", fg="green", bold=True)
        click.echo(f"  ID:         {link.id}")
        click.echo(f"  ASIN:       {link.asin}")
        click.echo(f"  Product:    {link.product_name}")
        click.echo(f"  Price:      ${link.product_price:.2f}")
        click.echo(f"  Category:   {link.product_category}")
        click.echo(f"  Tagged URL: {link.tagged_url}")
        click.echo(f"  Redirect:   http://localhost:{settings.PORT}/r/{link.id}")
        click.echo()
    except ValueError as e:
        click.secho(f"✗ Error: {e}", fg="red")
    finally:
        db.close()


@cli.command("list-links")
def list_links():
    """List all generated affiliate links."""
    db = SessionLocal()
    try:
        links = db.query(AffiliateLink).order_by(AffiliateLink.created_at.desc()).all()
        if not links:
            click.secho("No affiliate links generated yet.", fg="yellow")
            return

        table_data = [
            [l.id, l.asin, (l.product_name or "")[:40], f"${l.product_price:.2f}" if l.product_price else "N/A",
             l.product_category or "N/A", l.click_count or 0]
            for l in links
        ]
        headers = ["ID", "ASIN", "Product", "Price", "Category", "Clicks"]
        click.echo()
        click.echo(tabulate(table_data, headers=headers, tablefmt="rounded_outline"))
        click.echo(f"\nTotal: {len(links)} links")
    finally:
        db.close()


@cli.command("simulate-buy")
@click.argument("link_id", type=int)
@click.option("--quantity", "-q", default=1, help="Number of items (default: 1)")
def simulate_buy(link_id: int, quantity: int):
    """Simulate a purchase through an affiliate link."""
    db = SessionLocal()
    try:
        txn = simulate_transaction(link_id, quantity, db)
        click.echo()
        click.secho("✓ Purchase Simulated", fg="green", bold=True)
        click.echo(f"  Transaction ID:   {txn.transaction_id}")
        click.echo(f"  Product:          {txn.product_name}")
        click.echo(f"  Quantity:         {txn.quantity}")
        click.echo(f"  Item Price:       ${txn.item_price:.2f}")
        click.echo(f"  Commission Rate:  {txn.commission_rate}%")
        click.secho(f"  Affiliate Income: ${txn.affiliate_income:.2f}", fg="cyan", bold=True)
        click.echo()
    except ValueError as e:
        click.secho(f"✗ Error: {e}", fg="red")
    finally:
        db.close()


@cli.command("report")
def report():
    """Display the accounting dashboard table."""
    db = SessionLocal()
    try:
        transactions = db.query(Transaction).order_by(Transaction.created_at.desc()).all()
        if not transactions:
            click.secho("No transactions recorded yet.", fg="yellow")
            return

        # Summary
        summary = get_dashboard_summary(db)
        click.echo()
        click.secho("═══ AFFILIATE ACCOUNTING DASHBOARD ═══", fg="cyan", bold=True)
        click.echo()
        click.echo(f"  Total Links:        {summary['total_links']}")
        click.echo(f"  Total Transactions: {summary['total_transactions']}")
        click.echo(f"  Total Revenue:      ${summary['total_revenue']:.2f}")
        click.secho(f"  Total Income:       ${summary['total_income']:.2f}", fg="green", bold=True)
        click.echo(f"  Avg Commission:     {summary['avg_commission_rate']:.1f}%")
        click.echo(f"  Top Category:       {summary['top_category'] or 'N/A'}")
        click.echo()

        # Transactions table
        table_data = [
            [
                t.transaction_id,
                (t.product_name or "")[:35],
                t.quantity,
                f"${t.item_price:.2f}",
                f"{t.commission_rate}%",
                f"${t.affiliate_income:.2f}",
                t.status.value if hasattr(t.status, 'value') else t.status,
            ]
            for t in transactions
        ]
        headers = ["Transaction ID", "Product", "Qty", "Price", "Rate", "Income", "Status"]
        click.echo(tabulate(table_data, headers=headers, tablefmt="rounded_outline"))
        click.echo()
    finally:
        db.close()


@cli.command("rates")
def show_rates():
    """Display the commission rate schedule."""
    api = _get_api()
    rates = asyncio.run(api.get_commission_rates())
    rates_sorted = sorted(rates, key=lambda r: r.rate, reverse=True)

    table_data = [
        [r.category, f"{r.rate}%", ", ".join(r.example_products[:2]) if r.example_products else ""]
        for r in rates_sorted
    ]
    headers = ["Category", "Rate", "Examples"]
    click.echo()
    click.secho(f"Amazon Associates Commission Rates (source: {settings.AMAZON_API_MODE})", fg="cyan", bold=True)
    click.echo()
    click.echo(tabulate(table_data, headers=headers, tablefmt="rounded_outline"))
    click.echo(f"\nTotal categories: {len(rates)}")


if __name__ == "__main__":
    cli()
