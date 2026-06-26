import html
import time
from collections import defaultdict
from fastapi import HTTPException

# In-memory database of rate-limit buckets: IP -> list of timestamps
_rate_limit_history = defaultdict(list)

def sanitize_text(text: str) -> str:
    """
    Sanitize input text to prevent XSS by escaping HTML special characters
    and trimming leading/trailing whitespace.
    """
    if not text:
        return ""
    # Trim whitespace and escape HTML special characters
    trimmed = text.strip()
    return html.escape(trimmed)

def check_ip_rate_limit(client_ip: str, limit: int = 10, window: int = 60):
    """
    Simple sliding-window rate limiter stored in-memory.
    Default limit is 10 requests per 60 seconds per IP.
    """
    now = time.time()
    timestamps = _rate_limit_history[client_ip]
    
    # Filter out timestamps older than the window
    active_timestamps = [t for t in timestamps if now - t < window]
    _rate_limit_history[client_ip] = active_timestamps
    
    if len(active_timestamps) >= limit:
        raise HTTPException(
            status_code=429, 
            detail="Too many requests. Please wait before submitting again."
        )
        
    _rate_limit_history[client_ip].append(now)
