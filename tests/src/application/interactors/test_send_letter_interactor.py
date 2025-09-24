import pytest
from unittest.mock import MagicMock
import pandas as pd  # type: ignore[import]
from src.infrastructure.smtp.smtp_client import SmtpClient, EmailMessage
from src.infrastructure.mysql_price_list import PriceList
from src.application.dto.client import ClientInfoDto
from src.application.interactors.send_letter_interactor import SendLetterInteractor


@pytest.fixture
def client_info():
    return ClientInfoDto(
        client_email="test.client@example.com",
        liable_manager_name="Иван Иванов",
        liable_manager_email="ivan@example.com"
    )


@pytest.fixture
def mock_smtp_client():
    return MagicMock(spec=SmtpClient)


@pytest.fixture
def mock_price_list():
    mock = MagicMock(spec=PriceList)
    mock_df = pd.DataFrame({"item": ["A", "B"], "price": [100, 200]})
    mock.get_price_list.return_value = mock_df
    return mock


@pytest.mark.asyncio
async def test_send_letter_interactor(mocker, mock_smtp_client, mock_price_list, client_info):
    mock_to_excel = mocker.patch.object(mock_price_list.get_price_list.return_value, "to_excel")

    mock_open = mocker.patch("builtins.open", mocker.mock_open(read_data=b"fake_file_content"))

    mocker.patch("os.remove")

    interactor = SendLetterInteractor(
        smtp_client=mock_smtp_client,
        price_list=mock_price_list
    )

    await interactor(client_info)

    mock_price_list.get_price_list.assert_called_once()
    mock_to_excel.assert_called_once()

    assert mock_smtp_client.send_mail.call_count == 2

    first_call_args = mock_smtp_client.send_mail.call_args_list[0][1]
    assert first_call_args["recipient"] == client_info.client_email
    email_msg: EmailMessage = first_call_args["_email_message"]
    assert client_info.liable_manager_name in email_msg.text
    assert b"fake_file_content" == email_msg.file

    second_call_args = mock_smtp_client.send_mail.call_args_list[1][1]
    assert second_call_args["recipient"] == "sosov.a@olliver.ru"
    email_msg2: EmailMessage = second_call_args["_email_message"]
    assert client_info.liable_manager_name in email_msg2.text
