from langchain_core.tools.structured import StructuredTool
from pydantic import BaseModel, Field
from typing import Optional, List
from tools.email_sender import send_email  # your existing function


class SendEmailInput(BaseModel):
    recipient_email: str = Field(...,
                                 description="Email address of the recipient")
    subject: str = Field(..., description="Subject line of the email")
    body: str = Field(..., description="Body content of the email")
    confirmed: bool = Field(..., description="Confirmation to send the email")
    attachments: Optional[List[str]] = Field(
        default=None,
        description="Optional list of file paths to attach to the email"
    )


def send_email_tool_func(recipient_email: str, subject: str, body: str, confirmed: bool, attachments: Optional[List[str]] = None) -> str:
    """Send an email with the given parameters and optional attachments"""
    if not confirmed:
        return "Error: Email sending not confirmed. Please confirm before sending."

    success = send_email(recipient_email, subject, body, attachments)
    if success:
        attachment_info = f" with {len(attachments)} attachment(s)" if attachments else ""
        return f"✅ Email successfully sent to {recipient_email}{attachment_info}!"
    else:
        return f"❌ Failed to send email to {recipient_email}"


send_email_langchain_tool = StructuredTool.from_function(
    func=send_email_tool_func,
    name="send_email",
    description="Send an email given recipient_email, subject, body, and confirmation flag.",
    args_schema=SendEmailInput
)
