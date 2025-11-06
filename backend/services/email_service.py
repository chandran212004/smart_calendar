import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os
from sqlalchemy.orm import Session
from database import SessionLocal
from models import EmailLog

async def send_email(
    to_email: str = None,
    subject: str = None,
    content: str = None,
    email_log_id: int = None,
    db: Session = None,
    recipients: list = None,
    sender_email: str = None
):
    """Send email and update the email log status"""
    if not db:
        db = SessionLocal()
        should_close = True
    else:
        should_close = False
    
    try:
        # Get email log
        email_log = db.query(EmailLog).filter(EmailLog.id == email_log_id).first()
        if not email_log:
            return
        
        # Use provided parameters or get from email log
        if not recipients:
            recipients = [to_email] if to_email else email_log.recipients
        if not subject:
            subject = email_log.subject
        if not content:
            content = email_log.content
        
        # SMTP configuration
        smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        smtp_username = os.getenv("SMTP_USERNAME")
        smtp_password = os.getenv("SMTP_PASSWORD")
        
        if not smtp_username or not smtp_password:
            email_log.status = "failed"
            email_log.sent_at = datetime.utcnow()
            db.commit()
            print("SMTP credentials not configured")
            return
        
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = smtp_username
        message["To"] = ", ".join(recipients)
        
        # Convert plain text to HTML with proper formatting
        if not content.strip().startswith('<'):
            # Plain text content - convert to HTML
            # Replace both literal \n strings and actual newlines
            formatted_content = content.replace('\\n', '<br>').replace('\n', '<br>')
            
            html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .email-container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ font-size: 18px; font-weight: bold; margin-bottom: 20px; }}
        .section {{ margin: 20px 0; }}
        .section-title {{ font-weight: bold; font-size: 16px; margin: 15px 0 10px 0; }}
        .details {{ margin-left: 20px; }}
        .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #666; }}
    </style>
</head>
<body>
    <div class="email-container">
        {formatted_content}
    </div>
</body>
</html>
"""
            html_part = MIMEText(html_content, "html")
        else:
            # Already HTML
            html_part = MIMEText(content, "html")
        
        message.attach(html_part)
        
        # Send email
        await aiosmtplib.send(
            message,
            hostname=smtp_server,
            port=smtp_port,
            start_tls=True,
            username=smtp_username,
            password=smtp_password,
        )
        
        # Update email log
        email_log.status = "sent"
        email_log.sent_at = datetime.utcnow()
        db.commit()
        
        print(f"Email sent successfully to {recipients}")
        
    except Exception as e:
        # Update email log with failure
        if email_log:
            email_log.status = "failed"
            email_log.sent_at = datetime.utcnow()
            db.commit()
        print(f"Failed to send email: {str(e)}")
        
    finally:
        if should_close:
            db.close()

def format_email_content(content: str) -> str:
    """Format plain text content to HTML"""
    # Simple text to HTML conversion
    html_content = content.replace('\n', '<br>')
    return f"""
    <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            {html_content}
        </body>
    </html>
    """
