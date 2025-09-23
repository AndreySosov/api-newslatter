import pytest_asyncio
from taskiq_redis import ListRedisScheduleSource


@pytest_asyncio.fixture
async def redis_source(config):
    return ListRedisScheduleSource(config.redis)
