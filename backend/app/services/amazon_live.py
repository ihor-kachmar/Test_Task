"""
Live Amazon PA-API 5.0 implementation.
Requires valid Amazon Associates credentials.
Hot-swappable with the mock provider.
"""

import logging
from app.services.amazon_api import AmazonAPIProvider, ProductInfo, CommissionRateInfo
from app.services.amazon_mock import COMMISSION_RATES
from app.config import settings

logger = logging.getLogger(__name__)


class AmazonLiveProvider(AmazonAPIProvider):
    """
    Live Amazon PA-API 5.0 provider.

    Requires:
        - AMAZON_ACCESS_KEY
        - AMAZON_SECRET_KEY
        - AMAZON_PARTNER_TAG

    Falls back gracefully if the SDK is not installed or credentials are invalid.
    """

    def __init__(self):
        self._authenticated = False
        self._api = None

        try:
            from paapi5_python_sdk.api.default_api import DefaultApi
            from paapi5_python_sdk.partner_type import PartnerType
            from paapi5_python_sdk.rest import ApiException

            self._DefaultApi = DefaultApi
            self._PartnerType = PartnerType
            self._ApiException = ApiException
            self._sdk_available = True
            logger.info("PA-API 5.0 SDK loaded successfully")
        except ImportError:
            self._sdk_available = False
            logger.warning(
                "paapi5-python-sdk not installed. Install with: "
                "pip install paapi5-python-sdk"
            )

    async def authenticate(self) -> bool:
        """Authenticate with Amazon PA-API 5.0."""
        if not self._sdk_available:
            logger.error("Cannot authenticate: PA-API SDK not installed")
            return False

        if not settings.AMAZON_ACCESS_KEY or not settings.AMAZON_SECRET_KEY:
            logger.error("Cannot authenticate: Missing AMAZON_ACCESS_KEY or AMAZON_SECRET_KEY")
            return False

        try:
            self._api = self._DefaultApi(
                access_key=settings.AMAZON_ACCESS_KEY,
                secret_key=settings.AMAZON_SECRET_KEY,
                host=f"webservices.{settings.AMAZON_MARKETPLACE}",
                region="us-east-1",
            )
            self._authenticated = True
            logger.info("Successfully authenticated with Amazon PA-API 5.0")
            return True
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            return False

    async def get_product_info(self, asin: str) -> ProductInfo:
        """Retrieve product details via PA-API 5.0 GetItems."""
        if not self._authenticated or not self._api:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        try:
            from paapi5_python_sdk.get_items_request import GetItemsRequest
            from paapi5_python_sdk.get_items_resource import GetItemsResource

            request = GetItemsRequest(
                partner_tag=settings.AMAZON_PARTNER_TAG,
                partner_type=self._PartnerType.ASSOCIATES,
                item_ids=[asin],
                resources=[
                    GetItemsResource.ITEMINFO_TITLE,
                    GetItemsResource.OFFERS_LISTINGS_PRICE,
                    GetItemsResource.ITEMINFO_CLASSIFICATIONS,
                    GetItemsResource.IMAGES_PRIMARY_LARGE,
                ],
            )

            response = self._api.get_items(request)

            if response.items_result and response.items_result.items:
                item = response.items_result.items[0]
                title = item.item_info.title.display_value if item.item_info and item.item_info.title else "Unknown"
                price = 0.0
                if item.offers and item.offers.listings:
                    price = item.offers.listings[0].price.amount

                category = "All Other Categories"
                if item.item_info and item.item_info.classifications:
                    binding = item.item_info.classifications.binding
                    if binding:
                        category = binding.display_value

                image_url = ""
                if item.images and item.images.primary and item.images.primary.large:
                    image_url = item.images.primary.large.url

                return ProductInfo(
                    asin=asin,
                    title=title,
                    price=price,
                    category=category,
                    image_url=image_url,
                    url=f"https://www.amazon.com/dp/{asin}?tag={settings.AMAZON_PARTNER_TAG}",
                )

            raise ValueError(f"No product found for ASIN: {asin}")

        except Exception as e:
            logger.error(f"PA-API GetItems failed for {asin}: {e}")
            raise

    async def get_commission_rates(self) -> list[CommissionRateInfo]:
        """
        Return commission rates.
        Note: PA-API does not expose commission rates directly.
        We use the known schedule (same source for mock and live).
        """
        return COMMISSION_RATES

    async def search_products(self, keywords: str, category: str = "") -> list[ProductInfo]:
        """Search products via PA-API 5.0 SearchItems."""
        if not self._authenticated or not self._api:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        try:
            from paapi5_python_sdk.search_items_request import SearchItemsRequest
            from paapi5_python_sdk.search_items_resource import SearchItemsResource

            request = SearchItemsRequest(
                partner_tag=settings.AMAZON_PARTNER_TAG,
                partner_type=self._PartnerType.ASSOCIATES,
                keywords=keywords,
                search_index=category if category else "All",
                item_count=10,
                resources=[
                    SearchItemsResource.ITEMINFO_TITLE,
                    SearchItemsResource.OFFERS_LISTINGS_PRICE,
                    SearchItemsResource.ITEMINFO_CLASSIFICATIONS,
                    SearchItemsResource.IMAGES_PRIMARY_LARGE,
                ],
            )

            response = self._api.search_items(request)
            results = []

            if response.search_result and response.search_result.items:
                for item in response.search_result.items:
                    title = item.item_info.title.display_value if item.item_info and item.item_info.title else "Unknown"
                    price = 0.0
                    if item.offers and item.offers.listings:
                        price = item.offers.listings[0].price.amount

                    category_name = "All Other Categories"
                    if item.item_info and item.item_info.classifications:
                        binding = item.item_info.classifications.binding
                        if binding:
                            category_name = binding.display_value

                    image_url = ""
                    if item.images and item.images.primary and item.images.primary.large:
                        image_url = item.images.primary.large.url

                    results.append(ProductInfo(
                        asin=item.asin,
                        title=title,
                        price=price,
                        category=category_name,
                        image_url=image_url,
                        url=f"https://www.amazon.com/dp/{item.asin}?tag={settings.AMAZON_PARTNER_TAG}",
                    ))

            return results

        except Exception as e:
            logger.error(f"PA-API SearchItems failed: {e}")
            raise
