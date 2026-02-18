"""
Mock implementation of the Amazon API provider.
Provides realistic product data and commission rates without requiring real API credentials.
"""

import random
import hashlib
from datetime import datetime, timezone

from app.services.amazon_api import AmazonAPIProvider, ProductInfo, CommissionRateInfo


# Realistic Amazon commission rates by category (2024/2025)
COMMISSION_RATES: list[CommissionRateInfo] = [
    CommissionRateInfo("Amazon Games", 20.0, ["Luna Controller", "Amazon Game Studios titles"]),
    CommissionRateInfo("Luxury Beauty", 10.0, ["La Mer, Chanel, Dior fragrances"]),
    CommissionRateInfo("Luxury Stores Beauty", 10.0, ["Premium skincare, high-end cosmetics"]),
    CommissionRateInfo("Amazon Explore", 10.0, ["Virtual tours, online experiences"]),
    CommissionRateInfo("Amazon Haul", 7.0, ["Budget items, value deals"]),
    CommissionRateInfo("Digital Music", 5.0, ["MP3 albums, Amazon Music tracks"]),
    CommissionRateInfo("Physical Music", 5.0, ["Vinyl records, CDs, Blu-ray concerts"]),
    CommissionRateInfo("Handmade", 5.0, ["Artisan jewelry, hand-crafted decor"]),
    CommissionRateInfo("Digital Videos", 5.0, ["Movie rentals, TV show purchases"]),
    CommissionRateInfo("Physical Books", 4.5, ["Paperbacks, hardcovers, textbooks"]),
    CommissionRateInfo("Kitchen", 4.5, ["Instant Pot, KitchenAid, air fryers"]),
    CommissionRateInfo("Automotive", 4.5, ["Car accessories, dash cams, floor mats"]),
    CommissionRateInfo("Amazon Devices", 4.0, ["Echo Dot, Kindle Paperwhite, Fire TV Stick"]),
    CommissionRateInfo("Fashion", 4.0, ["Nike sneakers, Ray-Ban sunglasses, Samsonite luggage"]),
    CommissionRateInfo("Watches", 4.0, ["Casio G-Shock, Seiko, Fossil"]),
    CommissionRateInfo("Jewelry", 4.0, ["Sterling silver rings, diamond pendants"]),
    CommissionRateInfo("Shoes", 4.0, ["Running shoes, boots, sandals"]),
    CommissionRateInfo("Handbags & Accessories", 4.0, ["Coach, Michael Kors, leather wallets"]),
    CommissionRateInfo("All Other Categories", 4.0, ["General merchandise"]),
    CommissionRateInfo("Toys & Games", 3.0, ["LEGO sets, board games, action figures"]),
    CommissionRateInfo("Furniture", 3.0, ["Office chairs, standing desks, bookshelves"]),
    CommissionRateInfo("Home", 3.0, ["Bedding, curtains, storage organizers"]),
    CommissionRateInfo("Home Improvement", 3.0, ["Power tools, smart locks, LED bulbs"]),
    CommissionRateInfo("Lawn & Garden", 3.0, ["Lawn mowers, garden hoses, planters"]),
    CommissionRateInfo("Pets", 3.0, ["Dog food, cat toys, aquarium supplies"]),
    CommissionRateInfo("Beauty", 3.0, ["CeraVe, Neutrogena, makeup brushes"]),
    CommissionRateInfo("Musical Instruments", 3.0, ["Yamaha keyboards, guitar strings, microphones"]),
    CommissionRateInfo("Sports & Outdoors", 3.0, ["Yoga mats, camping tents, dumbbells"]),
    CommissionRateInfo("Baby", 3.0, ["Strollers, cribs, baby monitors"]),
    CommissionRateInfo("Headphones", 3.0, ["AirPods, Sony WH-1000XM5, Bose"]),
    CommissionRateInfo("PC & Components", 2.5, ["GPUs, SSDs, RAM, monitors"]),
    CommissionRateInfo("DVD & Blu-Ray", 2.5, ["Movie collections, TV series box sets"]),
    CommissionRateInfo("Televisions", 2.0, ["Samsung OLED, LG 4K, Sony Bravia"]),
    CommissionRateInfo("Digital Video Games", 2.0, ["Steam codes, Xbox digital, PS5 digital"]),
    CommissionRateInfo("Amazon Fresh", 1.0, ["Groceries, fresh produce"]),
    CommissionRateInfo("Physical Video Games & Consoles", 1.0, ["PS5, Xbox Series X, Nintendo Switch"]),
    CommissionRateInfo("Grocery", 1.0, ["Pantry items, snacks, beverages"]),
    CommissionRateInfo("Health & Personal Care", 1.0, ["Vitamins, first aid, supplements"]),
]

