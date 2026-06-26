from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from backend.database.connection import Base

class EmailTracking(Base):
    __tablename__ = "email_tracking"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id", ondelete="CASCADE"), nullable=False)
    email_sent = Column(Boolean, default=False)
    email_opened = Column(Boolean, default=False)
    opened_at = Column(DateTime, nullable=True)
    link_clicked = Column(Boolean, default=False)
    clicked_at = Column(DateTime, nullable=True)
    tracking_token = Column(String, unique=True, index=True, nullable=False)

    # Establish relationship back to Lead
    lead = relationship("Lead", backref="tracking_records")

    def to_dict(self):
        return {
            "id": self.id,
            "lead_id": self.lead_id,
            "email_sent": self.email_sent,
            "email_opened": self.email_opened,
            "opened_at": self.opened_at.isoformat() if self.opened_at else None,
            "link_clicked": self.link_clicked,
            "clicked_at": self.clicked_at.isoformat() if self.clicked_at else None,
            "tracking_token": self.tracking_token
        }
