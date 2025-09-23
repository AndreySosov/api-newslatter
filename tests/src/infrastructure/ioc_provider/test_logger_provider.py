import pytest
import structlog
from dishka import make_async_container

from src.infrastructure.ioc_container import LoggerProvider


@pytest.mark.asyncio
async def test_logger_provider():
    container = make_async_container(
        LoggerProvider(),
    )

    assert await container.get(structlog.BoundLogger)
