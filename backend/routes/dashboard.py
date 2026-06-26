from datetime import datetime, timedelta, timezone
from collections import Counter, defaultdict
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from backend.database.connection import get_db
from backend.models.lead import Lead
from backend.models.tracking import EmailTracking
from backend.schemas.dashboard import DashboardStats, ActivityLog, TimelineEntry

router = APIRouter(tags=["dashboard"])

@router.get("/api/dashboard", response_model=DashboardStats)
@router.get("/api/stats", response_model=DashboardStats)
def get_dashboard_metrics(db: Session = Depends(get_db)):
    """
    Get dashboard metrics, charts data, recent lead records, and recent activities.
    Supports both /api/dashboard and /api/stats to satisfy all prompt requirements.
    """
    leads = db.query(Lead).all()
    # Join with Lead to ensure tracking has access to lead details
    trackings = db.query(EmailTracking).join(Lead).all()
    
    total_leads = len(leads)
    total_emails_sent = sum(1 for t in trackings if t.email_sent)
    total_emails_opened = sum(1 for t in trackings if t.email_opened)
    total_link_clicks = sum(1 for t in trackings if t.link_clicked)
    
    # Calculations
    open_rate = (total_emails_opened / total_emails_sent * 100) if total_emails_sent > 0 else 0.0
    click_rate = (total_link_clicks / total_emails_sent * 100) if total_emails_sent > 0 else 0.0
    
    # 1. Recent Leads
    recent_leads = sorted(leads, key=lambda l: l.created_at, reverse=True)[:5]
    
    # 2. Recent Activities (Union of submissions, opens, and clicks)
    activities = []
    
    for lead in leads:
        activities.append(
            ActivityLog(
                id=f"lead_sub_{lead.id}",
                type="lead_submission",
                description=f"Lead submitted by {lead.full_name} ({lead.company or 'No Company'})",
                timestamp=lead.created_at
            )
        )
        
    for t in trackings:
        if t.email_sent:
            # Email send is queued immediately during lead capture
            activities.append(
                ActivityLog(
                    id=f"email_sent_{t.id}",
                    type="email_sent",
                    description=f"Auto-responder email dispatched to {t.lead.email}",
                    timestamp=t.lead.created_at
                )
            )
        if t.email_opened and t.opened_at:
            activities.append(
                ActivityLog(
                    id=f"email_open_{t.id}",
                    type="email_opened",
                    description=f"Email opened by {t.lead.full_name}",
                    timestamp=t.opened_at
                )
            )
        if t.link_clicked and t.clicked_at:
            activities.append(
                ActivityLog(
                    id=f"link_click_{t.id}",
                    type="link_clicked",
                    description=f"Website link clicked by {t.lead.full_name}",
                    timestamp=t.clicked_at
                )
            )
            
    # Sort activities by timestamp descending
    recent_activity = sorted(activities, key=lambda a: a.timestamp, reverse=True)[:15]
    
    # 3. Categorization Distribution
    category_list = [lead.category or "General Inquiry" for lead in leads]
    category_counts = Counter(category_list)
    
    # Ensure all target categories exist in the mapping for chart rendering
    for cat in ["AI Automation", "Web Development", "Business Software", "Data Analytics", "General Inquiry"]:
        if cat not in category_counts:
            category_counts[cat] = 0
            
    # 4. Timeline data (last 7 days bucketed by date)
    timeline_dict = defaultdict(lambda: {"leads": 0, "opens": 0, "clicks": 0})
    
    # Pre-populate last 7 days in the dict
    today = datetime.now(timezone.utc).date()
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_str = day.strftime("%Y-%m-%d")
        timeline_dict[day_str] = {"leads": 0, "opens": 0, "clicks": 0}
        
    for lead in leads:
        lead_date_str = lead.created_at.date().strftime("%Y-%m-%d")
        if lead_date_str in timeline_dict:
            timeline_dict[lead_date_str]["leads"] += 1
            
    for t in trackings:
        if t.email_opened and t.opened_at:
            open_date_str = t.opened_at.date().strftime("%Y-%m-%d")
            if open_date_str in timeline_dict:
                timeline_dict[open_date_str]["opens"] += 1
        if t.link_clicked and t.clicked_at:
            click_date_str = t.clicked_at.date().strftime("%Y-%m-%d")
            if click_date_str in timeline_dict:
                timeline_dict[click_date_str]["clicks"] += 1
                
    timeline_data = [
        TimelineEntry(
            date=date_str,
            leads=vals["leads"],
            opens=vals["opens"],
            clicks=vals["clicks"]
        )
        for date_str, vals in sorted(timeline_dict.items())
    ]
    
    return DashboardStats(
        total_leads=total_leads,
        total_emails_sent=total_emails_sent,
        total_emails_opened=total_emails_opened,
        open_rate=round(open_rate, 2),
        total_link_clicks=total_link_clicks,
        click_rate=round(click_rate, 2),
        recent_leads=recent_leads,
        recent_activity=recent_activity,
        category_counts=dict(category_counts),
        timeline_data=timeline_data
    )
