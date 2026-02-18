"""
Commission rates API endpoint.
"""

from datetime import datetime, timezone
from fastapi import APIRouter

from app.schemas import CommissionRate, CommissionRatesResponse
from app.services.amazon_mock import AmazonMockProvider
from app.services.amazon_live import AmazonLiveProvider
from app.config import settings

router = APIRouter(prefix="/api/rates", tags=["Commission Rates"])


@router.get("", response_model=CommissionRatesResponse)
async def get_commission_rates():
    """
    Retrieve the current Amazon Associates commission fee schedule.

    Returns commission rates for all product categories,
    sorted by rate descending.
    """
    if settings.AMAZON_API_MODE == "live":
        api = AmazonLiveProvider()
    else:
        api = AmazonMockProvider()

    rates_data = await api.get_commission_rates()

    rates = [
        CommissionRate(
            category=r.category,
            rate=r.rate,
            example_products=r.example_products,
        )
        for r in sorted(rates_data, key=lambda x: x.rate, reverse=True)
    ]

    return CommissionRatesResponse(
        rates=rates,
        source=settings.AMAZON_API_MODE,
        last_updated=datetime.now(timezone.utc).isoformat(),
    )
