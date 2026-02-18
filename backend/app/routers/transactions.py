"""
Transaction simulation and listing API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Transaction
from app.schemas import SimulateBuyRequest, TransactionResponse
from app.services.transaction_service import simulate_transaction

router = APIRouter(prefix="/api/transactions", tags=["Transactions"])


@router.post("/simulate", response_model=TransactionResponse, status_code=201)
async def simulate_buy(
    request: SimulateBuyRequest,
    db: Session = Depends(get_db),
):
    """
    Simulate a purchase through an affiliate link.

    - Looks up the affiliate link
    - Calculates commission based on product category
    - Creates a transaction record with calculated affiliate income
    - Returns the transaction details
    """
    try:
        transaction = simulate_transaction(
            link_id=request.link_id,
            quantity=request.quantity,
            db=db,
        )
        return TransactionResponse.model_validate(transaction)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Simulation failed: {str(e)}")


@router.get("", response_model=list[TransactionResponse])
async def list_transactions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """List all transactions, most recent first."""
    transactions = (
        db.query(Transaction)
        .order_by(Transaction.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [TransactionResponse.model_validate(t) for t in transactions]


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: str,
    db: Session = Depends(get_db),
):
    """Get a specific transaction by its transaction ID."""
    transaction = (
        db.query(Transaction)
        .filter(Transaction.transaction_id == transaction_id)
        .first()
    )
    if not transaction:
        raise HTTPException(
            status_code=404,
            detail=f"Transaction {transaction_id} not found",
        )
    return TransactionResponse.model_validate(transaction)
