"""
Abstract base class for Amazon API providers.
Enables hot-swap between mock and live implementations.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class ProductInfo:
    """Product information from Amazon."""
    asin: str
    title: str
    price: float
    category: str
    image_url: str
    url: str


@dataclass
class CommissionRateInfo:
    """Commission rate for a product category."""
    category: str
    rate: float  # Percentage, e.g. 10.0 = 10%
    example_products: list[str] = field(default_factory=list)


@dataclass
class EarningsRecord:
    """Earnings from a transaction."""
    transaction_id: str
    product_name: str
    quantity: int
    item_price: float
    commission_rate: float
    affiliate_income: float


class AmazonAPIProvider(ABC):
    """
    Abstract interface for Amazon API operations.
    Implementations: AmazonMockProvider, AmazonLiveProvider
    """

    @abstractmethod
    async def authenticate(self) -> bool:
        """Verify API credentials. Returns True if authenticated."""
        ...

    @abstractmethod
    async def get_product_info(self, asin: str) -> ProductInfo:
        """Retrieve product details by ASIN."""
        ...

    @abstractmethod
    async def get_commission_rates(self) -> list[CommissionRateInfo]:
        """Retrieve the current affiliate commission fee schedule."""
        ...

    @abstractmethod
    async def search_products(self, keywords: str, category: str = "") -> list[ProductInfo]:
        """Search for products by keywords."""
        ...
