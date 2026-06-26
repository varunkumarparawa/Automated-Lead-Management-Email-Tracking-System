import os
import logging
from dotenv import load_dotenv

load_dotenv()

# Configure logging
logger = logging.getLogger(__name__)

# Categories list
CATEGORIES = [
    "AI Automation",
    "Web Development",
    "Business Software",
    "Data Analytics",
    "General Inquiry"
]

def keyword_classify(requirement: str) -> str:
    """
    Classify the requirement based on pre-defined keywords when OpenAI API is unavailable.
    """
    req_lower = requirement.lower()
    
    # 1. AI Automation
    ai_keywords = ["ai", "chatbot", "bot", "ml", "machine learning", "gpt", "llm", "automation", "agent", "openai"]
    if any(kw in req_lower for kw in ai_keywords):
        return "AI Automation"
        
    # 2. Data Analytics
    analytics_keywords = ["dashboard", "report", "analytics", "data", "bi", "visualization", "chart", "graph", "metric"]
    if any(kw in req_lower for kw in analytics_keywords):
        return "Data Analytics"
        
    # 3. Web Development
    web_keywords = ["website", "web", "site", "ecommerce", "e-commerce", "frontend", "backend", "fullstack", "react", "html", "css", "wordpress", "app"]
    if any(kw in req_lower for kw in web_keywords):
        return "Web Development"
        
    # 4. Business Software
    business_keywords = ["crm", "erp", "saas", "billing", "inventory", "management", "software", "system", "business", "portal", "invoice"]
    if any(kw in req_lower for kw in business_keywords):
        return "Business Software"
        
    # 5. Default
    return "General Inquiry"

def classify_requirement(requirement: str) -> str:
    """
    Classify requirement using OpenAI if key exists, otherwise fallback to keyword categorization.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        logger.info("OpenAI API key not found. Using keyword-based fallback classification.")
        return keyword_classify(requirement)
        
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        
        prompt = (
            f"You are an expert lead classifier. Categorize the following client requirement into exactly one of these categories:\n"
            f"- AI Automation\n"
            f"- Web Development\n"
            f"- Business Software\n"
            f"- Data Analytics\n"
            f"- General Inquiry\n\n"
            f"Requirement: \"{requirement}\"\n\n"
            f"Respond with ONLY the exact category name. Do not write explanations, quotes, or markdown."
        )
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a professional assistant that classifies requirements."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=20,
            temperature=0.0
        )
        
        category = response.choices[0].message.content.strip()
        # Clean category name (remove trailing periods, quotes, etc.)
        category = category.replace('"', '').replace("'", "").strip()
        
        if category in CATEGORIES:
            return category
            
        # If model returned something else, find closest match or fallback
        for cat in CATEGORIES:
            if cat.lower() in category.lower():
                return cat
                
        logger.warning(f"OpenAI returned unexpected category '{category}'. Falling back to keywords.")
        return keyword_classify(requirement)
        
    except Exception as e:
        logger.error(f"Error during OpenAI classification: {e}. Falling back to keywords.")
        return keyword_classify(requirement)
