"""Send email through the office relay."""
import smtplib
from email.message import EmailMessage

from . import settings


def post(to, subject, body):
    """Send one message. The relay raises SMTPRecipientsRefused for an address it does not accept."""
    message = EmailMessage()
    message["From"], message["To"], message["Subject"] = settings.SENDER, to, subject
    message.set_content(body)
    with smtplib.SMTP(settings.MAIL_HOST) as relay:
        relay.send_message(message)
