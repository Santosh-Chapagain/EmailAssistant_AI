import smtplib
from email.message import EmailMessage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import os
from typing import List, Optional
from config.setting import EMAIL_ADDRESS, EMAIL_APP_PASSWORD

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587


def send_email(recipient_email: str, subject: str, body: str, attachments: Optional[List[str]] = None) -> bool:
    """
    Send an email using Gmail SMTP with TLS, with optional file attachments.

    Args:
        recipient_email (str): Recipient's email address.
        subject (str): Email subject.
        body (str): Email body text.
        attachments (Optional[List[str]]): List of file paths to attach.

    Returns:
        bool: True if email sent successfully, False otherwise.
    """
    try:
        # Create message
        if attachments:
            # Use MIMEMultipart for attachments
            msg = MIMEMultipart()
            msg["From"] = EMAIL_ADDRESS
            msg["To"] = recipient_email
            msg["Subject"] = subject
            msg.attach(MIMEText(body, 'plain'))

            # Attach files
            for file_path in attachments:
                if os.path.exists(file_path):
                    filename = os.path.basename(file_path)
                    with open(file_path, 'rb') as attachment:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(attachment.read())

                    encoders.encode_base64(part)
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename= {filename}'
                    )
                    msg.attach(part)
                    print(f"  📎 Attached: {filename}")
                else:
                    print(f"  ⚠️  Warning: File not found: {file_path}")
        else:
            # Simple message without attachments
            msg = EmailMessage()
            msg["From"] = EMAIL_ADDRESS
            msg["To"] = recipient_email
            msg["Subject"] = subject
            msg.set_content(body)

        # Send email
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as smtp:
            smtp.starttls()  # Start TLS encryption
            smtp.login(EMAIL_ADDRESS, EMAIL_APP_PASSWORD)
            smtp.send_message(msg)

        attachment_info = f" with {len(attachments)} attachment(s)" if attachments else ""
        print(f"Email successfully sent to {recipient_email}{attachment_info}")
        return True

    except Exception as e:
        print(f"Failed to send email to {recipient_email}: {e}")
        return False