# Mock product catalog — realistic products by category
MOCK_PRODUCTS: dict[str, list[dict]] = {
    "Electronics": [
        {"title": "Sony WH-1000XM5 Wireless Noise Cancelling Headphones", "price": 348.00, "category": "Headphones", "image": "https://m.media-amazon.com/images/I/51aYfyYSq+L._AC_SL1500_.jpg"},
        {"title": "Apple AirPods Pro (2nd Generation)", "price": 189.99, "category": "Headphones", "image": "https://m.media-amazon.com/images/I/61SUj2aKoEL._AC_SL1500_.jpg"},
        {"title": "Samsung 65-Inch Crystal UHD 4K Smart TV", "price": 547.99, "category": "Televisions", "image": "https://m.media-amazon.com/images/I/71RiQZ0J2SL._AC_SL1500_.jpg"},
        {"title": "Logitech MX Master 3S Wireless Mouse", "price": 99.99, "category": "PC & Components", "image": "https://m.media-amazon.com/images/I/61ni3t1ryQL._AC_SL1500_.jpg"},
    ],
    "Home & Kitchen": [
        {"title": "Instant Pot Duo 7-in-1 Electric Pressure Cooker", "price": 89.95, "category": "Kitchen", "image": "https://m.media-amazon.com/images/I/71V1LuqacTL._AC_SL1500_.jpg"},
        {"title": "Ninja DZ201 Foodi 8-Qt 2-Basket Air Fryer", "price": 149.99, "category": "Kitchen", "image": "https://m.media-amazon.com/images/I/81HnEHtaACL._AC_SL1500_.jpg"},
        {"title": "LEVOIT Air Purifier for Home Large Room", "price": 189.99, "category": "Home", "image": "https://m.media-amazon.com/images/I/51YPbknCOcL._AC_SL1500_.jpg"},
    ],
    "Books": [
        {"title": "Atomic Habits by James Clear", "price": 11.98, "category": "Physical Books", "image": "https://m.media-amazon.com/images/I/81bGKUa1e0L._AC_SL1500_.jpg"},
        {"title": "The Pragmatic Programmer (20th Anniversary)", "price": 44.34, "category": "Physical Books", "image": "https://m.media-amazon.com/images/I/51IA4hT6jrL._AC_SL1500_.jpg"},
    ],
    "Fashion": [
        {"title": "Ray-Ban RB2132 New Wayfarer Sunglasses", "price": 163.00, "category": "Fashion", "image": "https://m.media-amazon.com/images/I/41dZHxuVpGL._AC_SL1000_.jpg"},
        {"title": "Casio G-Shock DW5600E-1V Classic Watch", "price": 46.55, "category": "Watches", "image": "https://m.media-amazon.com/images/I/71pCmPWC7ML._AC_SL1500_.jpg"},
    ],
    "Sports": [
        {"title": "Bowflex SelectTech 552 Adjustable Dumbbells", "price": 429.00, "category": "Sports & Outdoors", "image": "https://m.media-amazon.com/images/I/71cSNjBfOaL._AC_SL1500_.jpg"},
        {"title": "LifeStraw Personal Water Filter", "price": 12.74, "category": "Sports & Outdoors", "image": "https://m.media-amazon.com/images/I/51V33wlGF2L._AC_SL1500_.jpg"},
    ],
    "Amazon Devices": [
        {"title": "Echo Dot (5th Gen) Smart Speaker with Alexa", "price": 49.99, "category": "Amazon Devices", "image": "https://m.media-amazon.com/images/I/71xoR4A+wDL._AC_SL1000_.jpg"},
        {"title": "Kindle Paperwhite (16 GB) - 6.8\" Display", "price": 139.99, "category": "Amazon Devices", "image": "https://m.media-amazon.com/images/I/61PyCaOPDQL._AC_SL1000_.jpg"},
        {"title": "Fire TV Stick 4K Max Streaming Device", "price": 39.99, "category": "Amazon Devices", "image": "https://m.media-amazon.com/images/I/51CgKGfMelL._AC_SL1000_.jpg"},
    ],
    "Gaming": [
        {"title": "PlayStation 5 Console (Slim)", "price": 499.99, "category": "Physical Video Games & Consoles", "image": "https://m.media-amazon.com/images/I/51mKskVNYfL._AC_SL1500_.jpg"},
        {"title": "Nintendo Switch OLED Model", "price": 349.99, "category": "Physical Video Games & Consoles", "image": "https://m.media-amazon.com/images/I/61nqNmCd+3L._AC_SL1500_.jpg"},
    ],
}


