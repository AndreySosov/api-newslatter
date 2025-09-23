import pytest

from src.presentation.taskiq_api.tasks import execute_regular_task


@pytest.mark.asyncio
async def test_schedule_daily_feed_tasks(logger):
    task = await execute_regular_task.kiq()
    task = await task.wait_result()

    assert task.return_value is None
