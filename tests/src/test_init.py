import pytest


@pytest.mark.asyncio
async def test_first(logger):
    logger.info("HELLO")
    assert 1 == 1