def _generate_asin(seed: str) -> str:
    """Generate a deterministic ASIN-like string from a seed."""
    h = hashlib.md5(seed.encode()).hexdigest().upper()
    return "B0" + h[:8]


class AmazonMockProvider(AmazonAPIProvider):
    """
    Mock Amazon API that returns realistic product data.
    Fully functional without any external API credentials.
    """

    def __init__(self):
        self._authenticated = False

    async def authenticate(self) -> bool:
        """Simulate successful authentication."""
        self._authenticated = True
        return True

    async def get_product_info(self, asin: str) -> ProductInfo:
        """Return product info for a given ASIN. Generates deterministic mock data."""
        # Try to find product by ASIN in our catalog
        for category_products in MOCK_PRODUCTS.values():
            for product in category_products:
                if _generate_asin(product["title"]) == asin:
                    return ProductInfo(
                        asin=asin,
                        title=product["title"],
                        price=product["price"],
                        category=product["category"],
                        image_url=product["image"],
                        url=f"https://www.amazon.com/dp/{asin}",
                    )

        # Generate a random product for unknown ASINs
        random.seed(asin)
        all_products = []
        for products in MOCK_PRODUCTS.values():
            all_products.extend(products)
        product = random.choice(all_products)

        return ProductInfo(
            asin=asin,
            title=product["title"],
            price=product["price"],
            category=product["category"],
            image_url=product["image"],
            url=f"https://www.amazon.com/dp/{asin}",
        )

    async def get_commission_rates(self) -> list[CommissionRateInfo]:
        """Return the full commission rate schedule."""
        return COMMISSION_RATES

    async def search_products(self, keywords: str, category: str = "") -> list[ProductInfo]:
        """Search mock products by keywords."""
        results = []
        keywords_lower = keywords.lower()

        for cat, products in MOCK_PRODUCTS.items():
            if category and category.lower() not in cat.lower():
                continue
            for product in products:
                if keywords_lower in product["title"].lower() or keywords_lower in product["category"].lower():
                    asin = _generate_asin(product["title"])
                    results.append(ProductInfo(
                        asin=asin,
                        title=product["title"],
                        price=product["price"],
                        category=product["category"],
                        image_url=product["image"],
                        url=f"https://www.amazon.com/dp/{asin}",
                    ))

        # If no matches, return some random products
        if not results:
            all_products = []
            for products in MOCK_PRODUCTS.values():
                all_products.extend(products)
            samples = random.sample(all_products, min(5, len(all_products)))
            for product in samples:
                asin = _generate_asin(product["title"])
                results.append(ProductInfo(
                    asin=asin,
                    title=product["title"],
                    price=product["price"],
                    category=product["category"],
                    image_url=product["image"],
                    url=f"https://www.amazon.com/dp/{asin}",
                ))

        return results

    def get_commission_rate_for_category(self, category: str) -> float:
        """Get the commission rate for a specific category."""
        for rate in COMMISSION_RATES:
            if rate.category.lower() == category.lower():
                return rate.rate
        return 4.0  # Default: "All Other Categories"
