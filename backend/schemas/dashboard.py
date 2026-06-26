from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from backend.schemas.lead import LeadResponse

class ActivityLog(BaseModel):
    id: str
    type: str  # 'lead_submission', 'email_sent', 'email_opened', 'link_clicked'
    description: str
    timestamp: datetime

class TimelineEntry(BaseModel):
    date: str  # YYYY-MM-DD
    leads: int
    opens: int
    clicks: int

class DashboardStats(BaseModel):
    total_leads: int
    total_emails_sent: int
    total_emails_opened: int
    open_rate: float
    total_link_clicks: int
    click_rate: float
    recent_leads: List[LeadResponse]
    recent_activity: List[ActivityLog]
    category_counts: Dict[str, int]
    timeline_data: List[TimelineEntry]
