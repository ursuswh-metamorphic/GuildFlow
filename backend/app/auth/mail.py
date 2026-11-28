import smtplib
import ssl
from email.message import EmailMessage

from app.core.config import Settings
from app.core.errors import APIError


class SMTPMailer:
    def __init__(self, settings: Settings):
        self.settings = settings

    def send(self, recipient: str, subject: str, body: str) -> None:
        settings = self.settings
        if not settings.smtp_host:
            raise APIError(503, "MAIL_UNAVAILABLE", "Email delivery is not configured.")
        message = EmailMessage()
        message["From"] = settings.mail_from
        message["To"] = recipient
        message["Subject"] = subject
        message.set_content(body)
        try:
            with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=5) as smtp:
                if settings.smtp_starttls:
                    smtp.starttls(context=ssl.create_default_context())
                if settings.smtp_username:
                    smtp.login(
                        settings.smtp_username,
                        settings.smtp_password.get_secret_value() if settings.smtp_password else "",
                    )
                smtp.send_message(message)
        except (OSError, smtplib.SMTPException):
            raise APIError(
                503, "MAIL_UNAVAILABLE", "Email delivery is temporarily unavailable."
            ) from None
