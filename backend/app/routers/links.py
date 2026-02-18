"""
Affiliate link API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import AffiliateLink
from app.schemas import LinkGenerateRequest, LinkResponse
from app.services.link_service import generate_affiliate_link
from app.services.amazon_mock import AmazonMockProvider
from app.services.amazon_live import AmazonLiveProvider
from app.config import settings

router = APIRouter(prefix="/api/links", tags=["Affiliate Links"])


def _get_amazon_api():
    """Get the configured Amazon API provider."""
    if settings.AMAZON_API_MODE == "live":
        return AmazonLiveProvider()
    return AmazonMockProvider()


def _link_to_response(link: AffiliateLink) -> LinkResponse:
    """Convert an AffiliateLink model to a response schema."""
    return LinkResponse(
        id=link.id,
        original_url=link.original_url,
        asin=link.asin,
        tagged_url=link.tagged_url,
        partner_tag=link.partner_tag,
        product_name=link.product_name,
        product_price=link.product_price,
        product_category=link.product_category,
        product_image_url=link.product_image_url,
        click_count=link.click_count or 0,
        redirect_url=f"/r/{link.id}",
        created_at=link.created_at,
    )


@router.post("/generate", response_model=LinkResponse, status_code=201)
async def create_affiliate_link(
    request: LinkGenerateRequest,
    db: Session = Depends(get_db),
):
    """
    Generate a new affiliate link from an Amazon product URL or ASIN.

    - Parses the input to extract ASIN
    - Fetches product info from Amazon API (mock or live)
    - Creates a tagged affiliate URL
    - Stores the link in the database
    """
    try:
        amazon_api = _get_amazon_api()
        link = await generate_affiliate_link(request.url, db, amazon_api)
        return _link_to_response(link)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate link: {str(e)}")


@router.get("", response_model=list[LinkResponse])
async def list_links(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """List all generated affiliate links."""
    links = (
        db.query(AffiliateLink)
        .order_by(AffiliateLink.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [_link_to_response(link) for link in links]


@router.get("/{link_id}", response_model=LinkResponse)
async def get_link(
    link_id: int,
    db: Session = Depends(get_db),
):
    """Get a specific affiliate link by ID."""
    link = db.query(AffiliateLink).filter(AffiliateLink.id == link_id).first()
    if not link:
        raise HTTPException(status_code=404, detail=f"Link with ID {link_id} not found")
    return _link_to_response(link)
