from src.presentation.taskiq_api.main import broker


@broker.task
async def execute_daily_tasks():
    return
