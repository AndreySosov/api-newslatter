import pytest_asyncio
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient

from src.presentation.http_api.main import app_factory


@pytest_asyncio.fixture
async def client():
    app = app_factory()

    async with LifespanManager(app), AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test",
    ) as client:
        yield client
