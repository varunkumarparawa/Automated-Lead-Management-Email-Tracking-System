import os
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from backend.database.connection import get_db
from backend.models.tracking import EmailTracking

load_dotenv()

router = APIRouter(tags=["tracking"])

# Transparent 1x1 pixel GIF in bytes
PIXEL_BYTES = b"GIF89a\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff\x00\x00\x00!\xf9\x04\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"

@router.get("/api/open/{tracking_token}")
def track_email_open(tracking_token: str, db: Session = Depends(get_db)):
    """
    Email open tracking endpoint. Returns a 1x1 transparent GIF.
    Updates email_opened to true and sets opened_at (first open counts).
    """
    tracking = db.query(EmailTracking).filter(EmailTracking.tracking_token == tracking_token).first()
    
    if tracking:
        # Only record the first open
        if not tracking.email_opened:
            tracking.email_opened = True
            tracking.opened_at = datetime.now(timezone.utc)
            db.commit()
            
    # Always return the tracking pixel
    return Response(
        content=PIXEL_BYTES,
        media_type="image/gif",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0"
        }
    )

@router.get("/api/click/{tracking_token}")
def track_link_click(tracking_token: str, db: Session = Depends(get_db)):
    """
    Email link click tracking endpoint. Redirects the user to the configured website.
    Updates link_clicked to true and sets clicked_at (first click counts).
    """
    tracking = db.query(EmailTracking).filter(EmailTracking.tracking_token == tracking_token).first()
    
    if tracking:
        # Only record the first click
        if not tracking.link_clicked:
            tracking.link_clicked = True
            tracking.clicked_at = datetime.now(timezone.utc)
            db.commit()
            
    # Redirect to the configured website
    target_url = os.getenv("REDIRECT_URL", "https://example.com")
    return RedirectResponse(url=target_url)
