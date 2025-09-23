import pytest
from dishka import make_async_container

from src.application.interactors.create_regular_letter_interactor import CreateRegularLetterInteractor
from src.infrastructure.config.config_storage import Config
from src.infrastructure.ioc_container import InteractorProvider, LoggerProvider, RedisProvider, SessionProvider


@pytest.mark.asyncio
async def test_interactor_provider(config):
    container = make_async_container(
        LoggerProvider(),
        SessionProvider(),
        RedisProvider(),
        InteractorProvider(),
        context={Config: config}
    )

    async with container() as request_scope:
        assert await request_scope.get(CreateRegularLetterInteractor)
