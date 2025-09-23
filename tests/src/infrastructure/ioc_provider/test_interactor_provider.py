from dishka import make_async_container
import pytest
from src.infrastructure.config.config_storage import Config
from src.infrastructure.ioc_container import LoggerProvider, SessionProvider, InteractorProvider, RedisProvider
from src.application.interactors.create_regular_letter_interactor import CreateRegularLetterInteractor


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
