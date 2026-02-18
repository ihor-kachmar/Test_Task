"""
Dashboard API endpoints.
Provides aggregated statistics and transaction data for the accounting view.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Transaction
from app.schemas import DashboardSummary, DashboardResponse, DashboardTransactionRow
from app.services.transaction_service import get_dashboard_summary

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummary)
async def dashboard_summary(db: Session = Depends(get_db)):
    """
    Get aggregated dashboard statistics.

    Returns: total links, total transactions, total clicks,
    total income, average commission rate, total revenue, top category.
    """
    summary = get_dashboard_summary(db)
    return DashboardSummary(**summary)


@router.get("/transactions", response_model=list[DashboardTransactionRow])
async def dashboard_transactions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """
    Get the accounting table data.

    Returns all transactions with columns:
    Transaction ID, Product Name, Quantity, Item Price,
    Commission Rate, Affiliate Income, Status, Date.
    """
    transactions = (
        db.query(Transaction)
        .order_by(Transaction.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [DashboardTransactionRow.model_validate(t) for t in transactions]


@router.get("", response_model=DashboardResponse)
async def full_dashboard(db: Session = Depends(get_db)):
    """
    Get the complete dashboard data in a single request.
    Combines summary statistics and transaction table.
    """
    summary = get_dashboard_summary(db)
    transactions = (
        db.query(Transaction)
        .order_by(Transaction.created_at.desc())
        .all()
    )
    return DashboardResponse(
        summary=DashboardSummary(**summary),
        transactions=[DashboardTransactionRow.model_validate(t) for t in transactions],
    )
