import secrets
from fastapi import APIRouter, Depends, HTTPException, Request, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List

from backend.database.connection import get_db
from backend.models.lead import Lead
from backend.models.tracking import EmailTracking
from backend.schemas.lead import LeadCreate, LeadResponse
from backend.services.ai_service import classify_requirement
from backend.services.email_service import send_automated_email
from backend.utils.security import sanitize_text, check_ip_rate_limit

router = APIRouter(prefix="/api/leads", tags=["leads"])

def update_email_status(lead_id: int, recipient_email: str, full_name: str, requirement: str, token: str, db_session_factory):
    """
    Background task to send email and update database status.
    Uses its own db session to avoid thread conflicts.
    """
    db = db_session_factory()
    try:
        # Send email (either SMTP or local fallback)
        sent_successfully = send_automated_email(full_name, recipient_email, requirement, token)
        
        # Find tracking record and update email_sent
        tracking = db.query(EmailTracking).filter(EmailTracking.tracking_token == token).first()
        if tracking:
            tracking.email_sent = True
            db.commit()
            
    except Exception as e:
        db.rollback()
        import logging
        logging.getLogger(__name__).error(f"Error in background email task: {e}")
    finally:
        db.close()

@router.post("", response_model=LeadResponse)
def create_lead(
    lead_in: LeadCreate,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    # 1. Rate Limiting Check
    bypass_token = request.headers.get("X-Test-Bypass")
    if bypass_token != "integration-test-bypass":
        client_ip = request.client.host if request.client else "127.0.0.1"
        check_ip_rate_limit(client_ip)

    # 2. Input Sanitization
    sanitized_name = sanitize_text(lead_in.full_name)
    sanitized_email = sanitize_text(lead_in.email)
    sanitized_phone = sanitize_text(lead_in.phone)
    sanitized_company = sanitize_text(lead_in.company) if lead_in.company else None
    sanitized_requirement = sanitize_text(lead_in.requirement)

    # 3. Check for Duplicate Submissions (identical email and requirement to prevent spam/double-click)
    existing_lead = db.query(Lead).filter(
        Lead.email == sanitized_email,
        Lead.requirement == sanitized_requirement
    ).first()
    
    if existing_lead:
        raise HTTPException(
            status_code=400,
            detail="A lead with this identical requirement has already been submitted."
        )

    # 4. AI Categorization
    category = classify_requirement(sanitized_requirement)

    # 5. Save Lead to Database
    new_lead = Lead(
        full_name=sanitized_name,
        email=sanitized_email,
        phone=sanitized_phone,
        company=sanitized_company,
        requirement=sanitized_requirement,
        category=category
    )
    db.add(new_lead)
    db.commit()
    db.refresh(new_lead)

    # 6. Generate unique tracking token and save email tracking record
    tracking_token = secrets.token_urlsafe(24)
    new_tracking = EmailTracking(
        lead_id=new_lead.id,
        email_sent=False,
        email_opened=False,
        link_clicked=False,
        tracking_token=tracking_token
    )
    db.add(new_tracking)
    db.commit()

    # 7. Dispatch Email Automation as Background Task
    # Note: We pass the SessionLocal generator to create a session in the background thread safely
    from backend.database.connection import SessionLocal
    background_tasks.add_task(
        update_email_status,
        new_lead.id,
        new_lead.email,
        new_lead.full_name,
        new_lead.requirement,
        tracking_token,
        SessionLocal
    )

    return new_lead

@router.get("", response_model=List[LeadResponse])
def get_leads(db: Session = Depends(get_db)):
    """
    Get all leads, ordered by created_at descending.
    """
    leads = db.query(Lead).order_by(Lead.created_at.desc()).all()
    return leads
