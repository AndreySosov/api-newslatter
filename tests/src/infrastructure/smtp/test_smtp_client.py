from src.infrastructure.smtp.smtp_client import SmtpClient, EmailConfig, EmailMessage
import io
import pytest
import pandas as pd  # type: ignore [import-untyped]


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


def test_send_mail_calls_login_and_send_message(smtp_client, email_message, mocker):
    recipient = "recipient@example.com"
    mock_smtp = mocker.patch("src.infrastructure.smtp.smtp_client.smtplib.SMTP_SSL")
    mock_server = mock_smtp.return_value.__enter__.return_value

    smtp_client.send_mail(email_message, recipient)

    mock_server.login.assert_called_once_with(
        smtp_client.config.MAIL_USERNAME,
        smtp_client.config.MAIL_PASSWORD
    )
    mock_server.send_message.assert_called_once()
    sent_msg = mock_server.send_message.call_args[0][0]
    assert sent_msg['Subject'] == email_message.subject
    assert sent_msg['From'] == smtp_client.config.MAIL_USERNAME
    assert sent_msg['To'] == recipient
