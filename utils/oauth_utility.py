import random
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import smtplib
from core import SMTP_SERVER, SMTP_PORT, SMTP_EMAIL, SMTP_PASSWORD

def generate_otp_code() -> str:
    """Generate a numeric OTP code of given length"""
    return str(random.randint(100000, 999999))

def send_email_otp(to_email: str, code: str):
    """Send OTP via email using SMTP"""
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = SMTP_EMAIL
        msg['To'] = to_email
        msg['Subject'] = "Your 2FA Verification Code"
        
        body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; padding: 20px;">
                <h2 style="color: #667eea;">Your Verification Code</h2>
                <p>Hello,</p>
                <p>Your two-factor authentication code is:</p>
                <h1 style="background: #f0f0f0; padding: 20px; text-align: center; letter-spacing: 5px;">
                    {code}
                </h1>
                <p>This code will expire in 10 minutes.</p>
                <p style="color: #666; font-size: 12px;">
                    If you didn't request this code, please ignore this email.
                </p>
            </body>
        </html>
        """
        
        msg.attach(MIMEText(body, 'html'))
        
        # Send email
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_EMAIL, SMTP_PASSWORD)
            server.send_message(msg)
        
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        # In development, print the code to console
        print(f"[DEV MODE] OTP Code for {to_email}: {code}")
        return False

# API Endpoints