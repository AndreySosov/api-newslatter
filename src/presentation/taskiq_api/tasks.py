from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine
from src.application.dto.client import ClientInfoDto
from src.application.interactors.send_letter_interactor import SendLetterInteractor
from src.infrastructure.mysql_price_list import PriceList
from src.infrastructure.smtp.smtp_client import EmailConfig, SmtpClient
from src.presentation.taskiq_api.main import broker, config

import structlog

logger = structlog.get_logger()


@broker.task
async def execute_regular_task(*, client_email: str, liable_manager_name: str, liable_manager_email: str):
    client_info = ClientInfoDto(
        client_email=client_email,
        liable_manager_name=liable_manager_name,
        liable_manager_email=liable_manager_email,
    )

    interactor = SendLetterInteractor(
        smtp_client=get_smtp_client(),
        price_list=get_price_list(),
    )

    await interactor(client_info)
    logger.info("successfully published")


def get_smtp_client() -> SmtpClient:
    return SmtpClient(
        config=EmailConfig(
            MAIL_PORT=config.mail_port,
            MAIL_USERNAME=config.mail_username,
            MAIL_PASSWORD=config.mail_password,
            MAIL_SERVER=config.mail_server
        )
    )


def get_price_list():
    return PriceList(
        engine=create_async_engine(config.mysql_uri),
    )
