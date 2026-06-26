import os
import sys
import secrets
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

# Ensure backend folder is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.database.connection import SessionLocal, engine, Base
from backend.models.lead import Lead
from backend.models.tracking import EmailTracking

load_dotenv()

def seed_db():
    print("Initializing SQLite tables...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Check if DB has data already
        if db.query(Lead).first() is not None:
            print("Database already contains records. Skipping seed.")
            return

        print("Seeding sample leads and email tracking telemetry...")
        
        now = datetime.now(timezone.utc)
        
        # 7 historical leads covering a week of activities
        samples = [
            {
                "full_name": "Sarah Jenkins",
                "email": "sarah.j@vertexai.com",
                "phone": "+1 (555) 492-3021",
                "company": "Vertex AI",
                "requirement": "Looking to integrate a conversational chatbot to automate client support tickets.",
                "category": "AI Automation",
                "days_ago": 6,
                "opened": True,
                "clicked": True
            },
            {
                "full_name": "Marcus Aurelius",
                "email": "marcus@rome.org",
                "phone": "+39 (06) 1234-5678",
                "company": "Stoic Meditations",
                "requirement": "Need a responsive blogs web app with SEO support and dark mode toggle.",
                "category": "Web Development",
                "days_ago": 5,
                "opened": True,
                "clicked": False
            },
            {
                "full_name": "Linus Torvalds",
                "email": "linus@linuxfoundation.org",
                "phone": "+1 (555) 293-1092",
                "company": "Linux Foundation",
                "requirement": "We need a dashboard system to track developer patch contributions and repository analytics.",
                "category": "Data Analytics",
                "days_ago": 4,
                "opened": False,
                "clicked": False
            },
            {
                "full_name": "Ada Lovelace",
                "email": "ada@analyticalengine.net",
                "phone": "+44 (20) 7946-0958",
                "company": "Babbage Labs",
                "requirement": "We need a customized ERP software to manage mechanical engine inventories and parts billing.",
                "category": "Business Software",
                "days_ago": 3,
                "opened": True,
                "clicked": True
            },
            {
                "full_name": "Bruce Wayne",
                "email": "bruce@wayneenterprise.com",
                "phone": "+1 (555) 918-3829",
                "company": "Wayne Enterprises",
                "requirement": "I'd like a price quote for a secure portal. Contact me at night.",
                "category": "General Inquiry",
                "days_ago": 2,
                "opened": True,
                "clicked": False
            },
            {
                "full_name": "Alan Turing",
                "email": "turing@bletchleypark.org",
                "phone": "+44 (190) 864-0134",
                "company": "Enigma Solutions",
                "requirement": "Need an automation system to ingest and analyze decrypted strings.",
                "category": "AI Automation",
                "days_ago": 1,
                "opened": True,
                "clicked": True
            },
            {
                "full_name": "Grace Hopper",
                "email": "grace.hopper@usnavy.mil",
                "phone": "+1 (703) 555-0144",
                "company": "US Navy",
                "requirement": "I have basic questions about custom compiler support and language translation modules.",
                "category": "General Inquiry",
                "days_ago": 0,
                "opened": False,
                "clicked": False
            }
        ]

        for s in samples:
            # Shift submission timestamp
            created_at = now - timedelta(days=s["days_ago"], hours=3)
            
            lead = Lead(
                full_name=s["full_name"],
                email=s["email"],
                phone=s["phone"],
                company=s["company"],
                requirement=s["requirement"],
                category=s["category"],
                created_at=created_at
            )
            db.add(lead)
            db.commit()
            db.refresh(lead)
            
            # Create tracking record
            opened_at = created_at + timedelta(minutes=45) if s["opened"] else None
            clicked_at = opened_at + timedelta(minutes=15) if s["clicked"] and opened_at else None
            
            tracking = EmailTracking(
                lead_id=lead.id,
                email_sent=True,
                email_opened=s["opened"],
                opened_at=opened_at,
                link_clicked=s["clicked"],
                clicked_at=clicked_at,
                tracking_token=secrets.token_urlsafe(24)
            )
            db.add(tracking)
            db.commit()

        print("Database seeded with sample metrics successfully!")
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_db()
