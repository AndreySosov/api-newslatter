from src.infrastructure.smtp.smtp_client import SmtpClient, EmailConfig, EmailMessage
import io
import pytest
import pandas as pd  # type: ignore [import-untyped]
import ssl


@pytest.fixture
def email_config():
    return EmailConfig(
        MAIL_USERNAME="test@example.com",
        MAIL_PASSWORD="password",
        MAIL_PORT=465,
        MAIL_SERVER="smtp.example.com",
    )


@pytest.fixture
def email_message():
    return EmailMessage(
        subject="Test Subject",
        text="Hello, this is a test",
        file=b"fake file content"
    )


@pytest.fixture
def smtp_client(email_config):
    return SmtpClient(email_config)


def test_serialize_email(smtp_client, email_message):
    recipient = "recipient@example.com"
    msg = smtp_client._serialize_email(email_message, recipient)

    assert msg['Subject'] == email_message.subject
    assert msg['From'] == smtp_client.config.MAIL_USERNAME
    assert msg['To'] == recipient
    assert len(msg.get_payload()) == 2
    assert 'price_list.xlsx' in msg.get_payload()[1].get_filename()


@pytest.mark.asyncio
async def test_send_mail_calls_aiosmtplib_send(smtp_client, email_message, mocker):
    recipient = "recipient@example.com"

    # Мокаем aiosmtplib.send
    mock_send = mocker.patch("src.infrastructure.smtp.smtp_client.aiosmtplib.send", autospec=True)

    await smtp_client.send_mail(email_message, recipient)

    # Проверяем, что aiosmtplib.send был вызван с корректными аргументами
    mock_send.assert_awaited_once()

    args, kwargs = mock_send.call_args

    # Проверим базовые параметры SMTP
    assert kwargs["hostname"] == smtp_client.config.MAIL_SERVER
    assert kwargs["port"] == smtp_client.config.MAIL_PORT
    assert kwargs["username"] == smtp_client.config.MAIL_USERNAME
    assert kwargs["password"] == smtp_client.config.MAIL_PASSWORD
    assert kwargs["use_tls"] is True
    assert isinstance(kwargs["tls_context"], ssl.SSLContext)

    # Проверим, что сообщение корректное
    msg = kwargs.get("message") or args[0]
    assert msg["Subject"] == email_message.subject
    assert msg["From"] == smtp_client.config.MAIL_USERNAME
    assert msg["To"] == recipient
