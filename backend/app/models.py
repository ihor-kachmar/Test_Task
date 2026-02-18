"""
SQLAlchemy ORM models for the affiliate system.
"""

from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
import enum

from app.database import Base


class TransactionStatus(str, enum.Enum):
    """Status of an affiliate transaction."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


class AffiliateLink(Base):
    """Represents a generated affiliate link."""
    __tablename__ = "affiliate_links"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    original_url = Column(String, nullable=False)
    asin = Column(String(10), nullable=False, index=True)
    tagged_url = Column(String, nullable=False)
    partner_tag = Column(String, nullable=False)
    product_name = Column(String, nullable=True)
    product_price = Column(Float, nullable=True)
    product_category = Column(String, nullable=True)
    product_image_url = Column(String, nullable=True)
    click_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationship
    transactions = relationship("Transaction", back_populates="link", lazy="selectin")

    def __repr__(self):
        return f"<AffiliateLink(id={self.id}, asin='{self.asin}', tag='{self.partner_tag}')>"


class Transaction(Base):
    """Represents a transaction made through an affiliate link."""
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    link_id = Column(Integer, ForeignKey("affiliate_links.id"), nullable=False)
    transaction_id = Column(String, unique=True, nullable=False, index=True)
    product_name = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    item_price = Column(Float, nullable=False)
    commission_rate = Column(Float, nullable=False)
    affiliate_income = Column(Float, nullable=False)
    status = Column(
        SAEnum(TransactionStatus),
        default=TransactionStatus.CONFIRMED,
        nullable=False,
    )
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationship
    link = relationship("AffiliateLink", back_populates="transactions")

    def __repr__(self):
        return f"<Transaction(id={self.id}, txn='{self.transaction_id}', income={self.affiliate_income})>"
