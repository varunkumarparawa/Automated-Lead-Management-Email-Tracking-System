import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import logging
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# Ensure backend/sent_emails directory exists
SENT_EMAILS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
    "sent_emails"
)
os.makedirs(SENT_EMAILS_DIR, exist_ok=True)

def generate_email_html(full_name: str, requirement: str, tracking_token: str) -> str:
    """
    Generate a polished responsive HTML email template with tracking pixel and tracking link.
    """
    backend_url = os.getenv("BACKEND_URL", "http://localhost:8000")
    open_pixel_url = f"{backend_url}/api/open/{tracking_token}"
    click_link_url = f"{backend_url}/api/click/{tracking_token}"
    
    # Beautiful responsive HTML Email template
    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>We Received Your Inquiry</title>
    <style>
        body {{
            font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
            background-color: #f6f9fc;
            margin: 0;
            padding: 0;
            -webkit-font-smoothing: antialiased;
        }}
        .container {{
            max-width: 600px;
            margin: 40px auto;
            background-color: #ffffff;
            border-radius: 12px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
            overflow: hidden;
            border: 1px solid #eef2f6;
        }}
        .header {{
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
            padding: 40px 20px;
            text-align: center;
            color: #ffffff;
        }}
        .header h1 {{
            margin: 0;
            font-size: 24px;
            font-weight: 700;
            letter-spacing: -0.5px;
        }}
        .content {{
            padding: 40px 30px;
            color: #334155;
            line-height: 1.6;
        }}
        .greeting {{
            font-size: 18px;
            font-weight: 600;
            margin-top: 0;
            margin-bottom: 16px;
            color: #1e293b;
        }}
        .quote-container {{
            background-color: #f8fafc;
            border-left: 4px solid #818cf8;
            padding: 16px 20px;
            margin: 24px 0;
            border-radius: 0 8px 8px 0;
            font-style: italic;
            color: #475569;
        }}
        .btn-container {{
            text-align: center;
            margin: 32px 0 16px 0;
        }}
        .btn {{
            background-color: #4f46e5;
            color: #ffffff !important;
            text-decoration: none;
            padding: 14px 30px;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 600;
            display: inline-block;
            box-shadow: 0 4px 6px -1px rgba(79, 70, 229, 0.2), 0 2px 4px -1px rgba(79, 70, 229, 0.1);
            transition: background-color 0.2s;
        }}
        .footer {{
            background-color: #f8fafc;
            padding: 24px 30px;
            text-align: center;
            font-size: 13px;
            color: #94a3b8;
            border-top: 1px solid #e2e8f0;
        }}
        .footer p {{
            margin: 4px 0;
        }}
        .footer a {{
            color: #4f46e5;
            text-decoration: none;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Lead Confirmation</h1>
        </div>
        <div class="content">
            <p class="greeting">Hello {full_name},</p>
            <p>Thank you for contacting us! We have successfully received your inquiry and our team is already reviewing it.</p>
            
            <p>Here is a summary of the requirement we received from you:</p>
            <div class="quote-container">
                "{requirement}"
            </div>
            
            <p>We will get back to you shortly with more details. In the meantime, please feel free to visit our website to explore our services.</p>
            
            <div class="btn-container">
                <a href="{click_link_url}" class="btn" target="_blank">Visit Our Website</a>
            </div>
        </div>
        <div class="footer">
            <p>&copy; 2026 Lead Management System. All rights reserved.</p>
            <p>If you did not submit this request, please ignore this email.</p>
        </div>
    </div>
    <!-- Transparent tracking pixel -->
    <img src="{open_pixel_url}" width="1" height="1" style="display:none !important; width:1px; height:1px;" alt="" />
</body>
</html>
"""
    return html

def send_automated_email(full_name: str, recipient_email: str, requirement: str, tracking_token: str) -> bool:
    """
    Sends the lead tracking email. Attempts real SMTP delivery if credentials are provided in env,
    otherwise falls back gracefully to writing HTML files locally in backend/sent_emails/.
    """
    html_content = generate_email_html(full_name, requirement, tracking_token)
    
    # SMTP details from env
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USERNAME")
    smtp_pass = os.getenv("SMTP_PASSWORD")
    from_email = os.getenv("SMTP_FROM_EMAIL", "noreply@example.com")
    
    # 1. Fallback if SMTP config is incomplete
    if not smtp_user or not smtp_pass:
        logger.info("SMTP configuration incomplete or empty. Writing email to local file system instead.")
        return save_email_locally(recipient_email, tracking_token, html_content)
        
    # 2. Try sending email via SMTP
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "Thank you for contacting us!"
        msg["From"] = from_email
        msg["To"] = recipient_email
        
        # Plain text version for fallback
        backend_url = os.getenv("BACKEND_URL", "http://localhost:8000")
        click_link_url = f"{backend_url}/api/click/{tracking_token}"
        text_content = (
            f"Hello {full_name},\n\n"
            f"Thank you for contacting us. We received your requirement:\n"
            f"\"{requirement}\"\n\n"
            f"We will contact you shortly.\n\n"
            f"Visit our website here: {click_link_url}\n"
        )
        
        msg.attach(MIMEText(text_content, "plain"))
        msg.attach(MIMEText(html_content, "html"))
        
        server = smtplib.SMTP(smtp_host, smtp_port, timeout=10)
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.sendmail(from_email, recipient_email, msg.as_string())
        server.quit()
        
        logger.info(f"Email successfully sent via SMTP to {recipient_email}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send email via SMTP: {e}. Falling back to saving email locally.")
        return save_email_locally(recipient_email, tracking_token, html_content)

def save_email_locally(recipient: str, token: str, html: str) -> bool:
    """
    Saves the HTML email locally in backend/sent_emails/ for testing/debugging.
    """
    try:
        filename = f"{token}.html"
        filepath = os.path.join(SENT_EMAILS_DIR, filename)
        
        metadata_comment = f"<!-- TO: {recipient} | TOKEN: {token} -->\n"
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(metadata_comment + html)
            
        logger.info(f"Local email fallback: Saved to {filepath}")
        return False  # Return False to signify that SMTP was not used
    except Exception as e:
        logger.error(f"Critical: Failed to save email locally: {e}")
        return False
