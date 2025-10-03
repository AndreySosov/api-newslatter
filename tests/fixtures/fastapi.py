import pytest_asyncio
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient
from dishka import make_async_container
from dishka.integrations.fastapi import setup_dishka
from src.presentation.http_api.main import create_app
from src.infrastructure.config.config_storage import Config
from src.infrastructure.ioc_container import InteractorProvider, LoggerProvider, RedisProvider, SessionProvider


@pytest_asyncio.fixture
async def client(config, logger):
    app = create_app()
    container = make_async_container(
        LoggerProvider(),
        SessionProvider(),
        RedisProvider(),
        InteractorProvider(),
        context={Config: config},
    )
    setup_dishka(container=container, app=app)

    async with LifespanManager(app), AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test",
    ) as client:
        yield client
