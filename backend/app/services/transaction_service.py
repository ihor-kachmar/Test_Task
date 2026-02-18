"""
Transaction tracking and simulation service.
Handles purchase simulation and income calculation.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models import AffiliateLink, Transaction, TransactionStatus
from app.services.amazon_mock import AmazonMockProvider


def _generate_transaction_id() -> str:
    """Generate a unique transaction ID resembling Amazon order IDs."""
    uid = uuid.uuid4().hex[:12].upper()
    return f"AMZ-{uid[:3]}-{uid[3:10]}-{uid[10:]}"


def get_commission_rate(category: str) -> float:
    """Look up commission rate for a product category."""
    mock = AmazonMockProvider()
    return mock.get_commission_rate_for_category(category)


def simulate_transaction(
    link_id: int,
    quantity: int,
    db: Session,
) -> Transaction:
    """
    Simulate a purchase through an affiliate link.

    1. Look up the affiliate link
    2. Determine the commission rate based on product category
    3. Calculate affiliate income = item_price × quantity × (commission_rate / 100)
    4. Create and persist the transaction

    Args:
        link_id: The ID of the affiliate link used for the purchase.
        quantity: Number of items purchased.
        db: Database session.

    Returns:
        Transaction: The created transaction record.

    Raises:
        ValueError: If the link is not found.
    """
    # Retrieve the affiliate link
    link = db.query(AffiliateLink).filter(AffiliateLink.id == link_id).first()
    if not link:
        raise ValueError(f"Affiliate link with ID {link_id} not found")

    # Get commission rate for the product's category
    category = link.product_category or "All Other Categories"
    commission_rate = get_commission_rate(category)

    # Calculate affiliate income
    item_price = link.product_price or 0.0
    affiliate_income = round(item_price * quantity * (commission_rate / 100), 2)

    # Create the transaction record
    transaction = Transaction(
        link_id=link.id,
        transaction_id=_generate_transaction_id(),
        product_name=link.product_name or f"Product {link.asin}",
        quantity=quantity,
        item_price=item_price,
        commission_rate=commission_rate,
        affiliate_income=affiliate_income,
        status=TransactionStatus.CONFIRMED,
    )

    # Increment click count on the link
    link.click_count = (link.click_count or 0) + 1

    db.add(transaction)
    db.commit()
    db.refresh(transaction)

    return transaction


def get_dashboard_summary(db: Session) -> dict:
    """
    Calculate aggregated dashboard statistics.

    Returns:
        Dict with total_links, total_transactions, total_clicks,
        total_income, avg_commission_rate, total_revenue, top_category.
    """
    total_links = db.query(AffiliateLink).count()
    transactions = db.query(Transaction).all()

    total_transactions = len(transactions)
    total_income = sum(t.affiliate_income for t in transactions)
    total_revenue = sum(t.item_price * t.quantity for t in transactions)
    total_clicks = sum(
        (link.click_count or 0) for link in db.query(AffiliateLink).all()
    )

    avg_commission = 0.0
    if transactions:
        avg_commission = sum(t.commission_rate for t in transactions) / len(transactions)

    # Determine top earning category
    category_income: dict[str, float] = {}
    for t in transactions:
        link = db.query(AffiliateLink).filter(AffiliateLink.id == t.link_id).first()
        cat = link.product_category if link else "Unknown"
        category_income[cat] = category_income.get(cat, 0) + t.affiliate_income

    top_category = max(category_income, key=category_income.get) if category_income else None

    return {
        "total_links": total_links,
        "total_transactions": total_transactions,
        "total_clicks": total_clicks,
        "total_income": round(total_income, 2),
        "avg_commission_rate": round(avg_commission, 2),
        "total_revenue": round(total_revenue, 2),
        "top_category": top_category,
    }
