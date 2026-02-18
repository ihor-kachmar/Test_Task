"""
Affiliate link generation service.
Handles URL parsing, ASIN extraction, and tagged URL creation.
"""

import re
from urllib.parse import urlparse, parse_qs

from sqlalchemy.orm import Session

from app.config import settings
from app.models import AffiliateLink
from app.services.amazon_api import AmazonAPIProvider


# Regex patterns for extracting ASIN from various Amazon URL formats
ASIN_PATTERNS = [
    r"/dp/([A-Z0-9]{10})",
    r"/gp/product/([A-Z0-9]{10})",
    r"/product/([A-Z0-9]{10})",
    r"/ASIN/([A-Z0-9]{10})",
    r"/gp/aw/d/([A-Z0-9]{10})",
]

# Simple ASIN format validation
ASIN_REGEX = re.compile(r"^[A-Z0-9]{10}$")


def extract_asin(url_or_asin: str) -> str:
    """
    Extract ASIN from an Amazon URL or validate a raw ASIN.

    Supports formats:
        - https://www.amazon.com/dp/B09V3KXJPB
        - https://www.amazon.com/gp/product/B09V3KXJPB
        - https://amazon.com/Some-Product-Name/dp/B09V3KXJPB/ref=...
        - B09V3KXJPB (raw ASIN)

    Raises:
        ValueError: If no valid ASIN can be extracted.
    """
    url_or_asin = url_or_asin.strip()

    # Check if it's already a bare ASIN
    if ASIN_REGEX.match(url_or_asin.upper()):
        return url_or_asin.upper()

    # Try to extract ASIN from URL
    for pattern in ASIN_PATTERNS:
        match = re.search(pattern, url_or_asin, re.IGNORECASE)
        if match:
            return match.group(1).upper()

    # Try query parameter
    parsed = urlparse(url_or_asin)
    qs = parse_qs(parsed.query)
    if "ASIN" in qs:
        return qs["ASIN"][0].upper()

    raise ValueError(
        f"Could not extract ASIN from: {url_or_asin}. "
        f"Please provide a valid Amazon URL or 10-character ASIN."
    )


def build_tagged_url(asin: str, partner_tag: str, marketplace: str = "www.amazon.com") -> str:
    """Build a tagged Amazon affiliate URL."""
    return f"https://{marketplace}/dp/{asin}?tag={partner_tag}"


async def generate_affiliate_link(
    url_or_asin: str,
    db: Session,
    amazon_api: AmazonAPIProvider,
) -> AffiliateLink:
    """
    Generate an affiliate link from a product URL or ASIN.

    1. Extract ASIN from input
    2. Fetch product info from Amazon API
    3. Build tagged URL
    4. Persist to database

    Returns:
        AffiliateLink: The created link record.
    """
    asin = extract_asin(url_or_asin)
    partner_tag = settings.AMAZON_PARTNER_TAG
    marketplace = settings.AMAZON_MARKETPLACE

    # Get product details from Amazon API
    product_info = await amazon_api.get_product_info(asin)

    # Build the tagged affiliate URL
    tagged_url = build_tagged_url(asin, partner_tag, marketplace)

    # Normalize the original URL
    original_url = url_or_asin if url_or_asin.startswith("http") else f"https://{marketplace}/dp/{asin}"

    # Create and persist the link
    link = AffiliateLink(
        original_url=original_url,
        asin=asin,
        tagged_url=tagged_url,
        partner_tag=partner_tag,
        product_name=product_info.title,
        product_price=product_info.price,
        product_category=product_info.category,
        product_image_url=product_info.image_url,
    )
    db.add(link)
    db.commit()
    db.refresh(link)

    return link
