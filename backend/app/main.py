"""
FastAPI application entry point.
Configures CORS, includes all routers, and provides the redirect endpoint.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.database import init_db, get_db
from app.models import AffiliateLink
from app.routers import links, rates, transactions, dashboard

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup/shutdown lifecycle."""
    logger.info("Initializing database...")
    init_db()
    logger.info(f"Amazon API mode: {settings.AMAZON_API_MODE}")
    logger.info("Application started successfully")
    yield
    logger.info("Application shutting down")


app = FastAPI(
    title="Amazon Affiliate Automation & Analytics",
    description=(
        "Automates the Amazon Affiliate workflow: link generation, "
        "transaction verification, and accounting dashboard."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(links.router)
app.include_router(rates.router)
app.include_router(transactions.router)
app.include_router(dashboard.router)


# ── Health & Info ────────────────────────────────────────────────

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint — API health check and info."""
    return {
        "name": "Amazon Affiliate Automation API",
        "version": "1.0.0",
        "status": "running",
        "api_mode": settings.AMAZON_API_MODE,
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "api_mode": settings.AMAZON_API_MODE}


# ── Redirect Endpoint ───────────────────────────────────────────

@app.get("/r/{link_id}", tags=["Redirect"])
async def redirect_to_product(
    link_id: int,
    db: Session = Depends(get_db),
):
    """
    Redirect endpoint for affiliate links.

    Simulates the affiliate redirect flow:
    1. Look up the affiliate link by ID
    2. Increment the click counter
    3. 302-redirect the user to the tagged Amazon product URL
    """
    link = db.query(AffiliateLink).filter(AffiliateLink.id == link_id).first()
    if not link:
        raise HTTPException(status_code=404, detail=f"Link {link_id} not found")

    # Track the click
    link.click_count = (link.click_count or 0) + 1
    db.commit()

    logger.info(f"Redirecting link {link_id} (ASIN: {link.asin}) → {link.tagged_url}")
    return RedirectResponse(url=link.tagged_url, status_code=302)
