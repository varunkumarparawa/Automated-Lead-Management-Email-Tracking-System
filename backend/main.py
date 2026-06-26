import os
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Import database engine and Base
from backend.database.connection import engine, Base

# Import all models to ensure they are registered for database creation
from backend.models.lead import Lead
from backend.models.tracking import EmailTracking

# Import routers
from backend.routes import leads, tracking, dashboard

load_dotenv()

# Initialize Database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Automated Lead Management & Email Tracking API",
    description="Backend service for capturing leads, classifying requirements, and tracking email open/click metrics.",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root route for API confirmation
@app.get("/")
def read_root():
    return {
        "status": "online",
        "message": "Automated Lead Management & Email Tracking System API is running.",
        "docs_url": "/docs"
    }

# Register Routers
app.include_router(leads.router)
app.include_router(tracking.router)
app.include_router(dashboard.router)

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("backend.main:app", host="0.0.0.0", port=port, reload=True)
