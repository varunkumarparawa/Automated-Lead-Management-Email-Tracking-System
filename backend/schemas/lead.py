import re
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator

class LeadCreate(BaseModel):
    full_name: str = Field(..., min_length=1, description="Lead's full name")
    email: EmailStr = Field(..., description="Lead's email address")
    phone: str = Field(..., min_length=7, description="Lead's phone number")
    company: Optional[str] = Field(None, description="Lead's company (optional)")
    requirement: str = Field(..., min_length=1, description="Lead's project requirements")

    @field_validator('full_name', 'phone', 'company', 'requirement', mode='before')
    @classmethod
    def trim_whitespace(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator('phone')
    @classmethod
    def validate_phone(cls, value):
        # Basic validation allowing: + at beginning, digits, spaces, hyphens, parentheses
        cleaned = re.sub(r'[\s\-()]+', '', value)
        if not re.match(r'^\+?[0-9]{7,15}$', cleaned):
            raise ValueError('Invalid phone number format. Must contain between 7 to 15 digits.')
        return value

class LeadResponse(BaseModel):
    id: int
    full_name: str
    email: str
    phone: str
    company: Optional[str] = None
    requirement: str
    category: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
