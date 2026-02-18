"""
Pydantic schemas for request/response validation.
"""

from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


# ========== Link Schemas ==========

class LinkGenerateRequest(BaseModel):
    """Request to generate an affiliate link."""
    url: str = Field(..., description="Amazon product URL or ASIN", examples=["https://www.amazon.com/dp/B09V3KXJPB"])


class LinkResponse(BaseModel):
    """Response for a generated affiliate link."""
    id: int
    original_url: str
    asin: str
    tagged_url: str
    partner_tag: str
    product_name: Optional[str] = None
    product_price: Optional[float] = None
    product_category: Optional[str] = None
    product_image_url: Optional[str] = None
    click_count: int = 0
    redirect_url: str = ""
    created_at: datetime

    model_config = {"from_attributes": True}


# ========== Commission Rate Schemas ==========

class CommissionRate(BaseModel):
    """Commission rate for a product category."""
    category: str
    rate: float = Field(..., description="Commission rate as a percentage (e.g., 10.0 for 10%)")
    example_products: list[str] = []


class CommissionRatesResponse(BaseModel):
    """Response containing all commission rates."""
    rates: list[CommissionRate]
    source: str = Field(..., description="'mock' or 'live' indicating data source")
    last_updated: str


# ========== Transaction Schemas ==========

class SimulateBuyRequest(BaseModel):
    """Request to simulate a purchase through an affiliate link."""
    link_id: int = Field(..., description="ID of the affiliate link")
    quantity: int = Field(default=1, ge=1, le=100, description="Number of items purchased")


class TransactionResponse(BaseModel):
    """Response for a transaction."""
    id: int
    link_id: int
    transaction_id: str
    product_name: str
    quantity: int
    item_price: float
    commission_rate: float
    affiliate_income: float
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ========== Dashboard Schemas ==========

class DashboardSummary(BaseModel):
    """Aggregated dashboard statistics."""
    total_links: int
    total_transactions: int
    total_clicks: int
    total_income: float
    avg_commission_rate: float
    total_revenue: float
    top_category: Optional[str] = None


class DashboardTransactionRow(BaseModel):
    """Single row in the dashboard transactions table."""
    transaction_id: str
    product_name: str
    quantity: int
    item_price: float
    commission_rate: float
    affiliate_income: float
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class DashboardResponse(BaseModel):
    """Full dashboard response."""
    summary: DashboardSummary
    transactions: list[DashboardTransactionRow]
