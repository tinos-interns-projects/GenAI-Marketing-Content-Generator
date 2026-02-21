"""
Email Service Module
Handles OTP sending via email
"""

import smtplib
import logging
import socket
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from pathlib import Path

logger = logging.getLogger(__name__)

# Load .env file if it exists (for non-Streamlit usage)
env_file = Path(__file__).parent.parent / ".env"
if env_file.exists():
    try:
        from dotenv import load_dotenv
        load_dotenv(env_file)
    except ImportError:
        pass

# Email configuration - read from environment variables or use defaults
# Note: Streamlit apps should pass credentials via environment variables or directly
def get_smtp_config() -> tuple[str, int, str | None, str | None]:
    """
    Get SMTP configuration from environment variables or Streamlit secrets.
    
    Returns: 
        tuple[str, int, str | None, str | None]: (smtp_server, smtp_port, sender_email, sender_password)
    """
    # Initialize with sensible defaults
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    sender_email: str | None = None
    sender_password: str | None = None
    
    try:
        # Try to get from Streamlit secrets first (only works in Streamlit context)
        import streamlit as st
        if hasattr(st, 'secrets'):
            try:
                # Get raw values from secrets
                server = st.secrets.get("SMTP_SERVER")
                port = st.secrets.get("SMTP_PORT")
                email = st.secrets.get("SENDER_EMAIL")
                password = st.secrets.get("SENDER_PASSWORD")
                
                # Validate and convert types with proper type checking
                if isinstance(server, str) and server.strip():
                    smtp_server = server
                
                if port is not None:
                    try:
                        smtp_port = int(port)
                    except (ValueError, TypeError):
                        logger.debug(f"Invalid SMTP_PORT value: {port}")
                
                if isinstance(email, str) and email.strip():
                    sender_email = email
                
                if isinstance(password, str) and password.strip():
                    sender_password = password
                
                # Return if we have credentials
                if sender_email and sender_password:
                    logger.info("SMTP config loaded from Streamlit secrets")
                    return smtp_server, smtp_port, sender_email, sender_password
            except Exception as e:
                logger.debug(f"Could not get config from Streamlit secrets: {e}")
    except (ImportError, AttributeError, RuntimeError):
        pass
    
    # Fall back to environment variables
    env_server = os.getenv("SMTP_SERVER")
    env_port = os.getenv("SMTP_PORT")
    env_email = os.getenv("SENDER_EMAIL")
    env_password = os.getenv("SENDER_PASSWORD")
    
    if env_server and isinstance(env_server, str) and env_server.strip():
        smtp_server = env_server
    
    if env_port and isinstance(env_port, str):
        try:
            smtp_port = int(env_port)
        except (ValueError, TypeError):
            logger.debug(f"Invalid SMTP_PORT value: {env_port}")
    
    sender_email = env_email if (isinstance(env_email, str) and env_email.strip()) else None
    sender_password = env_password if (isinstance(env_password, str) and env_password.strip()) else None
    
    if sender_email and sender_password:
        logger.info("SMTP config loaded from environment variables")
    
    return smtp_server, smtp_port, sender_email, sender_password

def send_otp_email(recipient_email: str, otp_code: str, username: str) -> bool:
    """
    Send OTP via email.
    
    Args:
        recipient_email (str): Email address to send OTP to
        otp_code (str): The OTP code to send
        username (str): Username of the account
    
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    try:
        # Get SMTP configuration - returns (smtp_server: str, smtp_port: int, sender_email: str | None, sender_password: str | None)
        smtp_server, smtp_port, sender_email, sender_password = get_smtp_config()
        
        # Validate credentials - type narrowing
        if not sender_email or not sender_password:
            logger.error("SMTP credentials not configured (SENDER_EMAIL or SENDER_PASSWORD missing)")
            return False
        
        # At this point, sender_email and sender_password are guaranteed to be str (not None)
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = "🔐 Password Reset OTP - GenAI Marketing Generator"
        message["From"] = sender_email
        message["To"] = recipient_email

        # HTML email body
        html = f"""\
        <html>
          <body style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
            <div style="background-color: #ffffff; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); max-width: 600px; margin: 0 auto;">
              <h2 style="color: #ffd700; text-align: center;">🔐 Password Reset Request</h2>
              
              <p style="color: #333; font-size: 16px;">Hello <strong>{username}</strong>,</p>
              
              <p style="color: #333; font-size: 16px;">You have requested to reset your password. Your One-Time Password (OTP) is:</p>
              
              <div style="background-color: #090979; color: #ffd700; padding: 20px; border-radius: 8px; text-align: center; margin: 30px 0;">
                <p style="font-size: 32px; font-weight: bold; margin: 0; letter-spacing: 5px;">{otp_code}</p>
              </div>
              
              <p style="color: #666; font-size: 14px;"><strong>⏱️ This OTP will expire in 10 minutes.</strong></p>
              
              <p style="color: #333; font-size: 16px;">
                <strong>Important:</strong> Never share this OTP with anyone. Our team will never ask for your OTP.
              </p>
              
              <p style="color: #333; font-size: 16px;">
                If you did not request this password reset, please ignore this email or contact support immediately.
              </p>
              
              <hr style="border: none; border-top: 1px solid #ddd; margin: 30px 0;">
              
              <p style="color: #999; font-size: 12px; text-align: center;">
                © 2026 GenAI Marketing Generator. All rights reserved.<br>
                This is an automated email. Please do not reply to this message.
              </p>
            </div>
          </body>
        </html>
        """

        # Create plain text alternative
        text = f"""
        Password Reset Request
        
        Hello {username},
        
        You have requested to reset your password. Your One-Time Password (OTP) is:
        
        {otp_code}
        
        This OTP will expire in 10 minutes.
        
        Important: Never share this OTP with anyone. Our team will never ask for your OTP.
        
        If you did not request this password reset, please ignore this email or contact support immediately.
        
        © 2026 GenAI Marketing Generator. All rights reserved.
        """

        # Attach both versions
        part1 = MIMEText(text, "plain")
        part2 = MIMEText(html, "html")
        message.attach(part1)
        message.attach(part2)

        # Validate SMTP configuration before connection
        if not isinstance(smtp_server, str) or not smtp_server.strip():
            logger.error("Invalid SMTP_SERVER configuration")
            return False
        
        if not isinstance(smtp_port, int) or smtp_port <= 0:
            logger.error("Invalid SMTP_PORT configuration")
            return False

        # Send email with proper type-checked parameters
        try:
            with smtplib.SMTP(smtp_server, smtp_port, timeout=30) as server:
                server.starttls()
                server.login(sender_email, sender_password)
                server.sendmail(sender_email, recipient_email, message.as_string())
        except socket.gaierror as e:
            logger.error(f"DNS resolution failed for {smtp_server}: {str(e)}")
            raise
        except socket.timeout as e:
            logger.error(f"Connection timeout to {smtp_server}:{smtp_port}: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"SMTP connection error: {str(e)}")
            raise

        logger.info(f"OTP email sent successfully to {recipient_email}")
        return True

    except smtplib.SMTPAuthenticationError:
        logger.error("Email authentication failed. Check SENDER_EMAIL and SENDER_PASSWORD.")
        return False
    except smtplib.SMTPException as e:
        logger.error(f"SMTP error occurred: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"Failed to send OTP email: {str(e)}")
        return False
