from taskiq_redis import ListRedisScheduleSource

import pytest_asyncio


@pytest_asyncio.fixture
async def redis_source(config):
    return ListRedisScheduleSource(config.redis)
