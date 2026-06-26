from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class EmailTrackingResponse(BaseModel):
    id: int
    lead_id: int
    email_sent: bool
    email_opened: bool
    opened_at: Optional[datetime] = None
    link_clicked: bool
    clicked_at: Optional[datetime] = None
    tracking_token: str

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
