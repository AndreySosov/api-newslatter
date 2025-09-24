import re
from contextlib import suppress
from pathlib import Path

from src.application.dto.client import ClientInfoDto
from src.infrastructure.mysql_price_list import PriceList
from src.infrastructure.smtp.smtp_client import EmailMessage, SmtpClient


class SendLetterInteractor:
    email_text = "С уважением {}, обратный email для связи {}"

    def __init__(
            self,
            smtp_client: SmtpClient,
            price_list: PriceList,
    ):
        self.smtp_client = smtp_client
        self.price_list = price_list

    async def __call__(self, client: ClientInfoDto):
        df_price_list = self.price_list.get_price_list()
        client_email = re.sub(r"\W", "_", client.client_email)
        file_name = f"price_list_{client_email}.xlsx"

        file_path = Path(file_name)
        with suppress(FileNotFoundError):
            file_path.unlink()

        df_price_list.to_excel(file_name, index=False)

        with open(file_name, mode="rb") as file:
            file_content = file.read()

        self.smtp_client.send_mail(
            _email_message=EmailMessage(
                subject="Рассылка прайс листа",
                text=self.email_text.format(client.liable_manager_name, client.liable_manager_email),
                file=file_content
            ),
            recipient=client.client_email
        )

        self.smtp_client.send_mail(
            _email_message=EmailMessage(
                subject="Рассылка прайс листа",
                text=self.email_text.format(
                    client.liable_manager_name, client.liable_manager_email, client_email
                ),
                file=file_content
            ),
            recipient="sosov.a@olliver.ru"
        )
