import smtplib
import ssl
from dataclasses import dataclass
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


@dataclass
class EmailConfig:
    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_PORT: int
    MAIL_SERVER: str


@dataclass
class EmailMessage:
    subject: str
    text: str
    file: bytes


class SmtpClient:
    def __init__(self, config: EmailConfig):
        self.config = config

    def send_mail(self, _email_message: EmailMessage, recipient: str) -> None:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(self.config.MAIL_SERVER, self.config.MAIL_PORT, context=context) as server:
            server.login(self.config.MAIL_USERNAME, self.config.MAIL_PASSWORD)
            server.send_message(self._serialize_email(_email_message, recipient))  # type: ignore[arg-type]

    def _serialize_email(self, _email_message: EmailMessage, recipient: str) -> dict:
        msg = MIMEMultipart()

        msg["Subject"] = _email_message.subject
        msg["From"] = self.config.MAIL_USERNAME
        msg["To"] = recipient

        attach_text = MIMEText(_email_message.text, "plain")
        attach_file = MIMEApplication(_email_message.file, "xlsx")
        attach_file.add_header("Content-Disposition", "attachment", filename="price_list.xlsx")

        msg.attach(attach_text)
        msg.attach(attach_file)

        return msg  # type: ignore[return-value]
